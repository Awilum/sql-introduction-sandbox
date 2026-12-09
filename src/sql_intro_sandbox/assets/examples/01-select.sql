-- SQL Introduction Database — examples: Basic SELECT
-- topic: SELECT
-- title: Basic SELECT
-- description: Retrieve every column, then only the columns you need. DISTINCT removes duplicate values.
-- chapter: 04-querying-data
-- level: beginner
--
-- SELECT tells the database which columns to return and FROM tells it
-- which table to read them from. The asterisk (*) means "all columns".
-- Every block below is one example: the metadata comments are followed by
-- exactly one statement that can be run on its own.

-- example: select-all-players
-- title: Select all players
-- description: Retrieve all 50 records with every column of the players table.
-- objective: Read a whole table before you start filtering it.
-- expected: 50 rows and 14 columns.
SELECT * FROM players;

-- example: select-specific-columns
-- title: Select specific columns
-- description: Ask for nickname, level and rating only, instead of all 14 columns.
-- objective: Return the narrowest result that still answers the question.
-- expected: 50 rows and 3 columns.
SELECT nickname,
       level,
       rating
FROM players;

-- example: select-distinct-cities
-- title: Select distinct cities
-- description: Many players live in the same city, so DISTINCT removes the duplicates.
-- objective: See the list of cities that appear in the table.
-- expected: One row per city, sorted by no particular order.
SELECT DISTINCT city
FROM players;

-- example: select-distinct-rank-guild
-- title: Select distinct rank and guild pairs
-- description: DISTINCT works on the whole row, so each unique combination appears once.
-- objective: Understand that DISTINCT applies to all selected columns together.
-- expected: One row per rank and guild combination, including the NULL guild.
SELECT DISTINCT rank_title, guild
FROM players;
