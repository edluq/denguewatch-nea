
# Data Sources — DengueWatch NEA

## 1. Información general

| Campo | Valor |
|---|---|
| Proyecto | DengueWatch NEA |
| Versión | 1.0 |
| Fecha | 04/12/2026 |
| Responsable | Data Engineering |
| Colaboradores | Analytics Engineering / Cloud & DataOps |
| Estado | Catálogo inicial de fuentes |

## 2. Propósito

Identificar, clasificar y documentar las fuentes
de información utilizadas o propuestas para
DengueWatch NEA.

Garantizar la trazabilidad, reproducibilidad,
calidad y procedencia de los datos.

## 3. Alcance geográfico

- Provincia de Corrientes.
- Provincia del Chaco.
- República Argentina.
- Región Nordeste Argentino (NEA).

La granularidad geográfica dependerá de la
disponibilidad de cada fuente.

No se deberán generar estimaciones por localidad
a partir de datos provinciales sin una metodología
explícita y debidamente documentada.

## 4. Alcance temporal

Período objetivo: 2019-2026.

El período definitivo dependerá de:

- Disponibilidad histórica.
- Calidad de los registros.
- Compatibilidad entre fuentes.
- Cambios metodológicos.
- Granularidad temporal.
- Continuidad de las series.

No asumir que todas las fuentes cubren
la totalidad del período objetivo.

## 5. Clasificación de fuentes

| Categoría | Propósito |
|---|---|
| Epidemiológica | Casos y vigilancia de dengue |
| Meteorológica | Temperatura, humedad y precipitaciones |
| Hidrológica | Niveles y caudales de ríos |
| Climática | Indicadores ENSO |
| Geoespacial | Límites administrativos y localidades |
| Demográfica | Población e indicadores territoriales |
| Satelital | Superficies de agua e inundaciones |
| Laboratorio | Desarrollo y pruebas automatizadas |

## 6. Catálogo general

| ID | Fuente | Prioridad | Estado |
|---|---|---|---|
| SRC-001 | Ministerio de Salud | Alta | Pendiente de inspección |
| SRC-002 | Open-Meteo | Alta | Pendiente de extracción |
| SRC-003 | INA | Media | Pendiente de evaluación |
| SRC-004 | NOAA CPC | Media | Pendiente de evaluación |
| SRC-005 | IGN | Alta | Pendiente de evaluación |
| SRC-006 | INDEC | Media | Pendiente de evaluación |
| SRC-007 | Copernicus | Opcional | Pendiente |
| SRC-008 | NASA | Opcional | Pendiente |
| SRC-009 | Sandbox PostgreSQL | Alta | Implementada y validada |

## 7. SRC-001 — Ministerio de Salud

### Información general

Organismo: Ministerio de Salud de la Nación Argentina.

Categoría: epidemiológica.

Portal:

https://datos.salud.gob.ar/

Dataset candidato:

https://datos.salud.gob.ar/dataset/vigilancia-de-dengue-y-zika

### Variables de interés

- Año epidemiológico.
- Semana epidemiológica.
- Jurisdicción.
- Departamento o localidad, si está disponible.
- Cantidad de casos.
- Clasificación epidemiológica.
- Fecha de actualización.

Las variables enumeradas son requerimientos
analíticos y no representan necesariamente
los nombres reales de las columnas.

### Formato esperado

CSV u otro formato publicado por el organismo.

### Extracción propuesta

- Descarga mediante HTTPS.
- Automatización con Python y Requests.
- Conservación del archivo original.
- Registro de metadatos.
- Validación del esquema.
- Cálculo de SHA-256.

### Consideraciones

- Diferenciar casos sospechosos y confirmados.
- Identificar registros acumulados o semanales.
- Verificar cambios de clasificación.
- Considerar revisiones retrospectivas.
- Identificar semanas incompletas.
- No interpretar datos faltantes como cero casos.

### Estado

Pendiente de descarga, inspección y profiling.

## 8. SRC-002 — Open-Meteo

### Información general

