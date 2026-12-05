
# System Architecture — DengueWatch NEA

## 1. Información del documento

| Campo | Valor |
|---|---|
| Proyecto | DengueWatch NEA |
| Equipo | Equipo 8 |
| Versión | 1.0 |
| Fecha | 04/12/2026 |
| Responsable | Technical Lead / Cloud & DataOps |
| Estado | Arquitectura incremental |

## 2. Propósito

Este documento describe la arquitectura lógica, física,
tecnológica y operativa de DengueWatch NEA.

Se distinguen dos estados:

- AS-IS: infraestructura actualmente implementada.
- TO-BE: arquitectura objetivo del proyecto.

La solución se desarrollará de manera incremental,
priorizando la reproducibilidad, seguridad, calidad
de datos y cumplimiento de los entregables.

## 3. Principios de arquitectura

- Separación de responsabilidades.
- Modularidad.
- Reproducibilidad.
- Portabilidad.
- Automatización.
- Seguridad por diseño.
- Trazabilidad de datos.
- Persistencia de información.
- Procesamiento incremental.
- Capacidad de recuperación.
- Uso prioritario de tecnologías Open Source.
- Optimización de costos Cloud.

## 4. Contexto del sistema

DengueWatch NEA integra información epidemiológica,
meteorológica, hidrológica y geográfica para facilitar
el análisis exploratorio del dengue en Corrientes y Chaco.

### Actores

| Actor | Interacción |
|---|---|
| Data Engineer | Ingesta y procesamiento |
| Analytics Engineer | Modelado y transformación |
| Data Analyst | Análisis exploratorio |
| BI / GIS Developer | Visualización y mapas |
| Cloud & DataOps | Infraestructura y operación |
| Usuario final | Consulta del dashboard |
| Fuentes externas | Provisión de información pública |

## 5. Arquitectura lógica objetivo

```mermaid
flowchart TD
    A[Fuentes epidemiológicas] --> E[Ingesta Python]
    B[Fuentes meteorológicas] --> E
    C[Fuentes hidrológicas] --> E
    D[Fuentes geográficas] --> E

    E --> F[Bronze Raw Data]
    F --> G[Validación y transformación]
    G --> H[Silver PostgreSQL PostGIS]
    H --> I[Gold dbt Data Marts]

    I --> J[Análisis estadístico]
    I --> K[Dashboard Streamlit]

    L[Apache Airflow] -. Orquestación .-> E
    L -. Orquestación .-> G
    L -. Orquestación .-> I

    E -. Metadatos .-> M[Audit]
    G -. Calidad .-> M
    I -. Resultados .-> M
```

El flujo representa el diseño objetivo.

La ingesta real, los modelos analíticos, la orquestación
y el dashboard todavía requieren implementación.

## 6. Arquitectura Medallion

### 6.1. Bronze

Responsabilidades:

- Preservar los archivos originales.
- Registrar la procedencia.
- Registrar fecha y hora de extracción.
- Calcular checksum SHA-256.
- Identificar versiones de los datasets.
- Permitir reprocesamientos.

Almacenamiento previsto:

- Desarrollo: data/bronze/.
- Cloud: AWS S3 privado.

Formatos previstos:

- CSV.
- JSON.
- Parquet.
- GeoJSON.
- Otros formatos según la fuente.

La capa Bronze conservará el formato original cuando
sea necesario para garantizar la trazabilidad.

### 6.2. Silver

Responsabilidades:

- Validación de esquemas.
- Normalización de tipos.
- Control de duplicados.
- Tratamiento de valores faltantes.
- Estandarización temporal.
- Normalización geográfica.
- Integración de fuentes compatibles.

Almacenamiento previsto:

- PostgreSQL.
- PostGIS.
- Esquema silver.

### 6.3. Gold

Responsabilidades:

- Modelado analítico.
- Agregaciones.
- Construcción de indicadores.
- Preparación de datasets para análisis.
- Generación de data marts.

Tecnologías previstas:

- dbt Core.
- PostgreSQL.
- PostGIS.

Los modelos definitivos dependerán de la granularidad
y estructura de los datos reales.

### 6.4. Audit

Responsabilidades previstas:

- Registro de ejecuciones.
- Estado de pipelines.
- Cantidad de registros procesados.
- Registros rechazados.
- Duración de procesos.
- Controles de calidad.
- Metadatos de ingesta.
- Información de errores.

El esquema audit ya existe, pero sus tablas operativas
todavía deben implementarse.

### 6.5. Sandbox

Entorno destinado a experimentación, pruebas y desarrollo.

Actualmente contiene la tabla:

sandbox.localidades

Esta tabla no contiene registros epidemiológicos reales.

## 7. Arquitectura física actual — AS-IS

```mermaid
flowchart TD
    subgraph HOST["Host Windows o Linux WSL2"]
        A[Python 3.13]
        B[Scripts de automatización]
        C[Pytest]
        D[Archivos CSV y Parquet]
        E[Backups locales]

        subgraph DOCKER["Docker Compose"]
            F[PostgreSQL 16 PostGIS 3.5]
            G[pgAdmin 9]
            H[(postgres_data)]
            I[(pgadmin_data)]

            G -->|TCP 5432| F
            F --- H
            G --- I
        end

        A -->|TCP 5433| F
        B --> F
        C --> F
        A --> D
        B --> E
    end
```

## 8. Componentes implementados

| Componente | Tecnología | Estado |
|---|---|---|
| Base de datos | PostgreSQL 16 | Validado |
| Extensión espacial | PostGIS 3.5 | Validado |
| Administración | pgAdmin 9 | Validado |
| Contenedores | Docker Compose | Validado |
| Runtime | Python 3.13 | Validado |
| Conectividad | SQLAlchemy y Psycopg | Validado |
| Procesamiento | Pandas | Validado |
| Exportación | CSV y PyArrow Parquet | Validado |
| Testing | Pytest y Pytest-cov | Validado |
| Instalador Windows | PowerShell | Validado |
| Instalador Linux | Bash sobre WSL2 | Validado |
| Backup | pg_dump | Validado |
| Restauración | pg_restore | Validado |

## 9. Arquitectura de red local

| Origen | Destino | Puerto | Propósito |
|---|---|---:|---|
| Python host | PostgreSQL | 5433 | Conexión SQL |
| Navegador host | pgAdmin | 5050 | Administración |
| pgAdmin Docker | postgres | 5432 | Conexión interna |
| Host | pgAdmin Docker | 80 interno | Interfaz web |

Los servicios publicados se encuentran vinculados
a la interfaz loopback 127.0.0.1.

La comunicación entre contenedores utiliza la red
privada creada por Docker Compose.

### Resolución de nombres

Desde el host:

- PostgreSQL: localhost:5433.
- pgAdmin: localhost:5050.

Desde otros contenedores de la misma red:

- PostgreSQL: postgres:5432.

No utilizar localhost para acceder a otro contenedor.

## 10. Persistencia

| Volumen | Propósito |
|---|---|
| postgres_data_v2 | Persistencia PostgreSQL |
| pgadmin_data_v2 | Configuración de pgAdmin |

Los volúmenes permiten conservar información cuando
los contenedores se detienen o recrean.

Los volúmenes no sustituyen una estrategia de backup.

La eliminación de volúmenes puede provocar pérdida
de información.

No ejecutar docker compose down -v sobre un entorno
con datos que deban conservarse.

## 11. Arquitectura de base de datos

Base de datos de desarrollo:

denguewatch

### Esquemas

| Esquema | Estado |
|---|---|
| bronze | Creado; modelos pendientes |
| silver | Creado; modelos pendientes |
| gold | Creado; modelos pendientes |
| audit | Creado; modelos pendientes |
| sandbox | Implementado |

### Modelo de demostración

```mermaid
erDiagram
    LOCALIDADES {
        integer id_localidad PK
        varchar nombre
        varchar provincia
        geometry ubicacion
    }
```

Tabla: sandbox.localidades.

Restricciones:

- Clave primaria id_localidad.
- Identificador generado mediante IDENTITY.
- Campos obligatorios.
- Restricción UNIQUE sobre nombre y provincia.
- Geometría Point con SRID 4326.
- Índices espaciales GiST.

La tabla contiene diez localidades de demostración:
cinco de Corrientes y cinco del Chaco.

## 12. Arquitectura geoespacial

Sistema de referencia utilizado:

EPSG:4326 — WGS 84.

