# Modelo de datos

La base tiene dos capas, las dos en PostgreSQL 16 + PostGIS:

| Capa | Schema | Para qué | Se crea con |
|---|---|---|---|
| Transaccional | `silver` | Datos limpios y normalizados (3FN), con claves e integridad | `database/migrations/002_create_transactional_model.sql` |
| Analítica | `gold` | Modelo estrella y vistas listas para el dashboard | `database/migrations/003_create_star_schema.sql` |

Todo se carga con un solo comando (ver [Cómo cargar la base](#cómo-cargar-la-base)).

## Base transaccional (`silver`)

```mermaid
erDiagram
    provincias ||--o{ departamentos : tiene
    departamentos ||--o{ notificaciones_dengue : registra
    semanas_epidemiologicas ||--o{ notificaciones_dengue : "en la semana"
    grupos_etarios ||--o{ notificaciones_dengue : "por edad"
    provincias ||--o{ clima_semanal : ""
    semanas_epidemiologicas ||--o{ clima_semanal : ""
    provincias ||--o{ rio_semanal : ""
    semanas_epidemiologicas ||--o{ rio_semanal : ""
    semanas_epidemiologicas ||--o| enso_semanal : ""

    provincias { smallint id_provincia PK
                 varchar nombre }
    departamentos { int id_departamento PK
                    smallint id_provincia FK
                    smallint codigo_departamento
                    varchar nombre
                    geometry geom }
    semanas_epidemiologicas { int id_semana PK
                              smallint anio_epi
                              smallint se
                              date fecha_inicio
                              varchar temporada }
    grupos_etarios { smallint id_grupo PK
                     varchar descripcion }
    notificaciones_dengue { int id_departamento PK,FK
                            int id_semana PK,FK
                            smallint id_grupo PK,FK
                            int casos }
```

- **Relación N:N:** un departamento tiene casos en muchas semanas y en una semana hay casos en
  muchos departamentos. La tabla asociativa `notificaciones_dengue` resuelve esa relación y además
  guarda el grupo de edad y la cantidad de casos (≈56.500 filas, todo el país 2022–2025).
- **Clave de departamento:** el código del INDEC se repite entre provincias (el 7 es Almirante Brown
  en Chaco y Bella Vista en Corrientes). La clave es el código completo `provincia × 1000 + departamento`
  (ej. `22007`), y un `CHECK` controla que sea coherente.
- **Geometría:** los 50 departamentos de Chaco y Corrientes guardan su contorno (`MultiPolygon`,
  EPSG:4326, fuente IGN) con índice espacial GIST.
- Tablas de contexto: `clima_semanal`, `rio_semanal` (provincia × semana), `enso_semanal` (semana),
  `boletines_temporada` (totales de los BEN) y `cobertura_casos` (rango de semanas con datos de casos).

## Modelo estrella (`gold`)

```mermaid
erDiagram
    dim_departamento ||--o{ fact_casos_dengue : ""
    dim_tiempo ||--o{ fact_casos_dengue : ""
    dim_grupo_etario ||--o{ fact_casos_dengue : ""
    dim_tiempo ||--o{ fact_ambiente_semanal : ""
```

| Tabla | Grano | Contenido |
|---|---|---|
| `fact_casos_dengue` | departamento × semana × grupo de edad | casos |
| `fact_ambiente_semanal` | provincia × semana | temperatura, lluvia, humedad, altura del Paraná, Niño 3.4, ONI |
| `dim_tiempo` | semana epidemiológica | año, SE, fecha, mes, temporada, fase de El Niño, si hay datos de casos |
| `dim_departamento` | departamento | nombre, código INDEC, provincia, contorno PostGIS |
| `dim_grupo_etario` | grupo de edad | descripción |

**Criterios de desnormalización**

- `dim_departamento` incluye el nombre de la provincia: el dashboard siempre filtra por provincia y
  así se evita un join extra.
- `dim_tiempo` incluye la temporada y la fase de El Niño: son atributos de la semana por los que se
  filtra y agrupa.
- `fact_ambiente_semanal` junta en una fila lo que en `silver` son tres tablas (clima, río, El Niño).
- El ONI se publica con atraso: en `gold` se arrastra el último valor publicado.
- Fuera del período con datos de casos (SE1/2022 – SE38/2025) los casos quedan en `NULL` (sin dato),
  no en cero.

**Vistas del dashboard** (mismas columnas que `dashboard/datos.py`):
`gold.vw_nea_semanal`, `gold.vw_casos_departamento`, `gold.vw_ben_temporadas`.

## Cómo cargar la base

Requisitos: la base levantada (`docker compose up -d`) y los archivos de `data/silver/`
(incluido `departamentos_nea.geojson`, que genera `python scripts/preparar_departamentos_geo.py`).

```bash
python -m scripts.cargar_base
```

El script crea `silver`, carga los datos, arma `gold`, crea el usuario de solo lectura del dashboard
(`DASHBOARD_DB_USUARIO` / `DASHBOARD_DB_PASSWORD` del `.env`) y verifica los totales contra los
archivos. Es re-ejecutable: cada corrida recrea las tablas. Para que el dashboard lea de la base:
`DASHBOARD_FUENTE=postgres` en el `.env`.

El usuario del dashboard solo tiene `SELECT` sobre `gold`: no puede leer `silver` ni modificar nada.