Categoría: meteorológica.

Documentación:

https://open-meteo.com/en/docs/historical-weather-api

Endpoint candidato:

https://archive-api.open-meteo.com/v1/archive

### Variables de interés

- temperature_2m_mean
- temperature_2m_min
- temperature_2m_max
- precipitation_sum
- relative_humidity_2m_mean

Verificar disponibilidad de cada variable
en la API y el modelo seleccionado.

### Granularidad propuesta

- Diaria.
- Coordenadas geográficas.
- Agregación epidemiológica semanal.

### Formato

JSON mediante API HTTP.

### Extracción propuesta

- Python.
- Requests.
- Parámetros de coordenadas.
- Rango temporal.
- Timeouts.
- Reintentos controlados.
- Validación de respuesta.
- Conservación de JSON original.

### Consideraciones

Los datos meteorológicos históricos pueden
provenir de modelos de reanálisis.

No deben presentarse automáticamente como
mediciones directas de estaciones meteorológicas.

Registrar el modelo utilizado, resolución,
unidades y condiciones de uso.

### Estado

Pendiente de implementación.

## 9. SRC-003 — Instituto Nacional del Agua

Organismo: Instituto Nacional del Agua (INA).

Portal:

https://www.ina.gob.ar/

Categoría: hidrológica.

### Variables de interés

- Estación hidrométrica.
- Río.
- Fecha de observación.
- Nivel del agua.
- Caudal.
- Coordenadas.
- Unidad de medida.

### Objetivo

Evaluar la disponibilidad de información
hidrológica relevante para Corrientes y Chaco.

### Consideraciones

- Identificar estaciones representativas.
- Verificar unidades y referencias de altura.
- Evaluar discontinuidades.
- Diferenciar mediciones y pronósticos.
- Verificar disponibilidad histórica.

El endpoint y formato definitivo deberán
determinarse durante la evaluación técnica.

## 10. SRC-004 — NOAA Climate Prediction Center

Portal:

https://www.cpc.ncep.noaa.gov/

Categoría: climática.

### Variables de interés

- Indicadores ENSO.
- Anomalías de temperatura superficial del mar.
- Períodos de El Niño.
- Períodos de La Niña.
- Condiciones neutrales.

### Objetivo

Incorporar información climática de contexto
para el análisis exploratorio.

### Consideraciones

Los indicadores ENSO pueden tener granularidad
mensual o trimestral móvil.

No deberán interpretarse como observaciones
meteorológicas locales ni como evidencia
directa de causalidad epidemiológica.

Registrar el índice específico utilizado
y su metodología de cálculo.

## 11. SRC-005 — Instituto Geográfico Nacional

Organismo: Instituto Geográfico Nacional (IGN).

Portal:

https://www.ign.gob.ar/

Categoría: geoespacial.

### Datos de interés

- Límites provinciales.
- Límites departamentales.
- Localidades.
- Coordenadas.
- Identificadores geográficos.

### Formatos candidatos

- GeoJSON.
- Shapefile.
- GeoPackage.
- Servicios geográficos.

### Procesamiento propuesto

- GeoPandas.
- PostgreSQL.
- PostGIS.
- Normalización de códigos.
- Validación de geometrías.
- Transformación de sistemas de referencia.

Verificar la versión, licencia y sistema
de coordenadas de cada recurso.

## 12. SRC-006 — INDEC

Organismo: Instituto Nacional de Estadística
y Censos.

Portal:

https://www.indec.gob.ar/

Categoría: demográfica.

### Variables de interés

- Población.
- Provincia.
- Departamento.
- Año de referencia.
- Códigos geográficos.

### Objetivo

Permitir el cálculo de indicadores normalizados,
como incidencia por cada 100.000 habitantes.

### Consideraciones

La población utilizada debe corresponder
al territorio y período analizado.

Diferenciar resultados censales de
estimaciones o proyecciones poblacionales.

No utilizar denominadores incompatibles
con la granularidad de los casos.

## 13. SRC-007 — Copernicus