Las coordenadas se almacenan mediante:

GEOMETRY(Point, 4326)

El orden de las coordenadas es:

longitud, latitud.

Operaciones validadas:

- ST_MakePoint.
- ST_SetSRID.
- ST_X.
- ST_Y.
- ST_Distance.
- ST_DWithin.
- Conversión a geography.
- Índices GiST.
- EXPLAIN ANALYZE.

Para calcular distancias en metros se utilizará
geography o una proyección métrica apropiada.

No interpretar directamente las distancias de
geometry EPSG:4326 como metros.

## 13. Arquitectura del código Python

```text
src/
├── extract/
│   └── extract_locations.py
├── validation/
│   └── validate_locations.py
├── transform/
│   └── transform_locations.py
├── load/
│   └── export_files.py
└── utils/
    └── database.py
```

### Responsabilidades

| Módulo | Función |
|---|---|
| extract | Extracción de información |
| validation | Reglas de calidad |
| transform | Normalización y enriquecimiento |
| load | Persistencia y exportación |
| utils | Componentes reutilizables |

Los módulos deben mantener responsabilidades
específicas y evitar dependencias innecesarias.

## 14. Gestión de conexiones

El módulo src/utils/database.py centraliza
la configuración de acceso a PostgreSQL.

Funciones principales:

- get_database_url().
- get_engine().
- close_engine().

Características:

- Configuración mediante variables de entorno.
- Construcción segura de URL con SQLAlchemy.
- Reutilización del Engine.
- Connection pooling.
- pool_pre_ping.
- Timeout de conexión.
- Liberación de recursos.
- Ocultamiento de contraseñas en logs.

La configuración de producción deberá utilizar
credenciales y permisos específicos por servicio.

## 15. Pipeline ETL implementado

```mermaid
flowchart LR
    A[Sandbox Localidades] --> B[Extract]
    B --> C[Validate]
    C --> D[Transform]
    D --> E[Validate]
    E --> F[CSV]
    E --> G[Parquet]
```

Punto de entrada:

python -m scripts.run_locations_pipeline

### Extracción

Consulta PostgreSQL y obtiene:

- id_localidad.
- nombre.
- provincia.
- latitud.
- longitud.

### Validación

Controla:

- Dataset vacío.
- Columnas obligatorias.
- Valores nulos.
- Identificadores duplicados.
- Localidades duplicadas.
- Provincias permitidas.
- Rangos de coordenadas.
- Nombres vacíos.

### Transformación

Incorpora:

- Normalización de textos.
- Código de provincia.
- Región.
- País.
- Fuente.
- Fecha de procesamiento UTC.

### Exportación

Genera:

- data/sandbox/localidades_demo.csv.
- data/sandbox/localidades_demo.parquet.

Este pipeline valida la infraestructura y los
patrones de desarrollo.

No representa todavía el pipeline epidemiológico.

## 16. Inicialización y migraciones

Archivos implementados:

| Archivo | Responsabilidad |
|---|---|
| database/init/01_init_database.sql | Extensión PostGIS y esquemas base |
| database/migrations/001_create_sandbox.sql | Estructura del sandbox |
| database/seeds/01_seed_localidades.sql | Datos de demostración |
| database/labs/01_postgis_lab.sql | Consultas geoespaciales |

Comando de inicialización:

python -m scripts.seed_database

Las migraciones y el seed de laboratorio pueden
ejecutarse nuevamente sin duplicar las localidades.

El seed está restringido a entornos de desarrollo
y pruebas.

El mecanismo actual no constituye todavía un sistema
completo de versionado de migraciones.

Los scripts de inicialización de PostgreSQL se ejecutan
automáticamente al inicializar un volumen vacío.

## 17. Arquitectura de automatización

| Script | Propósito |
|---|---|
| verify_environment.py | Validar prerrequisitos |
| test_db_connection.py | Verificar PostgreSQL y PostGIS |
| seed_database.py | Aplicar migración y seed |
| run_locations_pipeline.py | Ejecutar ETL de laboratorio |
| backup_database.py | Generar backup lógico |
| setup_dev.ps1 | Automatizar instalación Windows |
| setup_dev.sh | Automatizar instalación Linux |

Los scripts utilizan códigos de salida para facilitar
su integración con herramientas de automatización.

