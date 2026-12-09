-- SQL Introduction Database — examples: Grouping
-- topic: Grouping
-- title: Grouping with GROUP BY
-- description: Collapse rows into groups and calculate one result per group. Filter groups with HAVING.
-- chapter: 08-grouping-data
-- level: intermediate
--
-- GROUP BY builds one group per distinct value (or combination of values).
-- WHERE filters rows before grouping; HAVING filters groups afterwards.

-- example: group-average-level-by-city
-- title: Average level per city
-- description: One row per city with the average level of its players.
-- objective: Pair GROUP BY with an aggregate function.
-- expected: One row per city, plus a column named avg_level.
SELECT city,
       AVG(level) AS avg_level
FROM players
GROUP BY city;

-- example: group-rounded-average
-- title: Round the grouped average
-- description: The same averages, rounded to one decimal for readability.
-- objective: Format an aggregate with ROUND.
-- expected: One row per city with a single decimal place.
SELECT city,
       ROUND(AVG(level), 1) AS avg_level
FROM players
GROUP BY city;

-- example: group-players-per-rank
-- title: Count players per rank
-- description: How many players hold each rank title.
-- objective: Count rows inside each group.
-- expected: One row per rank, plus a column named players_count.
SELECT rank_title,
       COUNT(id) AS players_count
FROM players
GROUP BY rank_title;

-- example: group-having-more-than-ten
-- title: Keep large groups with HAVING
-- description: Only the ranks held by more than ten players.
-- objective: Filter groups after aggregation with HAVING.
-- expected: Only ranks whose count is greater than 10.
SELECT rank_title,
       COUNT(id) AS players_count
FROM players
GROUP BY rank_title
HAVING COUNT(id) > 10;

-- example: group-having-ordered
-- title: Order the filtered groups
-- description: The same large groups, largest first.
-- objective: Combine HAVING with ORDER BY.
-- expected: The same rows as the previous example, sorted by players_count.
SELECT rank_title,
       COUNT(id) AS players_count
FROM players
GROUP BY rank_title
HAVING COUNT(id) > 10
ORDER BY players_count DESC;

-- example: group-max-min-rating-per-guild
-- title: Best and worst rating per guild
-- description: Two aggregates per guild, ignoring players without a guild.
-- objective: Use WHERE to remove NULL groups before grouping.
-- expected: One row per guild with max_rating and min_rating.
SELECT guild,
       MAX(rating) AS max_rating,
       MIN(rating) AS min_rating
FROM players
WHERE guild IS NOT NULL
GROUP BY guild;

-- example: group-by-two-columns
-- title: Group by two columns
-- description: Count players per registration date and level combination.
-- objective: Group by more than one column at a time.
-- expected: One row per date and level pair, with players_count.
SELECT registration_date,
       level,
       COUNT(id) AS players_count
FROM players
GROUP BY registration_date,
         level;
