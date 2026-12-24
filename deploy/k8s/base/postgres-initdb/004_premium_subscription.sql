-- Monthly Fish Audio usage per Discord user; usage_month is the UTC month as YYYY-MM.
CREATE TABLE IF NOT EXISTS premium_usage (
    discord_user_id BIGINT NOT NULL,
    usage_month TEXT NOT NULL,
    used_bytes BIGINT NOT NULL CHECK (used_bytes >= 0),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (discord_user_id, usage_month)
);

-- livemode keeps Stripe test-mode customers apart from live ones.
CREATE TABLE IF NOT EXISTS premium_customers (
    discord_user_id BIGINT NOT NULL,
    livemode BOOLEAN NOT NULL,
    stripe_customer_id TEXT NOT NULL UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (discord_user_id, livemode)
);
