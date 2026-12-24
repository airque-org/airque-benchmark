-- First result from AirQue Benchmark v0.1.0 with DuckDB. Run from the top folder of the repository:
--   duckdb < examples/quickstart/quickstart.sql
-- Files in another folder:
--   duckdb -cmd "SET VARIABLE data = 'path/to/files'" < examples/quickstart/quickstart.sql

CREATE TEMP TABLE quality AS
SELECT * FROM read_csv(coalesce(getvariable('data'), 'data/v0.1.0') || '/airport_daily_quality.csv');

-- 1. Days per grade for ground surface, by airport. This is not a ranking.
SELECT icao, iata,
       count(*) FILTER (WHERE fitness_ground_surface = 'usable')          AS usable,
       count(*) FILTER (WHERE fitness_ground_surface = 'caution')         AS caution,
       count(*) FILTER (WHERE fitness_ground_surface = 'not_recommended') AS not_recommended
FROM quality
GROUP BY icao, iata
ORDER BY icao;

-- 2. The days at Frankfurt that are not recommended, with the three measures behind the grade.
SELECT date_utc,
       round(100 * ground_point_ratio_30km, 1)   AS ground_reports_pct,
       round(100 * ground_aircraft_ratio_5km, 1) AS ground_aircraft_pct,
       ground_aircraft_5km
FROM quality
WHERE icao = 'EDDF' AND fitness_ground_surface = 'not_recommended'
ORDER BY date_utc;
