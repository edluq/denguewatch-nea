
# Testing Plan — DengueWatch NEA

## 1. Información general

| Campo | Valor |
|---|---|
| Proyecto | DengueWatch NEA |
| Equipo | Equipo 8 |
| Versión | 1.0 |
| Fecha | 04/12/2026 |
| Responsable | Technical Lead / Cloud & DataOps |
| Estado | Infraestructura base validada |

## 2. Propósito

Establecer la estrategia de pruebas, aseguramiento
de calidad y validación técnica de DengueWatch NEA.

El objetivo es detectar errores tempranamente,
prevenir regresiones y garantizar la reproducibilidad
de los componentes implementados.

## 3. Objetivos

- Verificar el comportamiento de los módulos Python.
- Validar la conectividad con PostgreSQL.
- Verificar las funcionalidades de PostGIS.
- Validar la calidad de los datos.
- Comprobar la ejecución completa de pipelines.
- Detectar regresiones.
- Verificar la recuperación ante fallos.
- Facilitar la integración continua.
- Mantener evidencia de las validaciones.

## 4. Alcance actual

Componentes implementados y evaluados:

- Configuración de conexión a PostgreSQL.
- Gestión del engine SQLAlchemy.
- Extracción de localidades.
- Validación de datos.
- Transformación de localidades.
- Exportación CSV.
- Exportación Parquet.
- Pipeline ETL de demostración.
- Consultas geoespaciales.

Los componentes epidemiológicos, climáticos,
Airflow, dbt, AWS y dashboard deberán incorporar
sus propias pruebas durante su implementación.

## 5. Herramientas

| Herramienta | Propósito |
|---|---|
| Pytest | Framework de pruebas |
| pytest-cov | Cobertura de código |
| Pandas | Validación de DataFrames |
| SQLAlchemy | Conectividad y consultas |
| Psycopg | Driver PostgreSQL |
| PostgreSQL | Pruebas de integración |
| PostGIS | Validación geoespacial |
| Docker Compose | Entorno reproducible |
| GitHub Actions | CI planificada |

## 6. Estrategia de testing

Se utiliza una pirámide de pruebas compuesta por:

- Pruebas unitarias.
- Pruebas de integración.
- Pruebas End-to-End.

```mermaid
flowchart TD
    A[Unit Testing - 39] --> B[Integration Testing - 11]
    B --> C[End-to-End Testing - 1]
    C --> D[Quality Gate]
    D --> E[Pull Request]
```

Las pruebas unitarias deben ejecutarse de manera
independiente de los servicios externos cuando
sea posible.

Las pruebas de integración utilizan servicios
reales del entorno de desarrollo o testing.

## 7. Estructura de pruebas

```text
tests/
├── conftest.py
├── unit/
│   ├── test_database.py
│   ├── test_validate_locations.py
│   ├── test_transform_locations.py
│   └── test_export_files.py
├── integration/
│   ├── test_database_connection.py
│   └── test_extract_locations.py
└── e2e/
    └── test_locations_pipeline.py
```

## 8. Configuración Pytest

El archivo pytest.ini centraliza la configuración.

Marcadores utilizados:

| Marcador | Propósito |
|---|---|
| unit | Pruebas unitarias |
| integration | Pruebas de integración |
| e2e | Pruebas de extremo a extremo |

Los nuevos tests deberán respetar las convenciones
de nombres y marcadores del proyecto.

## 9. Fixtures

El archivo tests/conftest.py contiene fixtures
reutilizables para preparar datos y configuraciones.

Se utilizan:

- DataFrames de demostración.
- Variables de entorno controladas.
- Configuraciones independientes para pruebas.
- Datos reproducibles.

Las fixtures deben evitar dependencias innecesarias
entre pruebas.

## 10. Pruebas unitarias

| Archivo | Cantidad |
|---|---:|
| test_database.py | 8 |
| test_validate_locations.py | 18 |
| test_transform_locations.py | 9 |
| test_export_files.py | 4 |
| Total | 39 |

### 10.1. Database

Validaciones:

- Construcción de URL.
- Ocultamiento de contraseña.
- Variables obligatorias.
- Puerto inválido.
- Reutilización del engine.
- Liberación del engine y su caché.

### 10.2. Validación de datos

Validaciones:

- Dataset válido.
- Dataset vacío.
- Columnas obligatorias.
- Identificadores duplicados.
- Localidades duplicadas.
- Latitudes fuera de rango.
- Longitudes fuera de rango.
- Provincias no permitidas.
- Nombres vacíos.
- Valores nulos.

