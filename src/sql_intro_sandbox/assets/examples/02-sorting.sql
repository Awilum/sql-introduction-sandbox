-- SQL Introduction Database — examples: Sorting
-- topic: Sorting
-- title: Sorting with ORDER BY
-- description: Sort rows by one or several columns and choose ascending or descending order.
-- chapter: 05-sorting-data
-- level: beginner
--
-- ORDER BY sorts the result. ASC (ascending) is the default; DESC reverses it.
-- When the first column has equal values, the second column breaks the tie.

-- example: sort-by-level
-- title: Sort by level, lowest first
-- description: Sort all players from the lowest level to the highest.
-- objective: Use ORDER BY with the default ascending order.
-- expected: 50 rows, the smallest level first.
SELECT nickname, city, level
FROM players
ORDER BY level ASC;

-- example: sort-by-rating-desc
-- title: Sort by rating, strongest first
-- description: Show the strongest players at the top with ORDER BY ... DESC.
-- objective: Reverse the order of a numeric column.
-- expected: 50 rows, the highest rating first.
SELECT nickname, rank_title, rating
FROM players
ORDER BY rating DESC;

-- example: sort-by-city-and-rating
-- title: Sort by city, then by rating
-- description: Two-level sorting: group the output by city and sort each city by rating.
-- objective: Break ties with a second sort column.
-- expected: 50 rows ordered by city, then by rating inside each city.
SELECT city, nickname, rating
FROM players
ORDER BY city ASC,
         rating DESC;