Convención general:

- 0: ejecución exitosa.
- 1: ejecución fallida.

## 18. Arquitectura de orquestación — TO-BE

Apache Airflow será responsable de coordinar
los procesos de ingesta y transformación.

Flujo propuesto:

```mermaid
flowchart TD
    A[Inicio DAG] --> B[Extraer datos]
    B --> C[Guardar Bronze]
    C --> D[Validar datos]
    D --> E[Transformar]
    E --> F[Cargar Silver]
    F --> G[Ejecutar dbt]
    G --> H[Ejecutar tests de datos]
    H --> I[Registrar resultados]
```

Características previstas:

- Dependencias entre tareas.
- Reintentos controlados.
- Timeouts.
- Registro de ejecuciones.
- Procesamiento programado.
- Detección de errores.
- Reprocesamiento de períodos.

Las versiones de Airflow y sus dependencias deberán
validarse en un entorno independiente.

## 19. Modelado analítico — TO-BE

Se propone utilizar dbt Core para transformar
los datos Silver en modelos analíticos Gold.

Capas propuestas:

- Sources.
- Staging.
- Intermediate.
- Marts.

Entidades candidatas:

- Dimensión temporal.
- Dimensión geográfica.
- Hechos epidemiológicos.
- Hechos meteorológicos.
- Hechos hidrológicos.

La estructura definitiva deberá establecerse después
del profiling de las fuentes reales.

No se deben inventar niveles de granularidad que
no estén disponibles en los datasets originales.

## 20. Arquitectura Cloud — TO-BE

```mermaid
flowchart TD
    A[Usuarios] --> B[Dominio DNS]

    subgraph AWS["Amazon Web Services"]
        subgraph EC2["Instancia EC2"]
            C[Nginx HTTPS]
            D[Streamlit]
            E[PostgreSQL PostGIS]
            F[Apache Airflow]
            G[Python ETL y dbt]
            H[(Volumen EBS)]

            C --> D
            D --> E
            F --> G
            G --> E
            E --- H
        end

        I[(S3 Bronze)]
        J[(S3 Backups)]
        K[IAM Role]

        G --> I
        G --> J
        K -. Permisos .-> G
    end

    B --> C
```

### Componentes propuestos

| Servicio | Responsabilidad |
|---|---|
| EC2 | Ejecución de servicios |
| EBS | Persistencia de la instancia |
| S3 | Datos originales y backups |
| IAM | Identidades y permisos |
| Security Groups | Control de tráfico |
| DNS | Resolución del dominio |
| Nginx | Reverse proxy |
| TLS | Protección HTTPS |

El proveedor DNS, la región AWS, el tipo de instancia
y la configuración definitiva se determinarán según
el presupuesto y las pruebas de recursos.

## 21. Seguridad Cloud propuesta

| Puerto | Acceso previsto |
|---|---|
| 22 TCP | IP administrativa autorizada, si se requiere SSH |
| 80 TCP | Redirección HTTPS y validación de certificados |
| 443 TCP | Acceso público al dashboard |
| 5432 TCP | Red privada, sin exposición pública |
| 5433 TCP | Sin exposición pública |
| 5050 TCP | Sin exposición pública |
| 8501 TCP | Acceso interno mediante reverse proxy |
| 8080 TCP | Airflow restringido, sin exposición pública |

Medidas previstas:

- IAM Role asociado a EC2.
- Permisos mínimos necesarios.
- Bloqueo de acceso público en S3.
- Cifrado de almacenamiento.
- HTTPS mediante certificado válido.
- Separación de credenciales.
- Usuario de lectura para el dashboard.
- Acceso administrativo restringido.
- Control de costos y alertas.

La configuración deberá verificarse antes de publicar
el dashboard.

## 22. Testing y Continuous Integration

Pruebas implementadas:

- 39 unitarias.
- 11 de integración.
- 1 End-to-End.

Total histórico: 51 pruebas exitosas.

Cobertura histórica del código src: 100%.

Quality Gate establecido: 80%.

GitHub Actions deberá automatizar:

- Instalación de dependencias.
- Validación de configuración.
- Inicialización de PostgreSQL y PostGIS.
- Migración y seed.
- Health Check.
- Pruebas automatizadas.
- Verificación de cobertura.
- Limpieza del entorno temporal.

