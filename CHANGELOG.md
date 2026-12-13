# Changelog

## Unreleased

### Changed

Failed queued speech is now classified by error type instead of by words found
in the error message. No result code is added, renamed or removed, but these
cases report a different code. Discord replies, HTTP error messages and any
dashboard grouped by `result_code` shift accordingly (HTTP status codes do not).

| Case | Before | After |
| --- | --- | --- |
| Connecting to the voice channel times out | `unknown_error` | `voice_connection_failed` |
| Other connection or channel-move failures whose message had none of the searched words | `unknown_error` | `voice_connection_failed` |
| The lost connection cannot be restored before playback | `unknown_error` | `voice_connection_failed` |
| Discord refuses that restore for lack of permission | `unknown_error` | `voice_permission_denied` |
| Discord refuses the connection with wording that omits "permission" (for example "Missing Access") | `unknown_error` | `voice_permission_denied` |
| Playback fails because the bot is no longer connected, with wording that had none of the searched words | `unknown_error` | `voice_connection_failed` |
| Playback fails while the bot is still connected, with a message mentioning "connection", "not connected", "dave" or "4017" | `voice_connection_failed` | `unknown_error` |
| A connection failure that is not a Discord refusal, with a message mentioning "permission" (for example a socket permission error) | `voice_permission_denied` | `voice_connection_failed` |
| Unrelated failure (speech provider, queue or configuration storage) whose message mentions "connection", "not connected", "dave" or "4017" | `voice_connection_failed` | `unknown_error` |
| Unrelated failure whose message mentions "permission" (for example a local file permission error) | `voice_permission_denied` | `unknown_error` |

Speech requests without an engine override are now labelled with the engine that
serves them (for example `gtts`), or `unresolved` when the configuration cannot
be read, instead of `configured_default`. This affects `/observability`, metrics
and traces; update any dashboard or query that filters on `configured_default`.
