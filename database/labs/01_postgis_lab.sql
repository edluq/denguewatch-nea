-- =============================================
-- DENGUEWATCH NEA
-- PostGIS laboratory
-- =============================================

-- 1. PostgreSQL version
SELECT version();

-- 2. PostGIS version
SELECT PostGIS_Full_Version();

-- 3. Available locations
SELECT
    id_localidad,
    nombre,
    provincia,
    ST_X(ubicacion) AS longitud,
    ST_Y(ubicacion) AS latitud
FROM sandbox.localidades
ORDER BY provincia, nombre;

-- 4. Locations per province
SELECT
    provincia,
    COUNT(*) AS total_localidades
FROM sandbox.localidades
GROUP BY provincia
ORDER BY provincia;

-- 5. Distance between Corrientes and Resistencia
SELECT
    a.nombre AS origen,
    b.nombre AS destino,
    ROUND(
        (
            ST_Distance(
                a.ubicacion::geography,
                b.ubicacion::geography
            ) / 1000
        )::numeric,
        2
    ) AS distancia_km
FROM sandbox.localidades a
CROSS JOIN sandbox.localidades b
WHERE a.nombre = 'Corrientes Capital'
  AND b.nombre = 'Resistencia';

-- 6. Locations within a radius of 200 km
SELECT
    nombre,
    provincia,
    ROUND(
        (
            ST_Distance(
                ubicacion::geography,
                ST_SetSRID(
                    ST_MakePoint(-58.8341, -27.4692),
                    4326
                )::geography
            ) / 1000
        )::numeric,
        2
    ) AS distancia_km
FROM sandbox.localidades
WHERE ST_DWithin(
    ubicacion::geography,
    ST_SetSRID(
        ST_MakePoint(-58.8341, -27.4692),
        4326
    )::geography,
    200000
)
ORDER BY distancia_km;

-- 7. Available indexes
SELECT
    indexname,
    indexdef
FROM pg_indexes
WHERE schemaname = 'sandbox'
  AND tablename = 'localidades';

-- 8. Query execution plan
EXPLAIN (ANALYZE, BUFFERS)
SELECT nombre, provincia
FROM sandbox.localidades
WHERE ST_DWithin(
    ubicacion::geography,
    ST_SetSRID(
        ST_MakePoint(-58.8341, -27.4692),
        4326
    )::geography,
    200000
);