-- SQL Introduction Database — examples: Aggregate Functions
-- topic: Aggregate Functions
-- title: Aggregate Functions
-- description: Summarise a whole table with COUNT, SUM, AVG, MIN and MAX.
-- chapter: 09-aggregate-functions
-- level: beginner
--
-- Aggregate functions turn many rows into a single value.
-- COUNT(*) counts rows; the other functions ignore NULL values.

-- example: aggregate-count-players
-- title: Count all players
-- description: How many rows does the players table hold?
-- objective: Count rows with COUNT(*).
-- expected: A single row with the value 50.
SELECT COUNT(*)
FROM players;

-- example: aggregate-sum-wins-by-guild
-- title: Sum wins of one guild
-- description: Total wins won by the Фениксы Конфлюкса guild.
-- objective: Add up a column inside a filtered set of rows.
-- expected: A single row with the total number of wins.
SELECT SUM(wins)
FROM players
WHERE guild = 'Фениксы Конфлюкса';

-- example: aggregate-average-rating-gold
-- title: Average rating of Gold players
-- description: The mean rating of players who hold the Gold rank.
-- objective: Use AVG together with WHERE.
-- expected: A single row with the average rating.
SELECT AVG(rating)
FROM players
WHERE rank_title = 'Gold';

-- example: aggregate-min-level
-- title: Lowest level in the table
-- description: The smallest level value of all players.
-- objective: Read the minimum of a column with MIN.
-- expected: A single row with the lowest level.
SELECT MIN(level)
FROM players;

-- example: aggregate-max-wins
-- title: Highest win count
-- description: The largest wins value in the whole table.
-- objective: Read the maximum of a column with MAX.
-- expected: A single row with the highest number of wins.
SELECT MAX(wins)
FROM players;
