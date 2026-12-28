-- Queries to show in the review.

-- 1. How many focus blocks lasted 90 minutes?
SELECT count() AS blocks, countIf(is_flow) AS flow_blocks, round(median(minutes), 1) AS median_minutes
FROM cognistream.focus_blocks;

-- 2. What happened just before a pause?
SELECT ended_by, count() AS pauses, round(median(lost_minutes), 1) AS median_minutes
FROM cognistream.focus_blocks WHERE ended_by != 'break' GROUP BY ended_by ORDER BY pauses DESC;

-- 3. Do developers who search longer feel more interrupted?
SELECT time_searching, count() AS developers, round(100 * avg(disrupted), 1) AS disrupted_percent
FROM cognistream.survey WHERE time_searching IS NOT NULL GROUP BY time_searching ORDER BY disrupted_percent;

-- 4. Proof that the schema suits time queries. Look at "Parts" and "Granules" in the
--    answer: they show how much of the table was skipped.
EXPLAIN indexes = 1
SELECT count() FROM cognistream.events
WHERE developer = 'Developer 03' AND event_date BETWEEN '2016-06-01' AND '2016-06-30'
  AND event_time >= '2016-06-01 00:00:00';
