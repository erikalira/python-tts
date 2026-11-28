# Spec Delta

## Purpose

Lets a Discord server announce, in a channel its admins choose, when registered
streamers go live, and removes each announcement once the stream ends so the
channel does not accumulate stale messages.

## ADDED Requirements

### Requirement: Management commands require Manage Server
The bot SHALL allow choosing the announcement channel, registering streamers and
unregistering streamers only for members with the Manage Server permission, and
only inside a server. Listing registered streamers SHALL be available to any
member of the server.

#### Scenario: Member without permission tries to register
- **WHEN** a member without Manage Server runs `/streams add streamer:ilra`
- **THEN** the bot replies privately that the command requires Manage Server
- **AND** no registration is stored

#### Scenario: Command used outside a server
- **WHEN** any `/streams` command is used in a direct message
- **THEN** the bot replies that the command only works inside a server

#### Scenario: Any member lists streamers
- **WHEN** a member without Manage Server runs `/streams list`
- **THEN** the bot shows the server's registered streamers

### Requirement: Announcement channel is configured per server
The bot SHALL store one announcement channel per server, set through
`/streams set-channel`. When the admin omits the channel, the bot SHALL use the
text channel named `streams`, or ask the admin to pick one when none exists. The
bot SHALL reject a channel where it lacks `view_channel`, `send_messages` or
`embed_links` permission. Deleting its own messages requires no extra permission.

#### Scenario: Admin sets the channel
- **WHEN** an admin runs `/streams set-channel channel:#streams` and the bot can post there
- **THEN** the channel is stored for that server and the bot confirms it

#### Scenario: Channel lacks bot permissions
- **WHEN** an admin selects a channel where the bot cannot send messages
- **THEN** the bot rejects it, naming the missing permission
- **AND** the previously configured channel, if any, is kept

#### Scenario: Default channel used when omitted
- **WHEN** an admin runs `/streams set-channel` without a channel in a server with a text channel named `streams`
- **THEN** that channel is stored for the server

#### Scenario: No default channel available
- **WHEN** an admin runs `/streams set-channel` without a channel and no text channel named `streams` exists
- **THEN** the bot asks the admin to choose a channel and stores nothing

### Requirement: No announcements without a configured channel
The bot SHALL NOT post announcements for a server that has no announcement
channel. Streamers MAY be registered before the channel is set.

#### Scenario: Streamer live, no channel configured
- **WHEN** a registered streamer goes live in a server with no announcement channel
- **THEN** no message is posted in that server
- **AND** the bot does not create a channel

### Requirement: Streamers are registered by name or URL
`/streams add` SHALL accept a channel name or a channel URL. The platform SHALL be
inferred from the URL and default to Twitch for a bare name. The bot SHALL
confirm the channel exists on the platform before storing it, and SHALL store the
platform's stable channel identifier.

#### Scenario: Register by name
- **WHEN** an admin runs `/streams add streamer:ilra` and the Twitch channel `ilra` exists
- **THEN** the streamer is registered for that server and the bot confirms it

#### Scenario: Register by URL
- **WHEN** an admin runs `/streams add streamer:https://twitch.tv/ilra`
- **THEN** the result is the same as registering `ilra` on Twitch

#### Scenario: Channel does not exist
- **WHEN** an admin registers a name that does not exist on Twitch
- **THEN** the bot replies that the channel was not found and stores nothing

#### Scenario: Unsupported platform
- **WHEN** an admin registers `https://kick.com/someone`
- **THEN** the bot replies that the platform is not supported yet and stores nothing

#### Scenario: Already registered
- **WHEN** an admin registers a streamer already registered in that server
- **THEN** the bot replies that it is already registered and keeps one registration

### Requirement: Registrations are scoped per server and capped
Registrations SHALL belong to a single server. The same streamer MAY be
registered in several servers, each receiving its own announcement. A server
SHALL NOT exceed the configured maximum number of registrations (default 50).

#### Scenario: Same streamer in two servers
- **WHEN** `ilra` is registered in servers A and B, both with channels, and goes live
- **THEN** each server receives its own announcement

#### Scenario: Limit reached
- **WHEN** a server already has the maximum number of registrations and an admin adds another
- **THEN** the bot replies that the limit was reached and stores nothing

### Requirement: Unregistering removes the active announcement
`/streams remove` SHALL offer the server's registered streamers as choices and
remove the chosen registration by its stored identity, without needing the
platform to resolve it. When the streamer is currently announced in that server,
it SHALL also delete the announcement message.

#### Scenario: Remove a streamer who is live
- **WHEN** an admin removes `ilra` while its announcement is posted
- **THEN** the announcement is deleted and the registration no longer exists

#### Scenario: Remove a channel that no longer exists on the platform
- **WHEN** a registered Twitch channel was banned or deleted and an admin picks it in `/streams remove`
- **THEN** the registration is removed

