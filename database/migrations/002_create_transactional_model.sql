-- =============================================
-- DENGUEWATCH NEA
-- Migration: 002_create_transactional_model
-- Purpose: Base transaccional normalizada (schema silver)
--
-- Modelo relacional en 3FN con los datos limpios del notebook 01:
--   provincias 1:N departamentos
--   departamentos N:N semanas_epidemiologicas  -> notificaciones_dengue
--     (tabla asociativa que además registra el grupo de edad y los casos)
--   provincias / semanas -> clima_semanal, rio_semanal
--   semanas -> enso_semanal
--
-- La ejecuta scripts/cargar_base.py, que después carga los datos.
-- Es re-ejecutable: borra y recrea las tablas.
-- =============================================

BEGIN;

DROP TABLE IF EXISTS
    silver.notificaciones_dengue,
    silver.clima_semanal,
    silver.rio_semanal,
    silver.enso_semanal,
    silver.boletines_temporada,
    silver.cobertura_casos,
    silver.departamentos,
    silver.grupos_etarios,
    silver.semanas_epidemiologicas,
    silver.provincias
CASCADE;


-- ---------------------------------------------
-- Provincias (código INDEC: 18 = Corrientes, 22 = Chaco, 99 = desconocida)
-- ---------------------------------------------
CREATE TABLE silver.provincias (
    id_provincia SMALLINT     NOT NULL,
    nombre       VARCHAR(60)  NOT NULL,

    CONSTRAINT provincias_pkey PRIMARY KEY (id_provincia),
    CONSTRAINT provincias_nombre_key UNIQUE (nombre)
);


-- ---------------------------------------------
-- Departamentos (1:N con provincias)
-- El código de departamento del INDEC se repite entre provincias
-- (el 7 es Almirante Brown en Chaco y Bella Vista en Corrientes),
-- por eso la clave es el código completo: provincia * 1000 + departamento.
-- ---------------------------------------------
CREATE TABLE silver.departamentos (
    id_departamento     INTEGER      NOT NULL,
    id_provincia        SMALLINT     NOT NULL,
    codigo_departamento SMALLINT     NOT NULL,
    nombre              VARCHAR(100) NOT NULL,
    geom                public.GEOMETRY(MultiPolygon, 4326),   -- contorno (IGN); NULL fuera del NEA

    CONSTRAINT departamentos_pkey PRIMARY KEY (id_departamento),
    CONSTRAINT departamentos_provincia_fkey
        FOREIGN KEY (id_provincia) REFERENCES silver.provincias (id_provincia),
    CONSTRAINT departamentos_provincia_codigo_key UNIQUE (id_provincia, codigo_departamento),
    CONSTRAINT departamentos_id_coherente
        CHECK (id_departamento = id_provincia * 1000 + codigo_departamento)
);

CREATE INDEX idx_departamentos_geom ON silver.departamentos USING GIST (geom);


-- ---------------------------------------------
-- Semanas epidemiológicas (id = año * 100 + semana, ej. 202403)
-- La temporada va de la SE31 de un año a la SE30 del siguiente.
-- ---------------------------------------------
CREATE TABLE silver.semanas_epidemiologicas (
    id_semana    INTEGER     NOT NULL,
    anio_epi     SMALLINT    NOT NULL,
    se           SMALLINT    NOT NULL,
    fecha_inicio DATE        NOT NULL,
    temporada    VARCHAR(9)  NOT NULL,

    CONSTRAINT semanas_pkey PRIMARY KEY (id_semana),
    CONSTRAINT semanas_anio_se_key UNIQUE (anio_epi, se),
    CONSTRAINT semanas_fecha_key UNIQUE (fecha_inicio),
    CONSTRAINT semanas_se_valida CHECK (se BETWEEN 1 AND 53),
    CONSTRAINT semanas_id_coherente CHECK (id_semana = anio_epi * 100 + se)
);


-- ---------------------------------------------
-- Grupos de edad del Sistema Nacional de Vigilancia
-- ---------------------------------------------
CREATE TABLE silver.grupos_etarios (
    id_grupo    SMALLINT     NOT NULL,
    descripcion VARCHAR(60)  NOT NULL,

    CONSTRAINT grupos_etarios_pkey PRIMARY KEY (id_grupo),
    CONSTRAINT grupos_etarios_descripcion_key UNIQUE (descripcion)
);


-- ---------------------------------------------
-- Notificaciones de dengue: relación N:N entre departamentos y semanas
-- (un departamento tiene casos en muchas semanas y en una semana hay casos
-- en muchos departamentos), detallada por grupo de edad.
-- ---------------------------------------------
CREATE TABLE silver.notificaciones_dengue (
    id_departamento INTEGER  NOT NULL,
    id_semana       INTEGER  NOT NULL,
    id_grupo        SMALLINT NOT NULL,
    casos           INTEGER  NOT NULL,

    CONSTRAINT notificaciones_pkey PRIMARY KEY (id_departamento, id_semana, id_grupo),
    CONSTRAINT notificaciones_departamento_fkey
        FOREIGN KEY (id_departamento) REFERENCES silver.departamentos (id_departamento),
    CONSTRAINT notificaciones_semana_fkey
        FOREIGN KEY (id_semana) REFERENCES silver.semanas_epidemiologicas (id_semana),
    CONSTRAINT notificaciones_grupo_fkey
        FOREIGN KEY (id_grupo) REFERENCES silver.grupos_etarios (id_grupo),
    CONSTRAINT notificaciones_casos_positivos CHECK (casos > 0)
);

