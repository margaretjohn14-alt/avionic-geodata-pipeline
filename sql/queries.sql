-- Query 1: obstacle count per type, and how many have no height
SELECT
    CASE
        WHEN other_tags LIKE '%"generator:source"=>"wind"%' THEN 'wind turbine'
        WHEN other_tags LIKE '%"power"=>"tower"%'           THEN 'power tower'
        ELSE man_made
    END AS obstacle_type,
    count(*)                                  AS total,
    count(*) FILTER (WHERE height_m IS NULL)  AS without_height,
    count(height_m)                           AS with_height
FROM obstacles
GROUP BY obstacle_type
ORDER BY total DESC;

-- Query 2: obstacles within 2 km of the Karlsruhe centre, nearest first
SELECT
    name,
    CASE
        WHEN other_tags LIKE '%"generator:source"=>"wind"%' THEN 'wind turbine'
        WHEN other_tags LIKE '%"power"=>"tower"%'           THEN 'power tower'
        ELSE man_made
    END AS obstacle_type,
    height_m,
    top_elev_est_m,
    round(ST_Distance(
        geometry::geography,
        ST_SetSRID(ST_MakePoint(8.4037, 49.0069), 4326)::geography
    )::numeric) AS distance_m
FROM obstacles
WHERE ST_DWithin(
    geometry::geography,
    ST_SetSRID(ST_MakePoint(8.4037, 49.0069), 4326)::geography,
    2000
)
ORDER BY distance_m;

-- Query 3: 10 highest estimated obstacle tops
SELECT 
    name,
    CASE
        WHEN other_tags LIKE '%"generator:source"=>"wind"%' THEN 'wind turbine'
        WHEN other_tags LIKE '%"power"=>"tower"%'           THEN 'power tower'
        ELSE man_made
    END AS obstacle_type,
    height_m,
    ground_elev_m,
    top_elev_est_m,
    round(ST_Distance(
        geometry::geography,
        ST_SetSRID(ST_MakePoint(8.4037, 49.0069), 4326)::geography
    )::numeric) AS distance_m
FROM obstacles
WHERE top_elev_est_m IS NOT NULL
ORDER BY top_elev_est_m DESC
LIMIT 10;

-- Query 4: obstacles within 1 km of the Karlsruhe to Pforzheim line (20 nearest)
WITH route AS (
    SELECT ST_SetSRID(
               ST_MakeLine(
                   ST_MakePoint(8.4037, 49.0069),
                   ST_MakePoint(8.7050, 48.8920)),
               4326)::geography AS line
)
SELECT
    name,
    CASE
        WHEN other_tags LIKE '%"generator:source"=>"wind"%' THEN 'wind turbine'
        WHEN other_tags LIKE '%"power"=>"tower"%'           THEN 'power tower'
        ELSE man_made
    END AS obstacle_type,
    height_m,
    ground_elev_m,
    top_elev_est_m,
    round(ST_Distance(obstacles.geometry::geography, route.line)::numeric) AS distance_m
FROM obstacles, route
WHERE ST_DWithin(obstacles.geometry::geography, route.line, 1000)
ORDER BY distance_m
LIMIT 20;

-- Query 4b: corridor summary by type
WITH route AS (
    SELECT ST_SetSRID(ST_MakeLine(ST_MakePoint(8.4037, 49.0069), ST_MakePoint(8.7050, 48.8920)), 4326)::geography AS line
)
SELECT CASE
           WHEN other_tags LIKE '%"generator:source"=>"wind"%' THEN 'wind turbine'
           WHEN other_tags LIKE '%"power"=>"tower"%'           THEN 'power tower'
           ELSE man_made
       END AS obstacle_type,
       count(*) AS total
FROM obstacles, route
WHERE ST_DWithin(obstacles.geometry::geography, route.line, 1000)
GROUP BY obstacle_type
ORDER BY total DESC;
        