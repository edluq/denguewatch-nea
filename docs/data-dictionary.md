
# Data Dictionary — DengueWatch NEA

## 1. Información general

| Campo | Valor |
|---|---|
| Proyecto | DengueWatch NEA |
| Versión | 1.0 |
| Fecha | 04/12/2026 |
| Responsable | Analytics Engineering |
| Colaboradores | Data Engineering / Cloud & DataOps |
| Estado | Diccionario inicial |

## 2. Propósito

Documentar las estructuras de datos,
tipos, restricciones, relaciones, unidades
y reglas de calidad del proyecto.

Establecer un contrato común entre
los componentes de extracción, transformación,
almacenamiento, análisis y visualización.

## 3. Estados de implementación

| Estado | Significado |
|---|---|
| Implementado | Existe físicamente |
| Validado | Fue comprobado mediante pruebas |
| Propuesto | Diseño preliminar |
| Pendiente | Requiere evaluación |

Las estructuras propuestas no deberán
interpretarse como tablas existentes.

## 4. Convenciones de nombres

Para nuevos modelos:

- Utilizar snake_case.
- Evitar espacios.
- Evitar caracteres especiales.
- Utilizar nombres descriptivos.
- Mantener consistencia semántica.
- Documentar unidades.
- Identificar claves primarias.
- Identificar claves foráneas.

Prefijos propuestos:

| Prefijo | Propósito |
|---|---|
| stg_ | Staging |
| dim_ | Dimensión |
| fact_ | Tabla de hechos |
| int_ | Modelo intermedio |
| mart_ | Modelo de consumo analítico |

Los nombres existentes en sandbox se conservan.

## 5. Esquemas PostgreSQL

| Esquema | Propósito | Estado |
|---|---|---|
| bronze | Datos de origen y staging | Creado |
| silver | Datos normalizados | Creado |
| gold | Modelos analíticos | Creado |
| audit | Auditoría y metadatos | Creado |
| sandbox | Laboratorio y pruebas | Implementado |

La existencia de un esquema no implica
que sus pipelines o tablas finales
estén implementados.

## 6. Tipos de datos

| Tipo | Uso |
|---|---|
| INTEGER | Identificadores y cantidades |
| BIGINT | Identificadores o cantidades grandes |
| VARCHAR | Texto de longitud limitada |
| TEXT | Texto variable |
| DATE | Fechas |
| TIMESTAMPTZ | Instantes temporales |
| NUMERIC | Valores decimales exactos |
| DOUBLE PRECISION | Mediciones y coordenadas |
| BOOLEAN | Indicadores lógicos |
| JSONB | Metadatos semiestructurados |
| GEOMETRY | Objetos espaciales |
| GEOGRAPHY | Operaciones geodésicas |

Los tipos definitivos deberán seleccionarse
según los datos reales y sus requerimientos.

## 7. Tabla sandbox.localidades

Estado: implementada y validada.

Propósito: proporcionar un conjunto
reproducible de localidades para pruebas
de infraestructura y procesamiento.

Granularidad: una fila por localidad
de demostración y provincia.

| Campo | Tipo PostgreSQL | Nulo | Descripción |
|---|---|---|---|
| id_localidad | INTEGER | No | Identificador interno |
| nombre | VARCHAR(100) | No | Nombre de localidad |
| provincia | VARCHAR(100) | No | Provincia |
| ubicacion | GEOMETRY(Point,4326) | No | Coordenada geográfica |

### Clave primaria

id_localidad

Generación:

GENERATED ALWAYS AS IDENTITY

### Restricción de unicidad

UNIQUE (nombre, provincia)

### Índices

- localidades_pkey
- localidades_nombre_provincia_key
- idx_localidades_ubicacion
- idx_localidades_geography

Los dos últimos utilizan GiST.

### Sistema de referencia

EPSG:4326 — WGS 84.

Orden de coordenadas:

- X: longitud.
- Y: latitud.

### Observaciones

Los identificadores son internos.

No corresponden necesariamente a códigos
oficiales de localidades.

## 8. Dataset de laboratorio

Cantidad esperada: diez registros.