### 10.3. Transformación

Validaciones:

- Conservación de registros.
- Columnas esperadas.
- Códigos provinciales.
- Metadatos geográficos.
- Fuente de datos.
- Timestamp de procesamiento.
- Conservación del DataFrame original.
- Normalización de nombres.
- Coordenadas numéricas.

### 10.4. Exportación

Validaciones:

- Creación de archivos.
- Contenido CSV.
- Contenido Parquet.
- Equivalencia entre formatos.

## 11. Pruebas de integración

| Archivo | Cantidad |
|---|---:|
| test_database_connection.py | 6 |
| test_extract_locations.py | 5 |
| Total | 11 |

### 11.1. Conectividad

- Conexión PostgreSQL.
- Consulta SELECT 1.
- Base de datos esperada.
- Usuario esperado.
- Extensión PostGIS.
- Esquemas requeridos.
- Consulta espacial.

### 11.2. Extracción

- Retorno de un DataFrame.
- Cantidad esperada de registros.
- Columnas esperadas.
- Calidad de los datos.
- Distribución provincial.

El dataset de laboratorio contiene diez localidades:

- Cinco de Corrientes.
- Cinco de Chaco.

Estos registros no representan información
epidemiológica real.

## 12. Pruebas End-to-End

Archivo:

tests/e2e/test_locations_pipeline.py

Valida la ejecución completa del pipeline:

1. Extracción.
2. Validación.
3. Transformación.
4. Validación posterior.
5. Exportación.
6. Comprobación de resultados.

Resultados esperados:

- Código de salida exitoso.
- Archivo CSV generado.
- Archivo Parquet generado.
- Diez registros.
- Diez columnas.
- Ausencia de valores nulos.
- Equivalencia de contenido entre formatos.

## 13. Pruebas geoespaciales

Validaciones actuales:

- Disponibilidad de PostGIS.
- Construcción de geometrías.
- Coordenadas EPSG:4326.
- Consultas espaciales.
- Distancia entre localidades de referencia.

Validaciones futuras:

- Geometrías válidas.
- Relaciones espaciales.
- Integridad de límites administrativos.
- Intersecciones.
- Agregaciones geográficas.
- Sistemas de referencia espacial.

## 14. Preparación del entorno

Antes de ejecutar todas las pruebas:

```bash
docker compose up -d --wait --wait-timeout 180
python -m scripts.seed_database
python -m scripts.test_db_connection
```

Utilizar un entorno de desarrollo o testing.

No ejecutar pruebas que modifiquen datos sobre
una base de producción.

## 15. Ejecución de pruebas

### Unitarias

```bash
python -m pytest -m unit
```

### Integración

```bash
python -m pytest -m integration
```

### End-to-End

```bash
python -m pytest -m e2e
```

### Suite completa

```bash
python -m pytest
```

### Listar pruebas sin ejecutarlas

```bash
python -m pytest --collect-only -q
```

### Detener ante el primer fallo

```bash
python -m pytest -x
```

### Ejecutar pruebas previamente fallidas

```bash
python -m pytest --lf
```

## 16. Cobertura de código

```bash
python -m pytest --cov=src --cov-report=term-missing
```

Reporte HTML:

```bash
python -m pytest --cov=src --cov-report=html
```

El reporte HTML se genera en:

htmlcov/index.html

La cobertura actual corresponde a sentencias
ejecutadas dentro de src.

No equivale a cobertura completa de ramas,
escenarios funcionales o scripts operativos.

## 17. Quality Gate

Cobertura mínima propuesta: 80%.

```bash
python -m pytest --cov=src --cov-report=term-missing --cov-fail-under=80
```

Criterios:

- Todas las pruebas requeridas exitosas.
- Cobertura igual o superior al mínimo.
- Sin errores de configuración.
- Sin dependencias incompatibles.
- Health Check exitoso.
- Sin regresiones conocidas bloqueantes.

Un cambio no deberá integrarse únicamente
porque alcanza el porcentaje de cobertura.

## 18. Evidencia de ejecución

Generar reportes:

```bash
python -m pytest --cov=src --cov-report=xml:reports/testing/coverage.xml --junitxml=reports/testing/pytest-results.xml --cov-fail-under=80
```

Los reportes podrán utilizarse como evidencia
local o artefactos de integración continua.

Los archivos generados están excluidos de Git.

## 19. Resultados históricos

Fecha de validación: 04/12/2026.

