-- SQL Introduction Database — examples: Filtering
-- topic: Filtering
-- title: Filtering with WHERE
-- description: Keep only the rows that match a condition. Combine conditions with AND, OR and IN.
-- chapter: 06-filtering-data
-- level: beginner
--
-- WHERE is evaluated for every row. Use AND when both conditions must hold
-- and OR when at least one must hold. Parentheses make the intent explicit.

-- example: filter-by-date
-- title: Filter by registration date
-- description: Keep the accounts registered after 15 January 2025.
-- objective: Compare a date column with a string literal.
-- expected: Only rows with registration_date later than 2025-01-15.
SELECT nickname, level, registration_date
FROM players
WHERE registration_date > '2025-01-15';

-- example: filter-by-level-and-rank
-- title: Filter by level and rank
-- description: High-level Gold players only: two conditions joined with AND.
-- objective: Require both conditions to be true.
-- expected: Rows with level above 40 and the Gold rank.
SELECT nickname, level, rank_title
FROM players
WHERE level > 40
  AND rank_title = 'Gold';

-- example: filter-by-guild-and-rating
-- title: Filter by guild, rating and activity
-- description: Two guilds, a rating above 2000 and a recent login, combined with OR and AND.
-- objective: Use parentheses so the OR group is evaluated first.
-- expected: Rows from either guild that also pass the rating and date checks.
SELECT nickname, guild, rating, last_login
FROM players
WHERE (guild = 'Грифоны Эрафии' OR guild = 'Фениксы Конфлюкса')
  AND rating > 2000
  AND last_login > '2026-06-01';

-- example: filter-not-in-dates
-- title: Exclude values with NOT IN
-- description: Remove the rows registered on two specific dates.
-- objective: Exclude a list of values instead of comparing one by one.
-- expected: Rows registered on any other date.
SELECT nickname, registration_date
FROM players
WHERE registration_date NOT IN ('2025-01-15', '2025-02-10');

-- example: filter-without-guild
-- title: Filter players without a guild
-- description: NULL is not a value, so the test is IS NULL rather than = NULL.
-- objective: Recognize NULL and test it correctly.
-- expected: Rows whose guild column is empty.
SELECT nickname, guild
FROM players
WHERE guild IS NULL;