| Provincia | Localidad |
|---|---|
| Corrientes | Corrientes Capital |
| Corrientes | Goya |
| Corrientes | Ituzaingo |
| Corrientes | Mercedes |
| Corrientes | Paso de los Libres |
| Chaco | Resistencia |
| Chaco | Presidencia Roque Saenz Pena |
| Chaco | Villa Angela |
| Chaco | Charata |
| Chaco | General San Martin |

Los nombres corresponden a los registros
del seed de desarrollo.

No constituyen un nomenclador oficial.

## 9. Dataset extraído

Origen:

sandbox.localidades

Módulo:

src/extract/extract_locations.py

| Campo | Tipo lógico | Descripción |
|---|---|---|
| id_localidad | Entero | Identificador |
| nombre | Texto | Localidad |
| provincia | Texto | Provincia |
| latitud | Decimal | Coordenada Y |
| longitud | Decimal | Coordenada X |

La geometría se descompone mediante:

```sql
SELECT
    id_localidad,
    nombre,
    provincia,
    ST_Y(ubicacion) AS latitud,
    ST_X(ubicacion) AS longitud
FROM sandbox.localidades
ORDER BY provincia, nombre;
```

Resultado histórico:

- Diez filas.
- Cinco columnas.

## 10. Dataset transformado

Módulo:

src/transform/transform_locations.py

| Campo | Tipo lógico | Descripción |
|---|---|---|
| id_localidad | Entero | Identificador interno |
| nombre | Texto | Nombre normalizado |
| provincia | Texto | Provincia normalizada |
| latitud | Decimal | Latitud WGS 84 |
| longitud | Decimal | Longitud WGS 84 |
| codigo_provincia | Texto | Código provincial |
| region | Texto | Región geográfica |
| pais | Texto | País |
| fuente | Texto | Procedencia |
| fecha_procesamiento | Timestamp UTC | Momento de procesamiento |

Resultado histórico:

- Diez filas.
- Diez columnas.

Los tipos físicos pueden variar entre
Pandas, CSV y Parquet.

## 11. Dominios implementados

### Provincia

| Valor | Código |
|---|---|
| Corrientes | 18 |
| Chaco | 22 |

### Región

Valor actual: NEA.

### País

Valor actual: Argentina.

### Fuente

Valor actual: sandbox.postgis_lab.

Los códigos geográficos deben conservarse
como texto cuando corresponda para evitar
pérdida de ceros iniciales.

## 12. Reglas de calidad implementadas

Módulo:

src/validation/validate_locations.py

| ID | Regla |
|---|---|
| DQ-001 | Dataset no vacío |
| DQ-002 | Columnas requeridas presentes |
| DQ-003 | Ausencia de valores nulos requeridos |
| DQ-004 | Identificadores no duplicados |
| DQ-005 | Localidad y provincia no duplicadas |
| DQ-006 | Latitud numérica dentro de rango |
| DQ-007 | Longitud numérica dentro de rango |
| DQ-008 | Provincia permitida |
| DQ-009 | Nombre de localidad no vacío |

Rangos:

- Latitud: desde -90 hasta 90.
- Longitud: desde -180 hasta 180.

Estas validaciones no comprueban por sí solas
que una coordenada pertenezca realmente
a la provincia declarada.

## 13. Archivos exportados

Módulo:

src/load/export_files.py

| Archivo | Formato |
|---|---|
| localidades_demo.csv | CSV UTF-8 |
| localidades_demo.parquet | Parquet |

Directorio:

data/sandbox/

Características:

- Exportación sin índice de Pandas.
- Parquet mediante PyArrow.
- Compresión Snappy.
- Equivalencia de contenido validada.

Los archivos generados no se versionan
en el repositorio.

## 14. Modelo de datos objetivo

Estado: propuesto.

La arquitectura analítica utilizará
dimensiones y tablas de hechos.

Modelos candidatos:

- dim_geography
- dim_epi_week
- fact_dengue_weekly
- fact_weather_weekly
- fact_hydrology_weekly
- fact_population
- mart_dengue_environment

Los nombres y campos deberán revisarse
después del profiling de las fuentes.

## 15. dim_geography

Estado: propuesto.

Esquema objetivo: gold.

Granularidad: una fila por unidad
geográfica y nivel administrativo.