| Indicador | Resultado |
|---|---:|
| Pruebas unitarias | 39 |
| Pruebas de integración | 11 |
| Pruebas E2E | 1 |
| Total | 51 |
| Pruebas exitosas | 51 |
| Pruebas fallidas | 0 |
| Sentencias evaluadas | 115 |
| Sentencias sin cubrir | 0 |
| Cobertura src | 100% |
| Quality Gate | 80% |
| Duración Windows | 65,87 segundos |

### Cobertura por componente

| Módulo | Sentencias | Cobertura |
|---|---:|---:|
| extract_locations.py | 13 | 100% |
| export_files.py | 15 | 100% |
| transform_locations.py | 19 | 100% |
| database.py | 26 | 100% |
| validate_locations.py | 42 | 100% |

## 20. Validación multiplataforma

| Plataforma | Estado |
|---|---|
| Windows / Python 3.13.5 | Validado |
| Ubuntu 24.04 WSL2 / Python 3.13 | Validado |
| Linux nativo | Pendiente |
| macOS | Pendiente |
| AWS EC2 | Pendiente |
| GitHub Actions | Pendiente |

Las diferencias de tiempo entre plataformas
no constituyen un benchmark controlado.

## 21. Pruebas de resiliencia

Escenarios previamente validados:

- PostgreSQL disponible.
- Interrupción del servicio.
- Health Check durante interrupción.
- Recuperación del servicio.
- Reconexión.
- Persistencia de datos.
- Backup lógico.
- Restauración independiente.
- Validación posterior a restauración.

Consultar backup-recovery.md.

## 22. Testing de datos futuros

Los pipelines epidemiológicos y ambientales
deberán incorporar validaciones de:

- Esquema de entrada.
- Tipos de datos.
- Campos obligatorios.
- Valores faltantes.
- Duplicados.
- Rangos temporales.
- Semanas epidemiológicas.
- Códigos geográficos.
- Unidades de medida.
- Integridad referencial.
- Trazabilidad.
- Idempotencia.
- Cambios inesperados en fuentes externas.

No asumir que ausencia de información equivale
a ausencia de casos epidemiológicos.

## 23. Integración continua

GitHub Actions deberá ejecutar:

1. Checkout del repositorio.
2. Configuración de Python.
3. Instalación de dependencias.
4. Validación de dependencias.
5. Inicialización de PostgreSQL.
6. Migraciones y seed de testing.
7. Health Check.
8. Pytest.
9. Validación de cobertura.
10. Generación de reportes.
11. Limpieza de recursos temporales.

Estado: pendiente de implementación.

## 24. Gestión de defectos

Cada defecto deberá registrar:

- Identificador.
- Componente.
- Descripción.
- Pasos de reproducción.
- Resultado esperado.
- Resultado obtenido.
- Severidad.
- Responsable.
- Estado.
- Evidencia.

Las correcciones relevantes deberán incorporar
pruebas de regresión cuando corresponda.

## 25. Responsabilidades

Cada integrante es responsable de las pruebas
asociadas a sus funcionalidades.

Cloud & DataOps mantiene:

- Entornos reproducibles.
- Infraestructura de testing.
- Quality Gates.
- Integración continua.
- Validaciones transversales.

## 26. Criterios de aceptación

- [ ] Dependencias compatibles.
- [ ] Entorno reproducible.
- [ ] Health Check exitoso.
- [ ] Pruebas unitarias exitosas.
- [ ] Pruebas de integración exitosas.
- [ ] Pruebas E2E exitosas.
- [ ] Cobertura mínima alcanzada.
- [ ] Evidencia disponible.
- [ ] Sin defectos críticos pendientes.

## 27. Limitaciones

La cobertura actual corresponde a la infraestructura
Python y al pipeline de demostración.

No implica validación de:

- Modelos epidemiológicos.
- Predicciones estadísticas.
- Fuentes externas reales.
- Seguridad integral.
- Rendimiento bajo carga.
- Alta disponibilidad.
- Producción AWS.

## 28. Referencias internas

- [Arquitectura](architecture.md)
- [Requerimientos](requirements.md)
- [Instalación](deployment-guide.md)
- [Colaboración](contributing.md)
- [Backup y recuperación](backup-recovery.md)
- [Troubleshooting](troubleshooting.md)

## 29. Control de versiones

| Versión | Fecha | Descripción |
|---|---|---|
| 1.0 | 04/12/2026 | Estrategia inicial de testing |

---

DengueWatch NEA — Equipo 8

Bootcamp Data + Cloud — Devlights, 2026.
