
# Project Charter — DengueWatch NEA

## 1. Información general

| Campo | Descripción |
|---|---|
| Proyecto | DengueWatch NEA |
| Programa | Bootcamp Data + Cloud |
| Institución | Devlights |
| Equipo | Equipo 8 |
| Versión del documento | 1.0 |
| Fecha de inicio | 25/11/2026 |
| Fecha de actualización | 04/12/2026 |
| Fecha de entrega | 18/12/2026 |
| Estado | En desarrollo |

## 2. Resumen ejecutivo

DengueWatch NEA es un proyecto de ingeniería de datos,
Cloud Computing y análisis geoespacial orientado al estudio
del dengue en las provincias de Corrientes y Chaco.

La plataforma busca integrar información epidemiológica,
meteorológica, hidrológica y geográfica para identificar
patrones temporales, tendencias y posibles asociaciones
entre las condiciones ambientales y los casos de dengue.

El proyecto propone una arquitectura Medallion, procesos
automatizados de ingesta y transformación, almacenamiento
relacional y geoespacial, modelos analíticos y un dashboard
interactivo desplegado en infraestructura Cloud.

## 3. Justificación

La información epidemiológica y ambiental suele encontrarse
distribuida entre diferentes organismos, formatos, plataformas
y niveles de granularidad.

Esta fragmentación dificulta la integración y el análisis
conjunto de las variables.

DengueWatch NEA busca abordar esta problemática mediante
una plataforma centralizada, reproducible y extensible,
aplicando prácticas de Data Engineering, DataOps y Cloud.

## 4. Objetivo general

Diseñar, implementar y desplegar una plataforma de datos
que permita integrar, procesar, analizar y visualizar
información epidemiológica y ambiental de Corrientes y Chaco.

## 5. Objetivos específicos

- Identificar fuentes públicas de información.
- Automatizar la extracción de datos.
- Preservar los datos originales y su procedencia.
- Implementar procesos ETL y ELT.
- Aplicar controles de calidad de datos.
- Normalizar información temporal y geográfica.
- Implementar almacenamiento mediante PostgreSQL y PostGIS.
- Construir modelos analíticos mediante dbt Core.
- Orquestar procesos mediante Apache Airflow.
- Analizar tendencias y asociaciones estadísticas.
- Desarrollar visualizaciones geoespaciales.
- Publicar un dashboard interactivo.
- Desplegar componentes utilizando AWS EC2 y S3.
- Implementar mecanismos de testing, backup y recuperación.
- Documentar los procedimientos técnicos y operativos.

## 6. Preguntas de investigación

1. ¿Cómo evolucionaron los casos de dengue en Corrientes
   y Chaco durante el período analizado?

2. ¿Existen patrones estacionales en los casos registrados?

3. ¿Qué asociaciones se observan entre temperatura,
   precipitaciones, humedad y casos de dengue?

4. ¿Existen asociaciones temporales con indicadores
   hidrológicos y eventos de inundación?

5. ¿Qué diferencias geográficas pueden identificarse
   entre ambas provincias?

6. ¿Existen asociaciones entre las variables ambientales
   y los casos registrados en semanas posteriores?

7. ¿Qué relación exploratoria puede observarse entre
   indicadores ENSO y las condiciones ambientales regionales?

Las preguntas deberán ajustarse a la disponibilidad,
granularidad y calidad de los datos obtenidos.

## 7. Alcance del proyecto

### 7.1. Alcance geográfico

- Provincia de Corrientes.
- Provincia del Chaco.

El nivel de análisis provincial, departamental o municipal
dependerá de la resolución de las fuentes disponibles.

### 7.2. Alcance temporal

Período objetivo: 2019-2026.

El período definitivo estará condicionado por la
disponibilidad y comparabilidad de las fuentes.

Los períodos epidemiológicos incompletos deberán
identificarse explícitamente.

### 7.3. Alcance funcional

- Ingesta de información pública.
- Almacenamiento de datos originales.
- Validación y transformación.
- Modelado relacional y geoespacial.
- Construcción de indicadores.
- Análisis exploratorio.
- Visualización mediante mapas y gráficos.
- Automatización de procesos.
- Despliegue Cloud.
- Documentación técnica.

### 7.4. Fuera del alcance

- Diagnóstico médico individual.
- Recomendaciones clínicas.
- Identificación de pacientes.
- Sustitución de sistemas oficiales de vigilancia.
- Demostración de causalidad epidemiológica.
- Predicciones clínicas o epidemiológicas validadas.
- Procesamiento de datos personales sensibles.
- Monitoreo epidemiológico garantizado en tiempo real.

