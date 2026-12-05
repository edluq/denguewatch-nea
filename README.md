
# DengueWatch NEA

### Epidemiological, Climate & Geospatial Data Platform

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)
![PostGIS](https://img.shields.io/badge/PostGIS-3.5-336791)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![Pytest](https://img.shields.io/badge/Tests-51_passed-success)
![Coverage](https://img.shields.io/badge/Coverage-100%25-success)
![Status](https://img.shields.io/badge/Status-In_Development-orange)

## 1. Descripción del proyecto

DengueWatch NEA es una plataforma end-to-end de ingeniería,
procesamiento y análisis de datos orientada al estudio del
dengue y su relación con las condiciones ambientales en las
provincias de Corrientes y Chaco, Argentina.

El proyecto propone integrar información epidemiológica,
meteorológica, hidrológica y geoespacial mediante una
arquitectura de datos escalable, reproducible y automatizada.

Desarrollado en el marco del Bootcamp Data + Cloud de Devlights.

## 2. Problemática

El dengue constituye un desafío para la salud pública en el
nordeste argentino.

Las condiciones ambientales, incluyendo temperatura,
precipitaciones, humedad y acumulación de agua, pueden
influir en la dinámica de los mosquitos vectores.

DengueWatch NEA busca integrar distintas fuentes de información
para facilitar el análisis exploratorio de estas variables
y su posible asociación con la evolución de los casos de dengue.

## 3. Objetivos

### Objetivo general

Desarrollar una plataforma de datos que permita integrar,
procesar, analizar y visualizar información epidemiológica
y ambiental de Corrientes y Chaco.

### Objetivos específicos

- Automatizar la ingesta de datos desde fuentes públicas.
- Implementar procesos ETL y ELT reproducibles.
- Aplicar controles de calidad de datos.
- Implementar una arquitectura Medallion.
- Almacenar información geoespacial mediante PostGIS.
- Analizar patrones temporales y geográficos.
- Estudiar asociaciones entre variables ambientales y dengue.
- Construir indicadores epidemiológicos y ambientales.
- Desarrollar un dashboard interactivo.
- Desplegar la solución utilizando servicios Cloud.
- Garantizar la portabilidad del entorno de desarrollo.
- Implementar pruebas automatizadas y mecanismos de recuperación.

## 4. Alcance

### Alcance geográfico

- Provincia de Corrientes.
- Provincia del Chaco.
- Nordeste Argentino (NEA).

### Alcance temporal

Se propone analizar información histórica del período
2019-2026, sujeto a la disponibilidad, calidad y
compatibilidad de las fuentes de datos.

### Variables de interés

- Casos de dengue.
- Semanas epidemiológicas.
- Temperatura.
- Precipitaciones.
- Humedad relativa.
- Niveles hidrológicos.
- Superficies con presencia de agua.
- Información geográfica.
- Indicadores climáticos asociados al fenómeno ENSO.

La incorporación definitiva de cada variable dependerá
de la disponibilidad y calidad de los datos.

## 5. Arquitectura objetivo

El proyecto propone una arquitectura Medallion,
organizada en tres capas principales.

```mermaid
flowchart TD
    A[Datos epidemiológicos] --> E[Ingesta Python]
    B[Datos meteorológicos] --> E
    C[Datos hidrológicos] --> E
    D[Datos geográficos] --> E

    E --> F[Bronze - Raw Data]
    F --> G[Validación y transformación]
    G --> H[Silver - PostgreSQL y PostGIS]
    H --> I[Gold - dbt Data Marts]

    I --> J[Análisis estadístico]
    I --> K[Dashboard geoespacial]

    L[Apache Airflow] -. Orquestación .-> E
    L -. Orquestación .-> G

    M[AWS S3] -. Almacenamiento .-> F
    N[AWS EC2] -. Despliegue .-> K
```

### Bronze

Almacenamiento de datos originales, preservando su
estructura, procedencia y trazabilidad.

### Silver

Datos validados, normalizados, enriquecidos y preparados
para su almacenamiento y procesamiento.

### Gold

Modelos analíticos, indicadores, agregaciones y conjuntos
de datos preparados para visualización.

### Audit

Esquema destinado al registro de auditorías, controles
de calidad y trazabilidad de procesos.

## 6. Arquitectura actualmente implementada

```mermaid
flowchart LR
    A[Python ETL] --> B[SQLAlchemy y Psycopg]
    B --> C[PostgreSQL 16]
    C --- D[PostGIS 3.5]
    C --> E[Sandbox Localidades]
    E --> F[Validación]
    F --> G[Transformación]
    G --> H[CSV]
    G --> I[Parquet]

    J[pgAdmin] --> C
    K[Pytest] -. Validación .-> A
    L[Health Check] -. Monitoreo .-> C
    M[Backup y Restore] -. Protección .-> C
```

La infraestructura base funciona mediante Docker Compose.

El pipeline actual utiliza un conjunto de diez localidades
de demostración para validar la conectividad, las operaciones
geoespaciales y el procesamiento de datos.

Los datos de demostración no representan casos reales de dengue.

## 7. Stack tecnológico

| Tecnología | Propósito | Estado |
|---|---|---|
| Python 3.13 | Procesamiento y automatización | Implementado |
| Pandas | Manipulación de datos | Implementado |
| NumPy | Procesamiento numérico | Disponible |
| PostgreSQL 16 | Base de datos relacional | Implementado |
| PostGIS 3.5 | Procesamiento geoespacial | Implementado |
| SQLAlchemy | Gestión de conexiones | Implementado |
| Psycopg | Driver PostgreSQL | Implementado |
| PyArrow | Procesamiento Parquet | Implementado |
| Requests | Consumo de APIs | Disponible |
| Docker | Contenedores | Implementado |
| Docker Compose | Gestión de servicios | Implementado |
| pgAdmin | Administración PostgreSQL | Implementado |
| Pytest | Pruebas automatizadas | Implementado |
| Pytest-cov | Cobertura de código | Implementado |
| PowerShell | Automatización Windows | Implementado |
| Bash | Automatización Linux | Implementado |
| JupyterLab | Análisis exploratorio | Disponible |
| Apache Airflow | Orquestación de pipelines | Planificado |
| dbt Core | Transformaciones analíticas | Planificado |
| GeoPandas | Análisis geoespacial | Planificado |
| Streamlit | Dashboard interactivo | Planificado |
| Plotly | Visualización de datos | Planificado |
| Folium | Mapas interactivos | Planificado |
| GitHub Actions | Integración continua | Planificado |
| AWS S3 | Almacenamiento Cloud | Planificado |
| AWS EC2 | Despliegue Cloud | Planificado |

## 8. Estructura del repositorio

```text
denguewatch-nea/
├── .github/
│   └── workflows/
├── airflow/
│   ├── dags/
│   └── logs/
├── backups/
│   ├── metadata/
│   └── postgres/
├── config/
├── dashboard/
├── data/
│   ├── bronze/
│   ├── silver/
│   ├── gold/
│   └── sandbox/
├── database/
│   ├── init/
│   ├── labs/
│   ├── migrations/
│   └── seeds/
├── dbt/
├── docs/
├── infra/
├── notebooks/
├── reports/
│   ├── recovery/
│   └── testing/
├── requirements/
│   ├── base.txt
│   ├── dev.txt
│   ├── analytics.txt
│   └── cloud.txt
├── scripts/
│   ├── backup_database.py
│   ├── run_locations_pipeline.py
│   ├── seed_database.py
│   ├── setup_dev.ps1
│   ├── setup_dev.sh
│   ├── test_db_connection.py
│   └── verify_environment.py
├── src/
│   ├── extract/
│   ├── load/
│   ├── transform/
│   ├── utils/
│   └── validation/
├── tests/
│   ├── unit/
│   ├── integration/
│   └── e2e/
├── .env.example
├── .gitattributes
├── .gitignore
├── .python-version
├── docker-compose.yml
├── pytest.ini
├── requirements.txt
└── README.md
```

Algunos directorios están reservados para etapas futuras.

## 9. Requisitos de instalación

- Git.
- Python 3.13.
- Docker Engine o Docker Desktop.
- Docker Compose con soporte para `up --wait`.
- PowerShell para Windows.
- Bash para Linux.

### Recursos recomendados para el entorno base

- 4 CPU lógicas.
- 4 GB de memoria disponibles para el entorno.
- 10 GB de almacenamiento libre.
- Conexión a Internet para descargar dependencias e imágenes.

Estos recursos son orientativos para la infraestructura base.
La incorporación de Airflow y otros servicios puede requerir
una ampliación de recursos.

### Sistemas operativos

| Sistema | Estado |
|---|---|
| Windows + Docker Desktop | Validado |
| Ubuntu 24.04 mediante WSL2 | Validado |
| Linux nativo | Pendiente de validación |
| macOS | Pendiente de validación |

## 10. Quick Start

### Obtener el proyecto

El repositorio es privado. Los integrantes deberán contar
con los permisos correspondientes en GitHub.

```bash
git clone https://github.com/edluq/denguewatch-nea.git
cd denguewatch-nea
```

Para trabajar sobre la rama de integración:

```bash
git switch develop
git pull origin develop
```

La infraestructura estará disponible en develop una vez
aprobado e integrado el Pull Request correspondiente.

Cada integrante deberá trabajar sobre la rama asignada
a su área de responsabilidad.


### Configuración inicial en Windows

```powershell
if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
}
```

Editar el archivo `.env` y reemplazar las contraseñas
de ejemplo por credenciales propias.

Ejecutar el instalador:

```powershell
.\scripts\setup_dev.ps1
```

Activar el entorno virtual:

```powershell
.\.venv\Scripts\Activate.ps1
```

Para omitir temporalmente las pruebas:

```powershell
.\scripts\setup_dev.ps1 -SkipTests
```

### Configuración inicial en Linux

```bash
if [ ! -f .env ]; then
    cp .env.example .env
    chmod 600 .env
fi
```

Editar el archivo `.env` y configurar las credenciales.

```bash
chmod +x scripts/setup_dev.sh
bash scripts/setup_dev.sh
```

Activar el entorno virtual:

```bash
source .venv/bin/activate
```

Para omitir temporalmente las pruebas:

```bash
bash scripts/setup_dev.sh --skip-tests
```

El instalador Bash también está diseñado para macOS,
aunque su funcionamiento todavía no ha sido validado
en dicho sistema.

### Instalación automatizada

Los instaladores realizan las siguientes operaciones:

1. Validación de prerrequisitos.
2. Verificación de variables de entorno.
3. Creación del entorno virtual.
4. Instalación de dependencias.
5. Validación de la configuración.
6. Inicialización de servicios Docker.
7. Aplicación de migraciones y seed.
8. Ejecución del Health Check.
9. Ejecución de pruebas automatizadas.

## 11. Servicios locales

| Servicio | Host | Puerto |
|---|---|---:|
| PostgreSQL | localhost | 5433 |
| pgAdmin | localhost | 5050 |

Acceso a pgAdmin:

http://localhost:5050

Para registrar PostgreSQL desde pgAdmin:

| Parámetro | Valor |
|---|---|
| Host | postgres |
| Puerto | 5432 |
| Base de datos | Valor de POSTGRES_DB |
| Usuario | Valor de POSTGRES_USER |
| Contraseña | Valor de POSTGRES_PASSWORD |

Los valores pueden modificarse mediante el archivo `.env`.

Los servicios están destinados al desarrollo local.

## 12. Comandos operativos

### Verificar el entorno

```bash
python -m scripts.verify_environment
```

### Levantar la infraestructura

```bash
docker compose up -d --wait --wait-timeout 180
```

### Consultar los servicios

```bash
docker compose ps
```

### Consultar logs

```bash
docker compose logs --tail=100 postgres
```

### Detener los servicios

```bash
docker compose stop
```

### Ejecutar migraciones y datos de demostración

```bash
python -m scripts.seed_database
```

El seed está restringido a entornos de desarrollo y pruebas.

### Ejecutar Health Check

```bash
python -m scripts.test_db_connection
```

Resultado esperado:

```text
STATUS: HEALTHY
```

## 13. Pipeline ETL de demostración

El pipeline de localidades permite validar el flujo completo
de extracción, validación, transformación y exportación.

```mermaid
flowchart LR
    A[PostgreSQL] --> B[Extract]
    B --> C[Validate]
    C --> D[Transform]
    D --> E[Validate]
    E --> F[Export CSV]
    E --> G[Export Parquet]
```

Ejecutar:

```bash
python -m scripts.run_locations_pipeline
```

Archivos generados:

```text
data/sandbox/localidades_demo.csv
data/sandbox/localidades_demo.parquet
```

Características:

- Diez localidades de demostración.
- Cinco localidades de Corrientes.
- Cinco localidades del Chaco.
- Validación de campos obligatorios.
- Control de valores nulos.
- Detección de duplicados.
- Validación de coordenadas.
- Enriquecimiento de metadatos.
- Exportación CSV y Parquet.

## 14. Base de datos

La infraestructura utiliza PostgreSQL 16 con PostGIS 3.5.

### Esquemas

| Esquema | Propósito |
|---|---|
| bronze | Datos originales |
| silver | Datos procesados |
| gold | Modelos analíticos |
| audit | Auditoría y trazabilidad |
| sandbox | Desarrollo y pruebas |

### Capacidades geoespaciales validadas

- Geometrías Point.
- Sistema de referencia EPSG:4326.
- Consultas de distancia.
- Búsquedas por radio.
- Índices espaciales GiST.
- Conversión entre geometry y geography.
- Análisis de planes de ejecución.

## 15. Testing y calidad de código

El proyecto implementa pruebas unitarias, de integración
y End-to-End.

### Últimos resultados de referencia

| Tipo de prueba | Cantidad |
|---|---:|
| Unitarias | 39 |
| Integración | 11 |
| End-to-End | 1 |
| Total | 51 |

Cobertura observada del código fuente `src`: 100%.

Resultados obtenidos durante las validaciones locales
en Windows y Ubuntu mediante WSL2.

### Ejecutar todas las pruebas

```bash
python -m pytest
```

### Pruebas unitarias

```bash
python -m pytest -m unit
```

### Pruebas de integración

```bash
python -m pytest -m integration
```

### Pruebas End-to-End

```bash
python -m pytest -m e2e
```

### Cobertura de código

```bash
python -m pytest --cov=src --cov-report=term-missing
```

### Quality Gate

```bash
python -m pytest --cov=src --cov-report=term-missing --cov-fail-under=80
```

Las pruebas de integración y End-to-End requieren
PostgreSQL operativo y los datos de demostración cargados.

El umbral mínimo de cobertura establecido es del 80%.

La cobertura no implica ausencia de errores ni garantiza
que todos los escenarios posibles estén contemplados.

## 16. Backup y Disaster Recovery

El proyecto incorpora un mecanismo de respaldo lógico
de PostgreSQL mediante `pg_dump`.

### Ejecutar backup

```bash
python -m scripts.backup_database
```

Los archivos se almacenan en:

```text
backups/postgres/
backups/metadata/
```

Características implementadas:

- Backups en formato PostgreSQL Custom.
- Verificación del catálogo mediante pg_restore.
- Generación de checksum SHA-256.
- Registro de metadatos.
- Control de errores.
- Validación de restauración en una base independiente.

Se realizaron pruebas de restauración, integridad de
registros, conectividad y consultas geoespaciales.

La automatización periódica, las políticas de retención
y el almacenamiento remoto se encuentran planificados.

## 17. Seguridad

Principios aplicados:

- Separación de código y credenciales.
- Uso de variables de entorno.
- Exclusión de archivos privados mediante `.gitignore`.
- Contraseñas configurables.
- Ocultamiento de contraseñas en logs de conexión.
- Separación de entornos de desarrollo y pruebas.
- Verificación de integridad de backups.
- Restricción de servicios al entorno local.

Nunca publicar:

- Archivos `.env` reales.
- Contraseñas.
- Tokens de acceso.
- Claves privadas.
- Backups de bases de datos.
- Datos sensibles.

## 18. Estrategia Git

El proyecto utiliza una estrategia GitFlow simplificada.

```mermaid
flowchart LR
    A[feature/infra-dataops] --> D[develop]
    B[feature/etl-pipelines] --> D
    C[feature/database-dbt] --> D
    E[feature/data-analysis] --> D
    F[feature/dashboard-gis] --> D
    D --> G[main]
```

| Rama | Responsabilidad |
|---|---|
| main | Versiones estables |
| develop | Integración del equipo |
| feature/infra-dataops | Infraestructura y automatización |
| feature/etl-pipelines | Ingesta y procesamiento |
| feature/database-dbt | Modelado y transformación analítica |
| feature/data-analysis | Análisis estadístico |
| feature/dashboard-gis | Visualización y mapas |

Las modificaciones deben integrarse mediante Pull Requests.

No realizar modificaciones directas sobre `main`.


## 19. Equipo de desarrollo

Proyecto colaborativo desarrollado por el Equipo 8
en el marco del Bootcamp Data + Cloud de Devlights.

### Integrantes y responsabilidades

| Integrante | Rol | Responsabilidades |
|---|---|---|
| Luque Acosta, Edgar Yamil | Technical Lead / Cloud & DataOps | Infraestructura, automatización, integración y despliegue |
| Alegre, Gonzalo | Data Engineer | Fuentes de datos, ingesta y ETL |
| Maidana, Adrian Ezequiel | Analytics Engineer | PostgreSQL, PostGIS, dbt y modelado analítico |
| Collar, Tomas | Data Analyst | Estadística y análisis exploratorio |
| Bengochea, Marcelo | BI / GIS Developer | Dashboard, mapas y visualización |

Cada área cuenta con un responsable principal, promoviendo
la colaboración transversal entre todos los integrantes.

Las responsabilidades podrán ajustarse según las necesidades
del proyecto y las decisiones del equipo.

## 20. Roadmap

### Infraestructura base

- [x] Creación del repositorio.
- [x] Estrategia de ramas Git.
- [x] Infraestructura Docker Compose.
- [x] PostgreSQL y PostGIS.
- [x] Conectividad Python.
- [x] Health Check.
- [x] Pipeline ETL de demostración.
- [x] Pruebas automatizadas.
- [x] Cobertura de código.
- [x] Migraciones y seed.
- [x] Backup y recuperación.
- [x] Instalador Windows.
- [x] Instalador Bash validado en WSL2.
- [ ] Documentación técnica completa.
- [ ] Integración continua con GitHub Actions.
- [ ] Auditoría final de seguridad.
- [ ] Validación desde un clon limpio.
- [ ] Integración de infraestructura en develop.

### Plataforma de datos

- [ ] Ingesta de datos epidemiológicos.
- [ ] Ingesta de datos meteorológicos.
- [ ] Ingesta de datos hidrológicos.
- [ ] Integración de información geográfica.
- [ ] Implementación de la capa Bronze.
- [ ] Implementación de la capa Silver.
- [ ] Implementación de modelos Gold.
- [ ] Integración de dbt Core.
- [ ] Orquestación mediante Apache Airflow.
- [ ] Análisis estadístico.
- [ ] Análisis geoespacial.
- [ ] Dashboard interactivo.

### Cloud y despliegue

- [ ] Infraestructura AWS EC2.
- [ ] Almacenamiento AWS S3.
- [ ] Configuración de seguridad Cloud.
- [ ] Publicación del dashboard.
- [ ] Configuración de dominio.
- [ ] Configuración HTTPS.
- [ ] Validación integral del despliegue.

## 21. Cronograma

| Hito | Fecha objetivo |
|---|---|
| Inicio del proyecto | 25/11/2026 |
| Versión estable | 12/12/2026 |
| Code Freeze | 15/12/2026 |
| Presentación final | 18/12/2026 |

## 22. Documentación adicional

Los siguientes documentos forman parte del plan de
documentación técnica y se completarán progresivamente.

- [Project Charter](docs/project-charter.md)
- [Arquitectura](docs/architecture.md)
- [Requerimientos](docs/requirements.md)
- [Deployment Guide](docs/deployment-guide.md)
- [Contributing Guide](docs/contributing.md)
- [Git Workflow](docs/git-workflow.md)
- [Testing Plan](docs/testing-plan.md)
- [Backup and Recovery](docs/backup-recovery.md)
- [Troubleshooting](docs/troubleshooting.md)
- [Data Sources](docs/data-sources.md)
- [Data Dictionary](docs/data-dictionary.md)
- [Security & DevSecOps](docs/security.md)

## 23. Limitaciones y consideraciones

DengueWatch NEA es un proyecto educativo y de investigación.

Las asociaciones estadísticas observadas no implican
necesariamente relaciones de causalidad.

La disponibilidad, actualización y granularidad de las
fuentes públicas pueden limitar los análisis realizados.

La plataforma no constituye una herramienta de diagnóstico
médico ni reemplaza los sistemas oficiales de vigilancia
epidemiológica.

Los resultados deberán interpretarse considerando
la calidad de los datos y las limitaciones metodológicas.

---

**DengueWatch NEA**

Data Engineering | DataOps | Cloud Computing |
Geospatial Analytics

Bootcamp Data + Cloud — Devlights, 2026.
