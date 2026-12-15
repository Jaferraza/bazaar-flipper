CREATE TABLE IF NOT EXISTS catalog (
    item_id TEXT PRIMARY KEY NOT NULL,
    display_name TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS upstream_attempts (
    attempted_at REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS upstream_attempts_time
ON upstream_attempts (attempted_at)
;
CREATE TABLE IF NOT EXISTS refresh_state (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    retry_at REAL NOT NULL DEFAULT 0,
    rate_limit_count INTEGER NOT NULL DEFAULT 0
);
INSERT OR IGNORE INTO refresh_state (id) VALUES (1)
;
PRAGMA  user_version = 2;