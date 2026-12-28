-- ClickHouse tables for CogniStream. They hold the same data as the DuckDB file.
-- Times are on each developer's own clock, so they are stored as if they were UTC.
CREATE DATABASE IF NOT EXISTS cognistream;

-- Why this suits time-based queries:
--   PARTITION BY month      a query for one month skips the files of all other months
--   ORDER BY (..., time)    one developer's events sit together in time order,
--                           so ClickHouse reads only a small part of the table
--   LowCardinality          stores repeated words ("activity") as small numbers
CREATE TABLE IF NOT EXISTS cognistream.events
(
    developer   LowCardinality(String),
    event_time  DateTime64(6, 'UTC'),
    end_time    DateTime64(6, 'UTC'),
    event_date  Date,
    event_type  LowCardinality(String)
)
ENGINE = MergeTree
PARTITION BY toYYYYMM(event_date)
ORDER BY (developer, event_time);

CREATE TABLE IF NOT EXISTS cognistream.focus_blocks
(
    stretch_id    UInt32,
    block_date    Date,
    developer     LowCardinality(String),
    start_time    DateTime64(6, 'UTC'),
    end_time      DateTime64(6, 'UTC'),
    minutes       Float64,
    is_flow       Bool,
    ended_by      LowCardinality(String),
    lost_minutes  Float64
)
ENGINE = MergeTree
ORDER BY (developer, start_time);

CREATE TABLE IF NOT EXISTS cognistream.stretches
(
    stretch_id     UInt32,
    developer      LowCardinality(String),
    stretch_date   Date,
    focus_minutes  Float64,
    lost_minutes   Float64,
    actual_flow    Float64,
    possible_flow  Float64
)
ENGINE = MergeTree
ORDER BY (developer, stretch_date);

CREATE TABLE IF NOT EXISTS cognistream.switches
(
    developer     LowCardinality(String),
    left_time     DateTime64(6, 'UTC'),
    away_minutes  Float64
)
ENGINE = MergeTree
ORDER BY (developer, left_time);

CREATE TABLE IF NOT EXISTS cognistream.rules
(
    pause_minutes   Int64,
    blocks          Int64,
    median_minutes  Float64,
    over_25         Int64,
    over_60         Int64,
    over_90         Int64
)
ENGINE = MergeTree
ORDER BY pause_minutes;

CREATE TABLE IF NOT EXISTS cognistream.quality
(
    step    String,
    events  Int64
)
ENGINE = MergeTree
ORDER BY tuple();

CREATE TABLE IF NOT EXISTS cognistream.survey
(
    response_id       Int64,
    work_mode         Nullable(String),
    waiting_disrupts  String,
    time_searching    Nullable(String),
    time_answering    Nullable(String),
    frustrations      Nullable(String),
    disrupted         Bool
)
ENGINE = MergeTree
ORDER BY response_id;
