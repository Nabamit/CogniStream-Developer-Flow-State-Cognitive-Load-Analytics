-- Queries to show in the review.

-- 1. How many events came from each source?
SELECT source, event_type, count() AS events
FROM cognistream.events GROUP BY source, event_type ORDER BY source, events DESC;

-- 2. The context-switching tax of each team.
SELECT team, round(100 * (1 - sum(actual_flow) / sum(possible_flow)), 1) AS tax_percent
FROM cognistream.stretches GROUP BY team ORDER BY team;

-- 3. What interrupts each team most?
SELECT team, ended_by, count() AS interruptions, round(sum(lost_minutes) / 60, 1) AS hours_lost
FROM cognistream.focus_blocks WHERE ended_by != 'break'
GROUP BY team, ended_by ORDER BY team, hours_lost DESC;

-- 4. Proof that the schema suits time queries. Look at "Parts" and "Granules" in the
--    answer: they show how much of the table was skipped.
EXPLAIN indexes = 1
SELECT count() FROM cognistream.events
WHERE team = 'Team A' AND developer = 'Riya'
  AND event_date BETWEEN '2026-12-21' AND '2026-12-25'
  AND event_time >= '2026-12-21 00:00:00';