#### Scenario: Remove a renamed streamer
- **WHEN** a registered streamer renamed their channel and an admin picks it in `/streams remove`
- **THEN** the registration is removed

#### Scenario: Remove an unknown streamer
- **WHEN** an admin removes a streamer that is not registered in that server
- **THEN** the bot replies that the streamer is not registered

### Requirement: Listing shows registrations and live state
`/streams list` SHALL show the configured announcement channel (or that none is
set), each registered streamer with its platform and current display name, and
which of them are currently announced as live.

#### Scenario: List with one live streamer
- **WHEN** a member runs `/streams list` while `ilra` is announced as live
- **THEN** the reply lists every registered streamer and marks `ilra` as live

### Requirement: Going live posts one announcement
When a registered streamer goes live, the bot SHALL post exactly one
announcement per live session in each server's configured channel, within two
minutes. The announcement SHALL include the streamer's display name, the stream
title, the category when available, and a link to the stream, written in the
server's interface language.

#### Scenario: Streamer goes live
- **WHEN** `ilra` goes live on Twitch and is registered in a server with a channel
- **THEN** one announcement with name, title, category and link is posted in that channel

#### Scenario: Still live on later checks
- **WHEN** `ilra` remains live across later checks
- **THEN** no additional announcement is posted

#### Scenario: Server language is Portuguese
- **WHEN** the server's interface language is `pt-BR`
- **THEN** the announcement text is in Portuguese

### Requirement: Going offline deletes the announcement
The bot SHALL delete a streamer's announcement after the streamer is observed
offline in two consecutive successful checks. A streamer observed live again
before that SHALL keep the existing announcement without a repost.

#### Scenario: Stream ends
- **WHEN** `ilra` is observed offline in two consecutive successful checks
- **THEN** the announcement is deleted and the streamer is no longer marked live

#### Scenario: Short drop
- **WHEN** `ilra` is observed offline once and live again on the next check
- **THEN** the original announcement stays and no new one is posted

### Requirement: Provider failures never delete announcements
When a platform cannot be queried successfully in a check (timeout, error
response, invalid credentials), the bot SHALL make no announcement changes for
that platform's streamers in that check and SHALL NOT count it as an offline
observation. Other platforms and servers SHALL be unaffected.

#### Scenario: Twitch API is unavailable
- **WHEN** a check fails to reach Twitch while `ilra` is announced as live
- **THEN** the announcement is kept and the offline count is not increased

### Requirement: Announcement state survives restarts
The bot SHALL persist which announcement message belongs to which live
registration. After a restart it SHALL NOT repost announcements for streams that
are still live, and SHALL delete announcements for streams that ended while it
was down.

#### Scenario: Restart while live
- **WHEN** the bot restarts while `ilra` is live and announced
- **THEN** no duplicate announcement is posted

#### Scenario: Stream ended during downtime
- **WHEN** `ilra` ends the stream while the bot is down
- **THEN** after the bot is back, the announcement is deleted once the offline rule is met

### Requirement: Discord-side failures are contained
When an announcement cannot be posted or deleted because the message, channel or
permission no longer exists, the bot SHALL log it, clear or keep state so it does
not retry forever, and continue processing other streamers and servers.

#### Scenario: Announcement deleted by a moderator
- **WHEN** a moderator manually deletes a live announcement and the stream later ends
- **THEN** the bot clears the live state without error

#### Scenario: Announcement channel was deleted
- **WHEN** the configured channel no longer exists and a streamer goes live
- **THEN** no announcement is posted in that server, the failure is logged, and other servers still receive theirs

### Requirement: Deletion targets the channel where the announcement was posted
An announcement SHALL be deleted from the channel it was posted in, even if the
server's announcement channel has since changed.

#### Scenario: Channel changed during a live stream
- **WHEN** an admin changes the channel while `ilra` is announced in the old one, and the stream ends
- **THEN** the announcement is deleted from the old channel

### Requirement: Renamed channels keep working
Registrations SHALL be tied to the platform's stable channel identifier. When the
streamer renames the channel, notifications SHALL continue and the stored display
name SHALL be updated.

#### Scenario: Streamer renames on Twitch
- **WHEN** the registered Twitch channel `ilra` is renamed to `ilra_tv` and goes live
- **THEN** the announcement is posted and shows `ilra_tv`

### Requirement: Feature is optional and credentials stay private
When Twitch credentials are not configured, the bot SHALL start normally, the
poller SHALL not run, and `/streams` commands SHALL reply that stream
notifications are not configured. Credentials and access tokens SHALL never
appear in logs, command replies or announcements.

#### Scenario: Credentials missing
- **WHEN** the bot starts without Twitch credentials
- **THEN** startup succeeds, no platform calls are made, and `/streams add` replies that the feature is not configured

#### Scenario: Invalid credentials
- **WHEN** Twitch rejects the configured credentials
- **THEN** the failure is logged without the secret and no announcements are changed
