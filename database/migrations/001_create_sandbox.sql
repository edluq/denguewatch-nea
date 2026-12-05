-- =============================================
-- DENGUEWATCH NEA
-- Migration: 001_create_sandbox
-- Purpose: Development and testing environment
-- =============================================

BEGIN;

CREATE SCHEMA IF NOT EXISTS sandbox;

CREATE TABLE IF NOT EXISTS sandbox.localidades (
    id_localidad INTEGER GENERATED ALWAYS AS IDENTITY,
    nombre VARCHAR(100) NOT NULL,
    provincia VARCHAR(100) NOT NULL,
    ubicacion public.GEOMETRY(Point, 4326) NOT NULL,

    CONSTRAINT localidades_pkey
        PRIMARY KEY (id_localidad),

    CONSTRAINT localidades_nombre_provincia_key
        UNIQUE (nombre, provincia)
);

CREATE INDEX IF NOT EXISTS idx_localidades_ubicacion
    ON sandbox.localidades
    USING GIST (ubicacion);

CREATE INDEX IF NOT EXISTS idx_localidades_geography
    ON sandbox.localidades
    USING GIST ((ubicacion::public.geography));

COMMENT ON SCHEMA sandbox IS
    'Development and testing environment';

COMMENT ON TABLE sandbox.localidades IS
    'Geospatial sample locations for testing';

COMMIT;