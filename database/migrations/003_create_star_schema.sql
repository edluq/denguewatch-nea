-- =============================================
-- DENGUEWATCH NEA
-- Migration: 003_create_star_schema
-- Purpose: Modelo estrella analítico (schema gold) + vistas del dashboard
--
-- Se arma a partir de la base transaccional (silver), así que se ejecuta
-- DESPUÉS de cargar silver. Es re-ejecutable: borra y recrea gold.
--
-- Criterios de desnormalización:
--   * dim_departamento lleva el nombre de la provincia (evita un join en cada consulta).
--   * dim_tiempo lleva temporada, mes y fase de El Niño de la semana: son atributos
--     de la semana por los que el dashboard filtra y agrupa.
--   * fact_ambiente_semanal junta clima, río y El Niño en una sola fila por
--     provincia y semana (en silver son tres tablas).
--   * Las vistas vw_* entregan tablas "anchas" listas para graficar.
-- =============================================

BEGIN;

DROP VIEW IF EXISTS gold.vw_nea_semanal, gold.vw_casos_departamento, gold.vw_ben_temporadas;
DROP TABLE IF EXISTS
    gold.fact_casos_dengue,
    gold.fact_ambiente_semanal,
    gold.dim_departamento,
    gold.dim_tiempo,
    gold.dim_grupo_etario
CASCADE;


-- ---------------------------------------------
-- El Niño "completo": el ONI es trimestral y la NOAA lo publica con atraso, así que
-- las últimas semanas no lo tienen. Se arrastra el último valor publicado (igual
-- que en el notebook de limpieza). La tabla temporal desaparece al terminar.
-- ---------------------------------------------
CREATE TEMP TABLE enso_completo ON COMMIT DROP AS
WITH grupos AS (
    SELECT *, COUNT(oni) OVER (ORDER BY id_semana) AS bloque   -- cambia cada vez que hay ONI nuevo
    FROM silver.enso_semanal
)
SELECT
    id_semana,
    nino34_anom,
    FIRST_VALUE(oni)       OVER (PARTITION BY bloque ORDER BY id_semana) AS oni,
    FIRST_VALUE(fase_enso) OVER (PARTITION BY bloque ORDER BY id_semana) AS fase_enso
FROM grupos;


-- ---------------------------------------------
-- Dimensión tiempo: una fila por semana epidemiológica
-- ---------------------------------------------
CREATE TABLE gold.dim_tiempo AS
SELECT
    s.id_semana,
    s.anio_epi,
    s.se,
    s.fecha_inicio                                   AS semana_inicio,
    EXTRACT(MONTH FROM s.fecha_inicio)::SMALLINT     AS mes,
    s.temporada,
    e.fase_enso,
    -- ¿Hay datos de casos para esta semana? (fuera del rango: sin dato, no cero)
    (s.id_semana BETWEEN c.desde_semana AND c.hasta_semana) AS con_datos_casos
FROM silver.semanas_epidemiologicas s
LEFT JOIN enso_completo e ON e.id_semana = s.id_semana
CROSS JOIN (SELECT MIN(desde_semana) AS desde_semana, MAX(hasta_semana) AS hasta_semana
            FROM silver.cobertura_casos) c;

ALTER TABLE gold.dim_tiempo ADD CONSTRAINT dim_tiempo_pkey PRIMARY KEY (id_semana);


-- ---------------------------------------------
-- Dimensión departamento (con provincia y contorno PostGIS)
-- ---------------------------------------------
CREATE TABLE gold.dim_departamento AS
SELECT
    d.id_departamento        AS id_indec,
    d.codigo_departamento    AS id_depto_indec,
    d.nombre                 AS departamento,
    p.id_provincia,
    p.nombre                 AS provincia,
    d.geom
FROM silver.departamentos d
JOIN silver.provincias p ON p.id_provincia = d.id_provincia;

ALTER TABLE gold.dim_departamento ADD CONSTRAINT dim_departamento_pkey PRIMARY KEY (id_indec);
CREATE INDEX idx_dim_departamento_geom ON gold.dim_departamento USING GIST (geom);


-- ---------------------------------------------
-- Dimensión grupo de edad
-- ---------------------------------------------
CREATE TABLE gold.dim_grupo_etario AS
SELECT id_grupo, descripcion AS grupo_etario
FROM silver.grupos_etarios;

ALTER TABLE gold.dim_grupo_etario ADD CONSTRAINT dim_grupo_etario_pkey PRIMARY KEY (id_grupo);


-- ---------------------------------------------
-- Hecho 1: casos de dengue (grano: departamento x semana x grupo de edad)
-- ---------------------------------------------
CREATE TABLE gold.fact_casos_dengue AS
SELECT id_departamento AS id_indec, id_semana, id_grupo, casos
FROM silver.notificaciones_dengue;