Portal:

https://dataspace.copernicus.eu/

Categoría: satelital.

### Objetivo potencial

Analizar superficies de agua y cambios
territoriales relacionados con inundaciones.

### Productos candidatos

- Sentinel-1.
- Sentinel-2.
- Productos derivados de cobertura de agua.

### Consideraciones

- Resolución espacial.
- Cobertura temporal.
- Nubosidad en imágenes ópticas.
- Procesamiento de imágenes.
- Costos computacionales.
- Validación de resultados.

Prioridad: opcional.

La incorporación dependerá del tiempo
disponible y la viabilidad técnica.

## 14. SRC-008 — NASA

Portal:

https://www.earthdata.nasa.gov/

Categoría: ambiental y satelital.

### Objetivo potencial

Complementar el análisis con productos
ambientales o de observación terrestre.

Los productos, variables y mecanismos
de extracción todavía no fueron seleccionados.

Prioridad: opcional.

## 15. SRC-009 — Sandbox PostgreSQL

### Información general

Fuente interna de desarrollo y testing.

Tabla:

sandbox.localidades

Base de datos:

denguewatch

### Características

- Diez localidades de demostración.
- Cinco localidades de Corrientes.
- Cinco localidades de Chaco.
- Geometrías Point.
- Sistema de referencia EPSG:4326.
- Identificadores internos.

### Archivos relacionados

- database/migrations/001_create_sandbox.sql
- database/seeds/01_seed_localidades.sql
- database/labs/01_postgis_lab.sql
- src/extract/extract_locations.py

### Pipeline implementado

```bash
python -m scripts.seed_database
python -m scripts.run_locations_pipeline
```

### Salidas

- data/sandbox/localidades_demo.csv
- data/sandbox/localidades_demo.parquet

### Estado

Implementado y validado.

Las localidades constituyen un dataset
de laboratorio, no un registro epidemiológico
ni un catálogo geográfico oficial.

## 16. Priorización de implementación

| Orden | Fuente | Objetivo |
|---|---|---|
| 1 | Ministerio de Salud | Dataset epidemiológico principal |
| 2 | Open-Meteo | Variables meteorológicas |
| 3 | IGN | Referencias geográficas |
| 4 | INDEC | Indicadores poblacionales |
| 5 | INA | Contexto hidrológico |
| 6 | NOAA | Contexto ENSO |
| 7 | Copernicus / NASA | Enriquecimiento opcional |

Las prioridades podrán modificarse según
la disponibilidad real de los datos.

## 17. Contrato de extracción

Cada extractor deberá definir:

- Identificador de fuente.
- URL o endpoint.
- Parámetros.
- Formato.
- Timeout.
- Política de reintentos.
- Validación de respuesta.
- Directorio de salida.
- Metadatos.
- Tratamiento de errores.
- Restricciones de acceso.

No incorporar credenciales directamente
en el código fuente.

## 18. Metadatos de procedencia

Campos propuestos:

| Campo | Descripción |
|---|---|
| source_id | Identificador de fuente |
| source_url | URL de origen |
| extracted_at_utc | Fecha de extracción UTC |
| source_updated_at | Actualización informada por origen |
| file_name | Nombre del archivo |
| file_format | Formato |
| size_bytes | Tamaño |
| sha256 | Hash de integridad |
| record_count | Cantidad de registros, si corresponde |
| schema_version | Versión del esquema |
| pipeline_version | Versión del pipeline |
| status | Resultado de extracción |

No almacenar tokens ni credenciales
dentro de URLs registradas.

## 19. Almacenamiento Bronze

La capa Bronze conservará los datos originales.

Estructura propuesta:

```text
data/bronze/
├── epidemiology/
├── weather/
├── hydrology/
├── climate/
├── geography/
└── demographics/
```

En AWS se propone utilizar prefijos equivalentes
dentro de un bucket S3 privado.

Los archivos originales deberán preservarse
sin modificaciones destructivas.

## 20. Calidad de datos

Cada fuente deberá evaluarse mediante:

