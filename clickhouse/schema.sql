-- ClickHouse tables for CogniStream. They hold the same data as the DuckDB file.
CREATE DATABASE IF NOT EXISTS cognistream;

-- Why this suits time-based queries:
--   PARTITION BY month      a query for one month skips the files of all other months
--   ORDER BY (..., time)    one developer's events sit together in time order,
--                           so ClickHouse reads only a small part of the table
--   LowCardinality          stores repeated words ("coding", "Team A") as small numbers
CREATE TABLE IF NOT EXISTS cognistream.events
(
    event_id    String,
    event_time  DateTime64(6, 'UTC'),
    end_time    DateTime64(6, 'UTC'),
    event_date  Date,
    developer   LowCardinality(String),
    team        LowCardinality(String),
    source      LowCardinality(String),
    event_type  LowCardinality(String),
    quantity    Int64
)
ENGINE = MergeTree
PARTITION BY toYYYYMM(event_date)
ORDER BY (team, developer, event_time);

CREATE TABLE IF NOT EXISTS cognistream.focus_blocks
(
    stretch_id    UInt32,
    block_date    Date,
    developer     LowCardinality(String),
    team          LowCardinality(String),
    start_time    DateTime64(6, 'UTC'),
    end_time      DateTime64(6, 'UTC'),
    minutes       Float64,
    is_flow       Bool,
    ended_by      LowCardinality(String),
    lost_minutes  Float64
)
ENGINE = MergeTree
PARTITION BY toYYYYMM(block_date)
ORDER BY (team, developer, start_time);

CREATE TABLE IF NOT EXISTS cognistream.stretches
(
    stretch_id                   UInt32,
    developer                    LowCardinality(String),
    team                         LowCardinality(String),
    stretch_date                 Date,
    coding_minutes               Float64,
    lost_minutes                 Float64,
    possible_flow                Float64,
    actual_flow                  Float64,
    flow_without_ci_alert        Float64,
    flow_without_direct_message  Float64,
    flow_without_mention         Float64,
    flow_without_jira_bot        Float64
)
ENGINE = MergeTree
ORDER BY (team, developer, stretch_date);