Los modelos predictivos experimentales podrán evaluarse
como una ampliación, siempre que los datos y el tiempo
disponible permitan una validación adecuada.

## 8. Arquitectura tecnológica

La solución propone una arquitectura Medallion:

- Bronze: datos originales y metadatos de ingesta.
- Silver: datos validados y normalizados.
- Gold: modelos analíticos e indicadores.
- Audit: trazabilidad y controles operativos.

```mermaid
flowchart TD
    A[Fuentes públicas] --> B[Ingesta Python]
    B --> C[Bronze]
    C --> D[Validación y transformación]
    D --> E[Silver PostgreSQL y PostGIS]
    E --> F[Gold dbt]
    F --> G[Análisis estadístico]
    F --> H[Dashboard geoespacial]
    I[Airflow] -. Orquestación .-> B
    I -. Orquestación .-> D
    J[AWS S3] -. Almacenamiento .-> C
    K[AWS EC2] -. Despliegue .-> H
```

El diagrama representa la arquitectura objetivo.
Su implementación se realizará de manera incremental.

## 9. Equipo y responsabilidades

| Integrante | Rol |
|---|---|
| Luque Acosta, Edgar Yamil | Technical Lead / Cloud & DataOps |
| Alegre, Gonzalo | Data Engineer |
| Maidana, Adrian Ezequiel | Analytics Engineer |
| Collar, Tomas | Data Analyst |
| Bengochea, Marcelo | BI / GIS Developer |

### Technical Lead / Cloud & DataOps

- Arquitectura tecnológica.
- Infraestructura Docker.
- Automatización y orquestación.
- Integración continua.
- Despliegue AWS.
- Seguridad y recuperación.
- Integración técnica del equipo.

### Data Engineer

- Identificación de fuentes.
- Extracción de datos.
- Pipelines ETL.
- Validación y normalización.
- Trazabilidad de ingesta.

### Analytics Engineer

- Modelado de datos.
- PostgreSQL y PostGIS.
- Diagramas entidad-relación.
- Diccionario de datos.
- Modelos dbt.
- Indicadores y data marts.

### Data Analyst

- Análisis exploratorio.
- Estadística descriptiva.
- Formulación de hipótesis.
- Evaluación de asociaciones.
- Interpretación de resultados.

### BI / GIS Developer

- Dashboard interactivo.
- Mapas geoespaciales.
- Visualizaciones estadísticas.
- Filtros y navegación.
- Experiencia de usuario.

Cada área tendrá un responsable principal.
La colaboración entre integrantes será transversal.

## 10. Entregables

| ID | Entregable | Responsable principal |
|---|---|---|
| E01 | Repositorio y estrategia Git | Technical Lead |
| E02 | Infraestructura reproducible | Technical Lead |
| E03 | Catálogo de fuentes | Data Engineer |
| E04 | Pipelines de ingesta y ETL | Data Engineer |
| E05 | Modelo de datos y DER | Analytics Engineer |
| E06 | Modelos analíticos dbt | Analytics Engineer |
| E07 | Análisis estadístico | Data Analyst |
| E08 | Dashboard geoespacial | BI / GIS Developer |
| E09 | Orquestación de procesos | Technical Lead |
| E10 | Despliegue AWS EC2 y S3 | Technical Lead |
| E11 | Dashboard publicado mediante dominio | Technical Lead |
| E12 | Pruebas y documentación técnica | Todo el equipo |
| E13 | Presentación final | Todo el equipo |

## 11. Cronograma

| Período | Actividad |
|---|---|
| 25/11 - 04/12 | Planificación e infraestructura base |
| 04/12 - 05/12 | Documentación, CI e integración |
| 05/12 - 08/12 | Ingesta y procesamiento inicial |
| 05/12 - 10/12 | Modelado PostgreSQL, PostGIS y dbt |
| 06/12 - 09/12 | Infraestructura AWS |
| 07/12 - 10/12 | Orquestación Airflow |
| 07/12 - 12/12 | Análisis y dashboard |
| 11/12 - 14/12 | Integración y publicación |
| 15/12 | Code Freeze |
| 16/12 - 17/12 | Validación y ensayo |
| 18/12 | Presentación final |

Fecha objetivo para una primera versión estable:
12/12/2026.

El cronograma es una planificación de referencia y deberá
ajustarse según el progreso real y las dependencias.

## 12. Criterios de éxito

El proyecto se considerará satisfactorio cuando:

- La infraestructura pueda instalarse desde un clon limpio.
- Los pipelines procesen datos públicos reales.
- Los datos originales tengan trazabilidad.
- Existan controles de calidad documentados.
- Los datos procesados estén disponibles en PostgreSQL.
- Los modelos analíticos produzcan indicadores verificables.
- El dashboard permita explorar información relevante.
- Los procesos principales puedan ejecutarse de forma
  reproducible.
