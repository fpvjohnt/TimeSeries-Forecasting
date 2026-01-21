-- Database schema for AI Analytics Orchestrator web dashboard

CREATE TABLE IF NOT EXISTS checks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status TEXT NOT NULL CHECK(status IN ('completed', 'failed', 'running')),
    sources_checked TEXT NOT NULL,  -- JSON array of sources checked
    inconsistencies_count INTEGER NOT NULL DEFAULT 0,
    jira_count INTEGER DEFAULT 0,
    sql_count INTEGER DEFAULT 0,
    tableau_available BOOLEAN DEFAULT 0,
    looker_count INTEGER DEFAULT 0,
    duration_seconds REAL,
    error_message TEXT,
    CONSTRAINT valid_count CHECK(inconsistencies_count >= 0)
);

CREATE TABLE IF NOT EXISTS results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    check_id INTEGER NOT NULL,
    result_type TEXT NOT NULL CHECK(result_type IN ('summary', 'jira', 'sql', 'tableau', 'looker', 'inconsistency')),
    data TEXT NOT NULL,  -- JSON data for the result
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (check_id) REFERENCES checks(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_checks_timestamp ON checks(timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_checks_status ON checks(status);
CREATE INDEX IF NOT EXISTS idx_results_check_id ON results(check_id);
CREATE INDEX IF NOT EXISTS idx_results_type ON results(result_type);

-- View for summary statistics
CREATE VIEW IF NOT EXISTS check_summary AS
SELECT 
    COUNT(*) as total_checks,
    SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) as completed_checks,
    SUM(CASE WHEN status = 'failed' THEN 1 ELSE 0 END) as failed_checks,
    SUM(inconsistencies_count) as total_inconsistencies,
    AVG(CASE WHEN status = 'completed' THEN duration_seconds ELSE NULL END) as avg_duration,
    MAX(timestamp) as last_check_time
FROM checks;

-- View for recent checks with inconsistencies
CREATE VIEW IF NOT EXISTS recent_issues AS
SELECT 
    id,
    timestamp,
    inconsistencies_count,
    sources_checked,
    status
FROM checks
WHERE inconsistencies_count > 0
ORDER BY timestamp DESC
LIMIT 10;
