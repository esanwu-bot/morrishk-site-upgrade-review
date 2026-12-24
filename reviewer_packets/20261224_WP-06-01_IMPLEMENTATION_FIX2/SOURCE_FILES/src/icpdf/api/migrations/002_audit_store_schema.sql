-- WP-06-01 first-version audit store schema.
-- SQLite is used as the local persistent ACC transaction log / closure index.
-- Cloud WORM/ComplianceMode remains a deployment dependency and is not claimed
-- by this local schema.

CREATE TABLE IF NOT EXISTS acc_state (
    singleton INTEGER PRIMARY KEY CHECK (singleton = 1),
    high_water_mark INTEGER NOT NULL DEFAULT 0,
    commit_seq INTEGER NOT NULL DEFAULT 0,
    head_hash TEXT NOT NULL,
    fencing_token INTEGER NOT NULL DEFAULT 0,
    leader_id TEXT,
    lease_expires_at REAL,
    open_intent_id TEXT
);

CREATE TABLE IF NOT EXISTS events (
    seq INTEGER PRIMARY KEY,
    event_id TEXT NOT NULL UNIQUE,
    event_type TEXT NOT NULL CHECK (
        event_type IN (
            'PRE', 'TERMINAL', 'RECOVERY_CLOSURE',
            'RECOVERY_EVIDENCE', 'CONFLICT', 'CONTROL_ABORT'
        )
    ),
    status TEXT NOT NULL CHECK (status IN ('COMMITTED', 'COMMITTED_ABORTED')),
    original_pre_seq INTEGER,
    terminal_status TEXT,
    closure_type TEXT,
    closure_actor TEXT,
    closure_source TEXT,
    recovery_event_id TEXT,
    payload_hash TEXT NOT NULL,
    object_key TEXT NOT NULL,
    object_sha256 TEXT NOT NULL,
    idempotency_key TEXT,
    created_at TEXT NOT NULL,
    retention_until TEXT NOT NULL,
    lease_expires_at REAL,
    commit_seq INTEGER NOT NULL,
    event_json TEXT NOT NULL
);

CREATE UNIQUE INDEX IF NOT EXISTS ux_events_idempotency
    ON events (idempotency_key)
    WHERE idempotency_key IS NOT NULL;

CREATE INDEX IF NOT EXISTS ix_events_original_pre
    ON events (original_pre_seq);

CREATE TABLE IF NOT EXISTS closures (
    original_pre_seq INTEGER PRIMARY KEY,
    effective_event_seq INTEGER NOT NULL UNIQUE,
    terminal_status TEXT NOT NULL CHECK (
        terminal_status IN (
            'SUCCESS', 'REJECTED', 'FAILED', 'INTERRUPTED', 'OUTCOME_UNKNOWN'
        )
    ),
    closure_type TEXT NOT NULL CHECK (
        closure_type IN ('NORMAL_TERMINAL', 'RECOVERY_CLOSURE')
    ),
    terminal_event_id TEXT,
    recovery_event_id TEXT,
    closure_actor TEXT,
    closure_source TEXT,
    reason TEXT NOT NULL,
    idempotency_key TEXT NOT NULL UNIQUE,
    content_hash TEXT NOT NULL,
    created_at TEXT NOT NULL,
    commit_seq INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS open_intent (
    slot INTEGER PRIMARY KEY CHECK (slot = 1),
    intent_id TEXT NOT NULL UNIQUE,
    seq INTEGER NOT NULL,
    event_id TEXT NOT NULL,
    event_type TEXT NOT NULL,
    idempotency_key TEXT NOT NULL,
    content_hash TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    object_key TEXT NOT NULL,
    object_sha256 TEXT,
    state TEXT NOT NULL CHECK (
        state IN ('OPEN', 'COMMITTED_MANIFEST_PENDING')
    ),
    fencing_token INTEGER NOT NULL,
    created_at TEXT NOT NULL,
    retention_until TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS pending_manifest (
    commit_seq INTEGER PRIMARY KEY,
    manifest_body TEXT NOT NULL,
    manifest_sha256 TEXT NOT NULL,
    object_key TEXT NOT NULL,
    state TEXT NOT NULL CHECK (state IN ('PENDING', 'VERIFIED')),
    fencing_token INTEGER NOT NULL,
    open_intent_id TEXT NOT NULL,
    created_at TEXT NOT NULL,
    verified_at TEXT
);

CREATE TABLE IF NOT EXISTS transaction_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    seq INTEGER,
    commit_seq INTEGER,
    record_type TEXT NOT NULL,
    status TEXT NOT NULL,
    detail TEXT,
    created_at TEXT NOT NULL
);