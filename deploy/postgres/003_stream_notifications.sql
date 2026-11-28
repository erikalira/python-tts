CREATE TABLE IF NOT EXISTS stream_notification_settings (
    guild_id BIGINT PRIMARY KEY,
    announcement_channel_id BIGINT NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- platform has no CHECK constraint on purpose: adding a platform needs no migration.
-- platform_channel_id is TEXT because platforms differ (Twitch numeric, YouTube string IDs).
-- live_channel_id is the Discord channel the announcement was posted in, which can
-- differ from the current announcement channel if an admin changed it mid-stream.
CREATE TABLE IF NOT EXISTS stream_subscriptions (
    guild_id BIGINT NOT NULL,
    platform TEXT NOT NULL,
    platform_channel_id TEXT NOT NULL,
    display_name TEXT NOT NULL,
    live_message_id BIGINT NULL,
    live_channel_id BIGINT NULL,
    offline_misses SMALLINT NOT NULL DEFAULT 0,
    added_by BIGINT NOT NULL,
    added_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (guild_id, platform, platform_channel_id)
);

CREATE INDEX IF NOT EXISTS idx_stream_subscriptions_platform_channel
    ON stream_subscriptions (platform, platform_channel_id);
