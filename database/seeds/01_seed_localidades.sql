-- =============================================
-- DENGUEWATCH NEA
-- Seed: 01_seed_localidades
-- Purpose: Development and testing sample data
-- =============================================

BEGIN;

INSERT INTO sandbox.localidades (
    nombre,
    provincia,
    ubicacion
)
VALUES
(
    'Corrientes Capital',
    'Corrientes',
    ST_SetSRID(ST_MakePoint(-58.8341, -27.4692), 4326)
),
(
    'Goya',
    'Corrientes',
    ST_SetSRID(ST_MakePoint(-59.2626, -29.1400), 4326)
),
(
    'Ituzaingo',
    'Corrientes',
    ST_SetSRID(ST_MakePoint(-56.6833, -27.5833), 4326)
),
(
    'Mercedes',
    'Corrientes',
    ST_SetSRID(ST_MakePoint(-58.0750, -29.1842), 4326)
),
(
    'Paso de los Libres',
    'Corrientes',
    ST_SetSRID(ST_MakePoint(-57.0899, -29.7131), 4326)
),
(
    'Resistencia',
    'Chaco',
    ST_SetSRID(ST_MakePoint(-58.9867, -27.4514), 4326)
),
(
    'Presidencia Roque Saenz Pena',
    'Chaco',
    ST_SetSRID(ST_MakePoint(-60.4388, -26.7852), 4326)
),
(
    'Villa Angela',
    'Chaco',
    ST_SetSRID(ST_MakePoint(-60.7153, -27.5738), 4326)
),
(
    'Charata',
    'Chaco',
    ST_SetSRID(ST_MakePoint(-61.1870, -27.2144), 4326)
),
(
    'General San Martin',
    'Chaco',
    ST_SetSRID(ST_MakePoint(-59.3417, -26.5375), 4326)
)

ON CONFLICT (nombre, provincia)
DO NOTHING;

ANALYZE sandbox.localidades;

COMMIT;
