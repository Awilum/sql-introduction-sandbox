-- SQL Introduction Database — examples: Aliases
-- topic: Aliases
-- title: Aliases with AS
-- description: Give columns and tables readable names in the result set.
-- chapter: 07-aliases
-- level: beginner
--
-- AS renames a column in the output only; the table itself is unchanged.
-- Table aliases keep long queries short and readable.

-- example: alias-columns
-- title: Alias columns for a report
-- description: Rename id, nickname, level, rank and rating into readable report headers.
-- objective: Change the column names of a result without changing the table.
-- expected: 50 rows with names such as player_id and player_name.
SELECT id AS player_id,
       nickname AS player_name,
       level AS player_level,
       rank_title AS player_rank,
       rating AS competitive_rating
FROM players;

-- example: alias-table
-- title: Alias the table
-- description: Use p as a short name for players and qualify each column with it.
-- objective: Read and write table aliases in longer queries.
-- expected: The same rows, with columns written as p.id and p.nickname.
SELECT p.id,
       p.nickname AS player_name,
       p.city
FROM players AS p;