CREATE INDEX idx_notificaciones_semana ON silver.notificaciones_dengue (id_semana);


-- ---------------------------------------------
-- Período cubierto por los datos de casos.
-- Fuera de este rango "sin notificaciones" significa "sin dato", no "cero casos".
-- ---------------------------------------------
CREATE TABLE silver.cobertura_casos (
    fuente       VARCHAR(120) NOT NULL,
    desde_semana INTEGER      NOT NULL,
    hasta_semana INTEGER      NOT NULL,

    CONSTRAINT cobertura_casos_pkey PRIMARY KEY (fuente),
    CONSTRAINT cobertura_desde_fkey
        FOREIGN KEY (desde_semana) REFERENCES silver.semanas_epidemiologicas (id_semana),
    CONSTRAINT cobertura_hasta_fkey
        FOREIGN KEY (hasta_semana) REFERENCES silver.semanas_epidemiologicas (id_semana),
    CONSTRAINT cobertura_rango_valido CHECK (desde_semana <= hasta_semana)
);


-- ---------------------------------------------
-- Clima semanal por provincia (estación de la capital: Resistencia / Corrientes)
-- ---------------------------------------------
CREATE TABLE silver.clima_semanal (
    id_provincia SMALLINT         NOT NULL,
    id_semana    INTEGER          NOT NULL,
    temp_media   DOUBLE PRECISION,
    temp_max     DOUBLE PRECISION,
    temp_min     DOUBLE PRECISION,
    lluvia_mm    DOUBLE PRECISION,
    dias_lluvia  SMALLINT,
    humedad      DOUBLE PRECISION,

    CONSTRAINT clima_semanal_pkey PRIMARY KEY (id_provincia, id_semana),
    CONSTRAINT clima_provincia_fkey
        FOREIGN KEY (id_provincia) REFERENCES silver.provincias (id_provincia),
    CONSTRAINT clima_semana_fkey
        FOREIGN KEY (id_semana) REFERENCES silver.semanas_epidemiologicas (id_semana),
    CONSTRAINT clima_lluvia_no_negativa CHECK (lluvia_mm >= 0),
    CONSTRAINT clima_humedad_valida CHECK (humedad BETWEEN 0 AND 100)
);


-- ---------------------------------------------
-- Altura semanal del río Paraná (puerto Corrientes / Barranqueras)
-- ---------------------------------------------
CREATE TABLE silver.rio_semanal (
    id_provincia      SMALLINT         NOT NULL,
    id_semana         INTEGER          NOT NULL,
    rio_altura_media  DOUBLE PRECISION,
    rio_altura_max    DOUBLE PRECISION,
    dias_sobre_alerta SMALLINT,

    CONSTRAINT rio_semanal_pkey PRIMARY KEY (id_provincia, id_semana),
    CONSTRAINT rio_provincia_fkey
        FOREIGN KEY (id_provincia) REFERENCES silver.provincias (id_provincia),
    CONSTRAINT rio_semana_fkey
        FOREIGN KEY (id_semana) REFERENCES silver.semanas_epidemiologicas (id_semana),
    CONSTRAINT rio_dias_alerta_validos CHECK (dias_sobre_alerta BETWEEN 0 AND 7)
);


-- ---------------------------------------------
-- Índices de El Niño (NOAA): uno por semana, iguales para todo el NEA
-- ---------------------------------------------
CREATE TABLE silver.enso_semanal (
    id_semana   INTEGER          NOT NULL,
    nino34_anom DOUBLE PRECISION,
    oni         DOUBLE PRECISION,
    fase_enso   VARCHAR(10),                       -- NULL: semanas sin ONI publicado todavía

    CONSTRAINT enso_semanal_pkey PRIMARY KEY (id_semana),
    CONSTRAINT enso_semana_fkey
        FOREIGN KEY (id_semana) REFERENCES silver.semanas_epidemiologicas (id_semana),
    CONSTRAINT enso_fase_valida CHECK (fase_enso IN ('La Niña', 'Neutral', 'El Niño'))
);


-- ---------------------------------------------
-- Totales por temporada de los Boletines Epidemiológicos Nacionales
-- (temporadas recientes, sin datos semanales todavía)
-- ---------------------------------------------
CREATE TABLE silver.boletines_temporada (
    temporada              VARCHAR(9)  NOT NULL,
    jurisdiccion           VARCHAR(30) NOT NULL,
    fuente                 VARCHAR(20) NOT NULL,
    hasta_se               VARCHAR(12) NOT NULL,
    conf_sav_lab           INTEGER     NOT NULL DEFAULT 0,
    prob_sav               INTEGER     NOT NULL DEFAULT 0,
    conf_cav_lab           INTEGER     NOT NULL DEFAULT 0,
    prob_cav               INTEGER     NOT NULL DEFAULT 0,
    descartados            INTEGER     NOT NULL DEFAULT 0,
    sospechosos_en_estudio INTEGER     NOT NULL DEFAULT 0,
    total_notificados      INTEGER     NOT NULL DEFAULT 0,
    total_confirmados      INTEGER     NOT NULL DEFAULT 0,

    CONSTRAINT boletines_temporada_pkey PRIMARY KEY (temporada, jurisdiccion)
);


COMMENT ON TABLE silver.notificaciones_dengue IS
    'Casos confirmados de dengue por departamento, semana epidemiológica y grupo de edad (Ministerio de Salud)';
COMMENT ON TABLE silver.cobertura_casos IS
    'Rango de semanas con datos de casos: fuera de él no hay dato, no cero casos';

COMMIT;