ALTER TABLE gold.fact_casos_dengue
    ADD CONSTRAINT fact_casos_pkey PRIMARY KEY (id_indec, id_semana, id_grupo),
    ADD CONSTRAINT fact_casos_departamento_fkey FOREIGN KEY (id_indec) REFERENCES gold.dim_departamento (id_indec),
    ADD CONSTRAINT fact_casos_tiempo_fkey FOREIGN KEY (id_semana) REFERENCES gold.dim_tiempo (id_semana),
    ADD CONSTRAINT fact_casos_grupo_fkey FOREIGN KEY (id_grupo) REFERENCES gold.dim_grupo_etario (id_grupo);

CREATE INDEX idx_fact_casos_semana ON gold.fact_casos_dengue (id_semana);


-- ---------------------------------------------
-- Hecho 2: ambiente (grano: provincia x semana) = clima + río + El Niño
-- ---------------------------------------------
CREATE TABLE gold.fact_ambiente_semanal AS
SELECT
    c.id_provincia,
    c.id_semana,
    c.temp_media, c.temp_max, c.temp_min, c.lluvia_mm, c.dias_lluvia, c.humedad,
    r.rio_altura_media, r.rio_altura_max, r.dias_sobre_alerta,
    e.nino34_anom, e.oni
FROM silver.clima_semanal c
LEFT JOIN silver.rio_semanal  r ON r.id_provincia = c.id_provincia AND r.id_semana = c.id_semana
LEFT JOIN enso_completo e ON e.id_semana = c.id_semana;

ALTER TABLE gold.fact_ambiente_semanal
    ADD CONSTRAINT fact_ambiente_pkey PRIMARY KEY (id_provincia, id_semana),
    ADD CONSTRAINT fact_ambiente_tiempo_fkey FOREIGN KEY (id_semana) REFERENCES gold.dim_tiempo (id_semana);


-- =============================================
-- Vistas para el dashboard (mismas columnas que los contratos de dashboard/datos.py)
-- =============================================

-- Una fila por provincia y semana: casos + clima + río + El Niño
CREATE VIEW gold.vw_nea_semanal AS
WITH casos_provincia AS (
    SELECT d.id_provincia, f.id_semana, SUM(f.casos) AS casos
    FROM gold.fact_casos_dengue f
    JOIN gold.dim_departamento d ON d.id_indec = f.id_indec
    GROUP BY d.id_provincia, f.id_semana
)
SELECT
    p.nombre            AS provincia,
    t.anio_epi,
    t.se,
    t.semana_inicio,
    t.temporada,
    CASE WHEN t.con_datos_casos THEN COALESCE(cp.casos, 0) END AS casos,
    a.temp_media, a.temp_max, a.temp_min, a.lluvia_mm, a.dias_lluvia, a.humedad,
    a.rio_altura_media, a.rio_altura_max, a.dias_sobre_alerta,
    a.nino34_anom, a.oni, t.fase_enso
FROM gold.fact_ambiente_semanal a
JOIN gold.dim_tiempo t       ON t.id_semana = a.id_semana
JOIN silver.provincias p     ON p.id_provincia = a.id_provincia
LEFT JOIN casos_provincia cp ON cp.id_provincia = a.id_provincia AND cp.id_semana = a.id_semana
ORDER BY p.nombre, t.semana_inicio;


-- Una fila por departamento y semana (con ceros), solo en el período con datos
CREATE VIEW gold.vw_casos_departamento AS
WITH casos AS (
    SELECT id_indec, id_semana, SUM(casos) AS casos
    FROM gold.fact_casos_dengue
    GROUP BY id_indec, id_semana
)
SELECT
    d.provincia,
    d.departamento,
    d.id_depto_indec,
    t.anio_epi,
    t.se,
    t.semana_inicio,
    t.temporada,
    COALESCE(c.casos, 0) AS casos
FROM gold.dim_departamento d
CROSS JOIN gold.dim_tiempo t
LEFT JOIN casos c ON c.id_indec = d.id_indec AND c.id_semana = t.id_semana
WHERE t.con_datos_casos;


-- Totales de los Boletines Epidemiológicos Nacionales
CREATE VIEW gold.vw_ben_temporadas AS
SELECT temporada, fuente, hasta_se, jurisdiccion,
       total_notificados, sospechosos_en_estudio, descartados,
       conf_sav_lab, prob_sav, conf_cav_lab, prob_cav, total_confirmados
FROM silver.boletines_temporada
ORDER BY temporada, jurisdiccion;


COMMENT ON TABLE gold.fact_casos_dengue IS 'Hechos: casos de dengue por departamento, semana y grupo de edad';
COMMENT ON TABLE gold.fact_ambiente_semanal IS 'Hechos: clima, río Paraná y El Niño por provincia y semana';
COMMENT ON VIEW gold.vw_nea_semanal IS 'Dashboard: serie semanal por provincia (casos NULL = sin dato)';

COMMIT;