- Las pruebas automatizadas superen los controles definidos.
- La infraestructura se encuentre desplegada en AWS.
- Se utilicen EC2 y S3.
- El dashboard sea accesible mediante un dominio.
- Los procedimientos técnicos estén documentados.
- Las limitaciones metodológicas sean comunicadas.

## 13. Indicadores técnicos

| Indicador | Objetivo |
|---|---|
| Cobertura del código src | Mayor o igual al 80% |
| Pruebas obligatorias exitosas | 100% |
| Instalación reproducible | Exitosa |
| Health Check | HEALTHY |
| Credenciales publicadas | 0 |
| Duplicados según claves definidas | 0 |
| Trazabilidad de archivos originales | 100% |
| Dashboard desplegado | Disponible |
| Backup y restauración | Verificados |

Estos indicadores constituyen objetivos de aceptación.
No representan garantías de disponibilidad en producción.

## 14. Riesgos del proyecto

| Riesgo | Impacto | Mitigación |
|---|---|---|
| Datos epidemiológicos incompletos | Alto | Ajustar el período de análisis |
| Diferencias de granularidad | Alto | Normalizar dimensiones compatibles |
| Cambios en APIs o formatos | Medio | Validación de esquemas y manejo de errores |
| Retrasos de integración | Alto | Pull Requests pequeños e integración frecuente |
| Recursos computacionales limitados | Medio | Optimizar servicios y procesamiento |
| Costos inesperados de AWS | Alto | Presupuesto, alertas y control de recursos |
| Exposición de credenciales | Alto | Variables de entorno y auditorías |
| Pérdida de información | Alto | Backups y pruebas de restauración |
| Interpretaciones causales incorrectas | Alto | Documentar limitaciones estadísticas |
| Exceso de alcance | Alto | Priorizar el MVP y entregables obligatorios |

## 15. Restricciones

- Fecha de entrega establecida.
- Equipo de cinco integrantes.
- Disponibilidad limitada de recursos computacionales.
- Presupuesto Cloud sujeto a aprobación.
- Dependencia de fuentes públicas.
- Uso prioritario de tecnologías Open Source.
- Requerimiento de despliegue mediante AWS EC2 y S3.
- Publicación del dashboard mediante un dominio.

## 16. Supuestos

- Los integrantes tendrán acceso al repositorio.
- Las fuentes seleccionadas permitirán su utilización
  conforme a sus condiciones de uso.
- Existirá información epidemiológica y ambiental
  suficientemente compatible para el análisis.
- El equipo contará con acceso autorizado a AWS.
- Las responsabilidades podrán ajustarse según el avance.

## 17. Estrategia de gestión

El equipo utilizará una metodología iterativa e incremental.

- Organización mediante GitHub Issues.
- Ramas independientes por área.
- Pull Requests hacia develop.
- Revisión de cambios.
- Integración frecuente.
- Seguimiento de bloqueos.
- Priorización de entregables obligatorios.
- Validación previa a la publicación en main.

## 18. Producto mínimo viable

El MVP deberá incluir:

- Ingesta de datos epidemiológicos reales.
- Integración de al menos una fuente ambiental.
- Almacenamiento de datos originales.
- Datos normalizados en PostgreSQL.
- Modelos analíticos básicos.
- Análisis temporal y geográfico.
- Dashboard interactivo.
- Automatización de procesos principales.
- Despliegue mediante AWS EC2 y S3.
- Publicación mediante dominio.
- Documentación de instalación y operación.

Las funcionalidades adicionales deberán implementarse
sin comprometer la entrega del MVP.

## 19. Consideraciones éticas y metodológicas

DengueWatch NEA tiene fines educativos y de investigación.

Las asociaciones estadísticas no constituyen evidencia
suficiente de causalidad.

Los resultados deberán interpretarse considerando:

- Calidad y actualización de las fuentes.
- Subregistro epidemiológico.
- Diferencias territoriales.
- Granularidad temporal y espacial.
- Variables de confusión.
- Estacionalidad.
- Limitaciones de los métodos utilizados.

El proyecto no reemplaza los sistemas oficiales de
vigilancia epidemiológica ni el asesoramiento médico.

## 20. Control de versiones del documento

| Versión | Fecha | Descripción |
|---|---|---|
| 1.0 | 04/12/2026 | Elaboración inicial del Project Charter |

---

DengueWatch NEA — Equipo 8

Bootcamp Data + Cloud — Devlights, 2026.
