PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS applications (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    company          TEXT    NOT NULL CHECK (length(trim(company)) > 0),
    role             TEXT    NOT NULL CHECK (length(trim(role)) > 0),
    application_date TEXT    NOT NULL
        CHECK (application_date GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'),
    status           TEXT    NOT NULL DEFAULT 'Applied'
        CHECK (status IN ('Applied', 'Assessment', 'Interview',
                          'Selected', 'Rejected', 'On Hold')),
    priority         INTEGER NOT NULL DEFAULT 3 CHECK (priority BETWEEN 1 AND 5),
    job_url          TEXT,
    notes            TEXT,
    created_at       TEXT    NOT NULL DEFAULT (datetime('now')),
    updated_at       TEXT    NOT NULL DEFAULT (datetime('now'))
);

-- Duplicate rule enforced by the database itself
CREATE UNIQUE INDEX IF NOT EXISTS idx_applications_unique
    ON applications (lower(trim(company)), lower(trim(role)), application_date);

CREATE TABLE IF NOT EXISTS follow_ups (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    application_id INTEGER NOT NULL,
    due_date       TEXT    NOT NULL
        CHECK (due_date GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'),
    note           TEXT,
    is_done        INTEGER NOT NULL DEFAULT 0 CHECK (is_done IN (0, 1)),
    FOREIGN KEY (application_id) REFERENCES applications (id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_follow_ups_application ON follow_ups (application_id);
CREATE INDEX IF NOT EXISTS idx_follow_ups_pending ON follow_ups (is_done, due_date);