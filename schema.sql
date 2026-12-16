CREATE TABLE catalog (
    item_id TEXT PRIMARY KEY NOT NULL,
    display_name TEXT NOT NULL,
    listed INTEGER NOT NULL,
);
CREATE TABLE quotes(
item_id TEXT PRIMARY KEY REFERENCES catalog(item_id),
    buy_price TEXT,
    sell_price TEXT,
    buy_quantity TEXT,
    sell_quantity TEXT,
    buy_volume TEXT,
    sell_volume TEXT,
    weekly_average TEXT,
    status TEXT NOT NULL DEFAULT 'pending',
    last_attempt REAL,
    last_success REAL,
    failures INTEGER NOT NULL DEFAULT 0, priority INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE price_history(
id INTEGER PRIMARY KEY,
item_id TEXT NOT NULL REFERENCES catalog(item_id),
captured_at REAL NOT NULL,
 buy_price TEXT,
 sell_price TEXT,
 buy_volume TEXT,
 sell_volume TEXT
 );
CREATE TABLE upstream_attempts (
    attempted_at REAL NOT NULL,
    item_id TEXT REFERENCES catalog(item_id),
    id INTEGER PRIMARY KEY
);
CREATE INDEX upstream_attempts_time
ON upstream_attempts (attempted_at)
;
CREATE TABLE refresh_state (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    retry_at REAL NOT NULL DEFAULT 0,
    rate_limit_count INTEGER NOT NULL DEFAULT 0,
    catalog_attempt REAL,
    catalog_success REAL,
    last_tick REAL,
    next_tick REAL,
    last_success REAL,
    pause_reason TEXT,
    back_off_until REAL,
    rate_failures INTEGER NOT NULL DEFAULT 0,
    message TEXT
);
INSERT INTO refresh_state(id) VALUES (1);
CREATE INDEX history_item_time ON price_history(
item_id, captured_at
);
CREATE INDEX history_time ON price_history(
captured_at
);
CREATE TABLE favorites(
    item_id TEXT PRIMARY KEY REFERENCES catalog(item_id), created_at REAL NOT NULL
);
INSERT OR IGNORE INTO refresh_state (id) VALUES (1)
;
PRAGMA  user_version = 3;