| Campo | Tipo propuesto | Descripción |
|---|---|---|
| geography_id | BIGINT | Clave sustituta |
| geography_level | VARCHAR(30) | Nivel territorial |
| province_code | VARCHAR(2) | Código provincial |
| province_name | VARCHAR(100) | Provincia |
| department_code | VARCHAR(20) | Código departamental |
| department_name | VARCHAR(150) | Departamento |
| locality_code | VARCHAR(30) | Código de localidad |
| locality_name | VARCHAR(150) | Localidad |
| geometry | GEOMETRY | Geometría territorial |
| source_id | VARCHAR(20) | Fuente |

Los campos departamentales y de localidad
podrán ser nulos según el nivel territorial.

No mezclar granularidades sin identificar
explícitamente el nivel de cada registro.

## 16. dim_epi_week

Estado: propuesto.

Granularidad: una fila por semana
epidemiológica y calendario utilizado.

| Campo | Tipo propuesto | Descripción |
|---|---|---|
| epi_week_id | BIGINT | Clave primaria |
| epi_year | SMALLINT | Año epidemiológico |
| epi_week | SMALLINT | Número de semana |
| week_start | DATE | Inicio |
| week_end | DATE | Finalización |
| calendar_code | VARCHAR(30) | Convención utilizada |
| is_complete | BOOLEAN | Semana completa |

Reglas propuestas:

- Semana entre 1 y 53.
- Validar semanas existentes para cada año.
- Inicio anterior o igual al final.
- Unicidad por calendario, año y semana.

No asumir que la semana ISO 8601 coincide
con la semana epidemiológica argentina.

## 17. fact_dengue_weekly

Estado: propuesto.

Granularidad candidata:

Una fila por territorio, semana
y clasificación epidemiológica.

| Campo | Tipo propuesto | Descripción |
|---|---|---|
| dengue_fact_id | BIGINT | Identificador |
| geography_id | BIGINT | Referencia geográfica |
| epi_week_id | BIGINT | Referencia temporal |
| case_classification | VARCHAR(100) | Clasificación |
| case_count | BIGINT | Cantidad de casos |
| source_id | VARCHAR(20) | Fuente |
| source_updated_at | TIMESTAMPTZ | Actualización de origen |
| processed_at | TIMESTAMPTZ | Procesamiento |

La estructura definitiva dependerá
de las columnas y granularidad reales.

Reglas propuestas:

- Conteos no negativos.
- Clasificaciones documentadas.
- Integridad referencial.
- Diferenciar datos faltantes de cero.
- Evitar sumar categorías superpuestas.
- Identificar datos acumulados.

## 18. Datos meteorológicos diarios

Estado: propuesto.

Esquema objetivo: silver.

Modelo candidato: weather_daily.

Granularidad: una fila por punto
meteorológico, fecha y modelo seleccionado.

| Campo | Tipo propuesto | Unidad |
|---|---|---|
| weather_point_id | BIGINT | Identificador |
| observation_date | DATE | Fecha |
| latitude | DOUBLE PRECISION | Grados |
| longitude | DOUBLE PRECISION | Grados |
| temperature_mean | DOUBLE PRECISION | Celsius |
| temperature_min | DOUBLE PRECISION | Celsius |
| temperature_max | DOUBLE PRECISION | Celsius |
| precipitation_sum | DOUBLE PRECISION | mm |
| humidity_mean | DOUBLE PRECISION | % |
| weather_model | VARCHAR(100) | Modelo |
| source_id | VARCHAR(20) | Fuente |

Reglas propuestas:

- Precipitación no negativa.
- Humedad entre 0 y 100.
- Temperatura mínima menor o igual a máxima.
- Coordenadas válidas.
- Fechas válidas.
- Modelo identificado.

Las unidades deberán verificarse contra
la respuesta real de la fuente.

## 19. fact_weather_weekly

Estado: propuesto.

Granularidad: territorio, semana
epidemiológica y método de agregación.

| Campo | Tipo propuesto | Descripción |
|---|---|---|
| weather_fact_id | BIGINT | Identificador |
| geography_id | BIGINT | Territorio |
| epi_week_id | BIGINT | Semana |
| temperature_mean | DOUBLE PRECISION | Temperatura media |
| temperature_min | DOUBLE PRECISION | Mínima semanal |
| temperature_max | DOUBLE PRECISION | Máxima semanal |
| precipitation_total | DOUBLE PRECISION | Precipitación acumulada |
| humidity_mean | DOUBLE PRECISION | Humedad media |
| valid_days | SMALLINT | Días disponibles |
| expected_days | SMALLINT | Días esperados |
| aggregation_method | VARCHAR(100) | Método espacial y temporal |