- Disponibilidad.
- Completitud.
- Unicidad.
- Validez.
- Consistencia.
- Actualidad.
- Granularidad.
- Trazabilidad.
- Cobertura territorial.
- Cobertura temporal.

Registrar los resultados del profiling
antes de definir el modelo definitivo.

## 21. Cambios de esquema

Detectar:

- Columnas nuevas.
- Columnas eliminadas.
- Cambios de tipos.
- Cambios de nombres.
- Cambios de unidades.
- Cambios metodológicos.

Un cambio incompatible deberá generar
una alerta o detener el procesamiento
hasta su evaluación.

## 22. Integración entre fuentes

Claves de integración propuestas:

- Código provincial.
- Código departamental, cuando corresponda.
- Identificador geográfico oficial.
- Fecha.
- Año epidemiológico.
- Semana epidemiológica.

No realizar uniones únicamente por nombres
sin verificar homónimos y normalización.

Las semanas epidemiológicas deberán seguir
la convención de la fuente sanitaria.

## 23. Frecuencia de actualización

| Fuente | Frecuencia propuesta de consulta |
|---|---|
| Epidemiología | Semanal |
| Meteorología | Diaria |
| Hidrología | Diaria, según disponibilidad |
| ENSO | Mensual |
| Geografía | Ante nuevas versiones |
| Demografía | Ante nuevas publicaciones |
| Sandbox | Según necesidades de testing |

Estas frecuencias representan objetivos
de extracción, no compromisos de publicación
de los organismos.

## 24. Licencias y privacidad

Antes de utilizar cada fuente:

- Verificar licencia.
- Verificar condiciones de reutilización.
- Registrar atribución requerida.
- Evaluar restricciones de redistribución.
- Revisar límites de uso de APIs.
- Evitar incorporar datos personales sensibles.

El dashboard público deberá utilizar
información agregada y apropiada
para su publicación.

## 25. Limitaciones científicas

El proyecto realiza análisis exploratorio.

Una asociación estadística entre temperatura,
precipitaciones, inundaciones y dengue
no demuestra causalidad.

Considerar factores como:

- Estacionalidad.
- Movilidad poblacional.
- Vigilancia epidemiológica.
- Cambios en notificación.
- Intervenciones sanitarias.
- Condiciones socioambientales.
- Desfases temporales.

La presencia de grandes superficies de agua
no equivale directamente a la existencia
de criaderos de Aedes aegypti.

## 26. Responsabilidades

Data Engineering:

- Identificar fuentes.
- Implementar extractores.
- Conservar datos originales.
- Registrar metadatos.
- Realizar profiling.

Analytics Engineering:

- Definir modelos.
- Validar integridad.
- Normalizar claves.
- Mantener el diccionario.

Cloud & DataOps:

- Gestionar almacenamiento.
- Automatizar pipelines.
- Mantener seguridad.
- Garantizar reproducibilidad.

Data Analysis y BI/GIS:

- Validar interpretación.
- Definir indicadores.
- Documentar limitaciones.

## 27. Criterios de aceptación

Para considerar una fuente integrada:

- [ ] Origen identificado.
- [ ] Licencia evaluada.
- [ ] Extracción reproducible.
- [ ] Archivo original conservado.
- [ ] Metadatos registrados.
- [ ] Esquema inspeccionado.
- [ ] Calidad evaluada.
- [ ] Diccionario actualizado.
- [ ] Pruebas implementadas.
- [ ] Limitaciones documentadas.

## 28. Referencias internas

- [Arquitectura](architecture.md)
- [Requerimientos](requirements.md)
- [Diccionario de datos](data-dictionary.md)
- [Testing Plan](testing-plan.md)
- [Deployment Guide](deployment-guide.md)

## 29. Control de versiones

| Versión | Fecha | Descripción |
|---|---|---|
| 1.0 | 04/12/2026 | Catálogo inicial de fuentes |

---

DengueWatch NEA

Bootcamp Data + Cloud — Devlights, 2026.