La integración continua todavía está pendiente.

## 23. Observabilidad

### Implementado

- Logging de scripts.
- Docker logs.
- Health Check PostgreSQL.
- Códigos de salida.
- Registro de duración de procesos.
- Reportes de testing.

### Planificado

- Historial de ejecuciones Airflow.
- Registro persistente de auditoría.
- Métricas de procesamiento.
- Alertas ante fallos.
- Monitoreo de recursos EC2.

Prometheus y Grafana podrán evaluarse como ampliación
si los recursos y el cronograma lo permiten.

## 24. Backup y recuperación

El mecanismo implementado utiliza:

- pg_dump en formato Custom.
- pg_restore.
- Checksum SHA-256.
- Metadatos JSON.
- Restauración en una base independiente.

Se verificó la recuperación de registros,
la extensión PostGIS y la conectividad.

Mejoras previstas:

- Backups programados.
- Almacenamiento privado en S3.
- Políticas de retención.
- Pruebas periódicas de restauración.
- Alertas de fallos.

Consultar backup-recovery.md.

## 25. Estrategia de entornos

| Entorno | Propósito | Estado |
|---|---|---|
| Development Windows | Desarrollo principal | Validado |
| Development WSL2 | Validación Linux | Validado |
| Testing local | Pruebas automatizadas | Validado |
| CI | Validación temporal | Planificado |
| Cloud MVP | Despliegue AWS | Planificado |

Cada entorno deberá utilizar configuración,
credenciales y recursos independientes cuando
corresponda.

No compartir entornos virtuales Python entre
Windows y Linux.

## 26. Decisiones de arquitectura

| ID | Decisión | Justificación |
|---|---|---|
| ADR-001 | PostgreSQL y PostGIS | Integración relacional y espacial |
| ADR-002 | Docker Compose | Reproducibilidad y simplicidad |
| ADR-003 | Python | Ecosistema de ingeniería de datos |
| ADR-004 | Medallion | Separación de etapas de procesamiento |
| ADR-005 | CSV y Parquet | Interoperabilidad y eficiencia |
| ADR-006 | Pytest | Automatización de pruebas |
| ADR-007 | Airflow | Orquestación prevista |
| ADR-008 | dbt Core | Modelado analítico previsto |
| ADR-009 | EC2 y S3 | Requerimientos Cloud del proyecto |
| ADR-010 | Streamlit | Desarrollo rápido de dashboards |
| ADR-011 | GitFlow simplificado | Colaboración e integración |
| ADR-012 | EC2 con Docker Compose | Reducir complejidad inicial |

Las decisiones correspondientes a componentes futuros
deberán revisarse durante la implementación.

## 27. Limitaciones técnicas

- La infraestructura actual utiliza datos de demostración.
- No existe todavía un pipeline epidemiológico operativo.
- La granularidad de los datasets reales debe verificarse.
- La arquitectura Cloud todavía no fue desplegada.
- No se validó capacidad bajo carga de producción.
- No se implementó alta disponibilidad.
- No se garantiza procesamiento en tiempo real.
- Linux nativo y macOS requieren validación adicional.
- Los recursos necesarios para Airflow deben evaluarse.

Una instancia EC2 única constituye un punto único de
fallo. Los backups reducen el riesgo de pérdida de
información, pero no proporcionan alta disponibilidad.

## 28. Evolución de la arquitectura

La implementación seguirá estas etapas:

1. Infraestructura base.
2. Documentación e integración continua.
3. Ingesta de datos reales.
4. Modelado Silver y Gold.
5. Orquestación.
6. Análisis y visualización.
7. Despliegue AWS.
8. Validación integral.

## 29. Referencias internas

- [Project Charter](project-charter.md)
- [Requirements](requirements.md)
- [Deployment Guide](deployment-guide.md)
- [Testing Plan](testing-plan.md)
- [Backup and Recovery](backup-recovery.md)
- [Data Dictionary](data-dictionary.md)

## 30. Control de versiones

| Versión | Fecha | Descripción |
|---|---|---|
| 1.0 | 04/12/2026 | Arquitectura inicial AS-IS y TO-BE |

---

DengueWatch NEA — Equipo 8

Bootcamp Data + Cloud — Devlights, 2026.