Las agregaciones deberán considerar
la completitud de las observaciones.

No representar un único punto meteorológico
como promedio provincial sin justificarlo.

## 20. fact_hydrology_weekly

Estado: propuesto.

Granularidad candidata: estación
hidrométrica y semana epidemiológica.

| Campo | Tipo propuesto | Descripción |
|---|---|---|
| hydrology_fact_id | BIGINT | Identificador |
| station_id | VARCHAR(50) | Estación |
| geography_id | BIGINT | Territorio asociado |
| epi_week_id | BIGINT | Semana |
| river_name | VARCHAR(150) | Río |
| water_level_mean | DOUBLE PRECISION | Nivel medio |
| water_level_max | DOUBLE PRECISION | Nivel máximo |
| discharge_mean | DOUBLE PRECISION | Caudal medio |
| valid_days | SMALLINT | Días disponibles |
| source_id | VARCHAR(20) | Fuente |

Unidades candidatas:

- Nivel: metros.
- Caudal: metros cúbicos por segundo.

Las unidades y referencias hidrométricas
deberán verificarse antes de transformar.

Los niveles pueden ser negativos respecto
de determinadas referencias de estación.

No imponer una restricción de nivel
no negativo sin evaluar su significado.

## 21. Indicadores ENSO

Estado: propuesto.

Modelo candidato: climate_enso.

| Campo | Tipo propuesto | Descripción |
|---|---|---|
| enso_id | BIGINT | Identificador |
| index_name | VARCHAR(50) | Índice utilizado |
| period_start | DATE | Inicio del período |
| period_end | DATE | Final del período |
| anomaly_value | DOUBLE PRECISION | Anomalía |
| enso_phase | VARCHAR(30) | Fase |
| source_id | VARCHAR(20) | Fuente |

Dominios candidatos:

- El Nino.
- La Nina.
- Neutral.

La clasificación dependerá del índice
y metodología seleccionados.

No derivar fases mediante umbrales
arbitrarios sin documentar el método.

## 22. fact_population

Estado: propuesto.

Granularidad: territorio, período
y tipo de estimación poblacional.

| Campo | Tipo propuesto | Descripción |
|---|---|---|
| population_id | BIGINT | Identificador |
| geography_id | BIGINT | Territorio |
| reference_year | SMALLINT | Año de referencia |
| population | BIGINT | Habitantes |
| population_type | VARCHAR(50) | Censo o estimación |
| source_id | VARCHAR(20) | Fuente |

Reglas:

- Población positiva para tasas.
- Período identificado.
- Territorio compatible.
- Procedencia documentada.

## 23. mart_dengue_environment

Estado: propuesto.

Propósito: integrar indicadores
epidemiológicos y ambientales para
el análisis y dashboard.

Granularidad objetivo:

Territorio y semana epidemiológica,
con una clasificación de casos definida.

| Campo | Descripción |
|---|---|
| geography_id | Territorio |
| epi_week_id | Semana epidemiológica |
| dengue_cases | Casos seleccionados |
| population | Población de referencia |
| incidence_100k | Incidencia por 100.000 habitantes |
| temperature_mean | Temperatura media |
| precipitation_total | Precipitación acumulada |
| humidity_mean | Humedad media |
| river_level_indicator | Indicador hidrológico agregado |
| enso_phase | Contexto climático |
| data_quality_status | Estado de calidad |

Antes de integrar los hechos:

- Homogeneizar granularidades.
- Resolver múltiples estaciones.
- Resolver múltiples puntos meteorológicos.
- Seleccionar clasificación epidemiológica.
- Evitar duplicación de conteos.
- Documentar método de agregación.

## 24. Indicadores analíticos

### Incidencia por 100.000 habitantes

Incidencia = (casos / poblacion) * 100000

Requiere población positiva y compatible
con el territorio y período.

### Precipitación semanal

Suma de precipitaciones diarias válidas
dentro de la semana epidemiológica.

### Temperatura media semanal

Promedio de temperaturas medias diarias
según la metodología definida.

### Variación de casos

Diferencia entre casos de la semana actual
y casos de la semana anterior.

### Variación porcentual

Variación = ((actual - anterior) / anterior) * 100

Si el valor anterior es cero,
el indicador deberá tratarse como indefinido.

### Correlación

Evaluar asociaciones mediante métodos
estadísticos apropiados, como Pearson
o Spearman.

Considerar estacionalidad, autocorrelación,
desfases y factores de confusión.

## 25. Metadatos de auditoría

Esquema objetivo: audit.

Modelo candidato: ingestion_runs.

Estado: propuesto.

| Campo | Tipo propuesto |
|---|---|
| run_id | UUID |
| source_id | VARCHAR(20) |
| pipeline_name | VARCHAR(150) |
| started_at | TIMESTAMPTZ |
| finished_at | TIMESTAMPTZ |
| status | VARCHAR(30) |
| rows_read | BIGINT |
| rows_valid | BIGINT |
| rows_rejected | BIGINT |
| rows_written | BIGINT |
| source_file | TEXT |
| sha256 | VARCHAR(64) |
| error_message | TEXT |

No registrar contraseñas ni tokens
en mensajes de error o metadatos.

## 26. Tratamiento de valores faltantes

Diferenciar:

- Cero observado.
- Valor desconocido.
- Valor no publicado.
- Valor no aplicable.
- Observación inválida.

Utilizar NULL cuando corresponda.

No reemplazar automáticamente
valores faltantes por cero.

Toda imputación deberá documentarse.

## 27. Integridad referencial

Los modelos finales deberán definir:

- Claves primarias.
- Claves foráneas.
- Restricciones UNIQUE.
- Restricciones NOT NULL.
- Restricciones CHECK.
- Reglas de eliminación y actualización.

Las relaciones propuestas deberán
verificarse con los datasets reales.

## 28. Sistemas de referencia espacial

Sistema base propuesto:

EPSG:4326.

Uso:

- Intercambio de coordenadas.
- Visualización.
- Integración geográfica.

Para distancias y superficies:

- Utilizar geography cuando corresponda.
- Utilizar proyecciones apropiadas.
- Documentar las unidades.
- Evitar calcular superficies directamente
  en grados cuadrados.

## 29. Reglas de calidad futuras

| ID | Regla |
|---|---|
| DQ-010 | Integridad referencial |
| DQ-011 | Conteos epidemiológicos válidos |
| DQ-012 | Semanas epidemiológicas válidas |
| DQ-013 | Unicidad según granularidad |
| DQ-014 | Unidades normalizadas |
| DQ-015 | Geometrías válidas |
| DQ-016 | Códigos geográficos válidos |
| DQ-017 | Completitud temporal |
| DQ-018 | Trazabilidad de origen |
| DQ-019 | Idempotencia de carga |
| DQ-020 | Ausencia de duplicación en joins |

Estado: pendiente de implementación.

## 30. Versionado del diccionario

Actualizar este documento cuando:

- Se incorpora una fuente.
- Se modifica una columna.
- Se cambia un tipo.
- Se agrega una tabla.
- Se modifica una restricción.
- Se redefine un indicador.
- Se modifica la granularidad.
- Se cambia una metodología.

Los cambios incompatibles deberán
comunicarse a los integrantes afectados.

## 31. Responsabilidades

Analytics Engineering mantiene el modelo
y diccionario de datos.

Data Engineering documenta los esquemas
de origen y las transformaciones.

Data Analysis valida el significado
de los indicadores.

BI/GIS verifica la interpretación
y representación de los datos.

Cloud & DataOps mantiene los mecanismos
de despliegue, migración y reproducibilidad.

## 32. Referencias internas

- [Catálogo de fuentes](data-sources.md)
- [Arquitectura](architecture.md)
- [Requerimientos](requirements.md)
- [Testing Plan](testing-plan.md)
- [Backup y recuperación](backup-recovery.md)

## 33. Control de versiones

| Versión | Fecha | Descripción |
|---|---|---|
| 1.0 | 04/12/2026 | Diccionario de laboratorio y modelo conceptual |

---

DengueWatch NEA

Bootcamp Data + Cloud — Devlights, 2026.
