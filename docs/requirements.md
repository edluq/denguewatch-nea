
# Software Requirements Specification — DengueWatch NEA

## 1. Información general

| Campo | Valor |
|---|---|
| Proyecto | DengueWatch NEA |
| Equipo | Equipo 8 |
| Documento | Software Requirements Specification |
| Versión | 1.0 |
| Fecha | 04/12/2026 |
| Estado | En desarrollo |

## 2. Propósito

Este documento establece los requerimientos funcionales,
no funcionales, de datos, seguridad e infraestructura
de DengueWatch NEA.

Su objetivo es definir criterios verificables para
orientar el desarrollo, las pruebas y la aceptación
de los entregables.

## 3. Alcance

La plataforma deberá integrar información pública
epidemiológica y ambiental de Corrientes y Chaco,
procesarla mediante pipelines reproducibles y
presentar los resultados mediante un dashboard.

El período objetivo será 2019-2026, sujeto a la
disponibilidad y compatibilidad de las fuentes.

## 4. Clasificación de prioridades

Se utilizará una clasificación basada en MoSCoW.

| Prioridad | Significado |
|---|---|
| Must | Obligatorio para el MVP |
| Should | Importante, sujeto al cronograma |
| Could | Ampliación opcional |
| Won't | Fuera del alcance de esta entrega |

## 5. Estados

| Estado | Significado |
|---|---|
| Implementado | Funcionalidad desarrollada |
| Validado | Implementación con evidencia de pruebas |
| Parcial | Implementación incompleta |
| Pendiente | No implementado |
| Diferido | Reservado para una etapa posterior |

## 6. Requerimientos funcionales

### 6.1. Ingesta de datos

| ID | Requerimiento | Prioridad | Estado |
|---|---|---|---|
| RF-001 | Extraer datos epidemiológicos públicos | Must | Pendiente |
| RF-002 | Extraer datos meteorológicos | Must | Pendiente |
| RF-003 | Extraer información hidrológica | Should | Pendiente |
| RF-004 | Incorporar información geográfica | Must | Pendiente |
| RF-005 | Preservar los archivos originales | Must | Pendiente |
| RF-006 | Registrar procedencia y fecha de extracción | Must | Pendiente |
| RF-007 | Detectar cambios en archivos de origen | Should | Pendiente |
| RF-008 | Gestionar errores de descarga | Must | Pendiente |

### 6.2. Procesamiento y calidad

| ID | Requerimiento | Prioridad | Estado |
|---|---|---|---|
| RF-009 | Validar columnas y tipos de datos | Must | Parcial |
| RF-010 | Detectar registros duplicados | Must | Parcial |
| RF-011 | Detectar valores faltantes | Must | Parcial |
| RF-012 | Normalizar dimensiones temporales | Must | Pendiente |
| RF-013 | Normalizar dimensiones geográficas | Must | Parcial |
| RF-014 | Registrar registros rechazados | Should | Pendiente |
| RF-015 | Exportar datasets CSV y Parquet | Should | Validado |
| RF-016 | Permitir reprocesamientos sin duplicar datos | Must | Parcial |

Las funcionalidades parciales fueron implementadas
sobre datos de demostración y deberán adaptarse a
los datasets reales.

### 6.3. Almacenamiento y modelado

| ID | Requerimiento | Prioridad | Estado |
|---|---|---|---|
| RF-017 | Almacenar información en PostgreSQL | Must | Validado |
| RF-018 | Habilitar operaciones PostGIS | Must | Validado |
| RF-019 | Separar esquemas Bronze, Silver, Gold y Audit | Must | Validado |
| RF-020 | Implementar modelos Silver | Must | Pendiente |
| RF-021 | Implementar modelos Gold | Must | Pendiente |
| RF-022 | Construir modelos analíticos dbt | Must | Pendiente |
| RF-023 | Documentar el modelo de datos | Must | Pendiente |
| RF-024 | Implementar restricciones e índices | Must | Parcial |

### 6.4. Análisis

| ID | Requerimiento | Prioridad | Estado |
|---|---|---|---|
| RF-025 | Analizar evolución temporal del dengue | Must | Pendiente |
| RF-026 | Comparar Corrientes y Chaco | Must | Pendiente |
| RF-027 | Analizar estacionalidad | Should | Pendiente |
| RF-028 | Analizar asociaciones con temperatura | Must | Pendiente |
| RF-029 | Analizar asociaciones con precipitaciones | Must | Pendiente |
| RF-030 | Analizar asociaciones con humedad | Should | Pendiente |
| RF-031 | Analizar indicadores hidrológicos | Should | Pendiente |
| RF-032 | Evaluar asociaciones con desfases temporales | Should | Pendiente |
| RF-033 | Explorar indicadores ENSO | Could | Pendiente |
| RF-034 | Evaluar modelos predictivos experimentales | Could | Diferido |

Los análisis dependerán de la disponibilidad y calidad
de las fuentes.

Las asociaciones estadísticas no deberán presentarse
como evidencia suficiente de causalidad.

### 6.5. Dashboard

| ID | Requerimiento | Prioridad | Estado |
|---|---|---|---|
| RF-035 | Mostrar indicadores epidemiológicos | Must | Pendiente |
| RF-036 | Mostrar series temporales | Must | Pendiente |
| RF-037 | Mostrar información geoespacial | Must | Pendiente |
| RF-038 | Filtrar por provincia | Must | Pendiente |
| RF-039 | Filtrar por período | Must | Pendiente |
| RF-040 | Comparar variables ambientales | Must | Pendiente |
| RF-041 | Informar fuentes y actualización | Must | Pendiente |
| RF-042 | Permitir descarga de resultados agregados | Could | Pendiente |
| RF-043 | Mostrar limitaciones metodológicas | Must | Pendiente |

### 6.6. Automatización

| ID | Requerimiento | Prioridad | Estado |
|---|---|---|---|
| RF-044 | Automatizar instalación Windows | Must | Validado |
| RF-045 | Automatizar instalación Linux | Must | Validado en WSL2 |
| RF-046 | Verificar prerrequisitos | Must | Validado |
| RF-047 | Ejecutar Health Check | Must | Validado |
| RF-048 | Aplicar migración y seed de laboratorio | Must | Validado |
| RF-049 | Orquestar pipelines mediante Airflow | Must | Pendiente |
| RF-050 | Registrar ejecuciones de pipelines | Must | Parcial |
| RF-051 | Implementar reintentos controlados | Should | Pendiente |
| RF-052 | Automatizar pruebas mediante CI | Must | Pendiente |

### 6.7. Backup y recuperación

| ID | Requerimiento | Prioridad | Estado |
|---|---|---|---|
| RF-053 | Generar backups PostgreSQL | Must | Validado |
| RF-054 | Verificar catálogo del backup | Must | Validado |
| RF-055 | Calcular checksum SHA-256 | Must | Validado |
| RF-056 | Registrar metadatos del backup | Must | Validado |
| RF-057 | Restaurar en una base independiente | Must | Validado |
| RF-058 | Programar backups periódicos | Should | Pendiente |
| RF-059 | Almacenar backups en S3 | Should | Pendiente |

## 7. Requerimientos no funcionales

### 7.1. Calidad y mantenibilidad

| ID | Requerimiento | Criterio |
|---|---|---|
| RNF-001 | Modularidad | Separación extract, validation, transform, load y utils |
| RNF-002 | Cobertura | Mínimo 80% sobre src |
| RNF-003 | Pruebas | Todas las pruebas obligatorias exitosas |
| RNF-004 | Documentación | Procedimientos principales documentados |
| RNF-005 | Versionado | Código administrado mediante Git |
| RNF-006 | Integración | Cambios revisados mediante Pull Requests |

### 7.2. Reproducibilidad y portabilidad

| ID | Requerimiento | Criterio |
|---|---|---|
| RNF-007 | Instalación reproducible | Instalador exitoso desde un clon limpio |
| RNF-008 | Dependencias | Versiones directas declaradas |
| RNF-009 | Portabilidad | Windows y Linux validados |
| RNF-010 | Configuración | Variables de entorno documentadas |
| RNF-011 | Reejecución | Instalador conserva configuración existente |
| RNF-012 | Aislamiento | Entornos de prueba independientes |

La validación Linux actual corresponde a Ubuntu
mediante WSL2.

Linux nativo deberá validarse durante el despliegue.

### 7.3. Rendimiento

| ID | Requerimiento | Objetivo propuesto |
|---|---|---|
| RNF-013 | Health Check | Finalizar en menos de 30 segundos |
| RNF-014 | Dashboard | Consultas habituales en menos de 5 segundos |
| RNF-015 | Procesamiento | Registrar duración de cada ejecución |
| RNF-016 | Consultas espaciales | Utilizar índices cuando corresponda |

Los objetivos de rendimiento deberán medirse bajo
condiciones documentadas de hardware, volumen de datos
y concurrencia.

No representan resultados ya obtenidos ni garantías
de producción.

### 7.4. Seguridad

| ID | Requerimiento | Criterio |
|---|---|---|
| RNF-017 | Credenciales | No incluir secretos en el repositorio |
| RNF-018 | Configuración | Utilizar variables de entorno |
| RNF-019 | Logging | No registrar contraseñas |
| RNF-020 | PostgreSQL | Sin exposición pública |
| RNF-021 | Dashboard | Acceso mediante HTTPS |
| RNF-022 | IAM | Aplicar permisos mínimos necesarios |
| RNF-023 | S3 | Bloquear acceso público |
| RNF-024 | Datos personales | No procesar información identificable |
| RNF-025 | Acceso administrativo | Restringir interfaces administrativas |

### 7.5. Recuperación y confiabilidad

| ID | Requerimiento | Objetivo |
|---|---|---|
| RNF-026 | Persistencia | Conservar datos al detener contenedores |
| RNF-027 | Detección de fallos | Health Check con código de salida |
| RNF-028 | Integridad de backup | SHA-256 coincidente |
| RNF-029 | Restauración | Recuperación verificada |
| RNF-030 | RPO | Objetivo propuesto de 24 horas |
| RNF-031 | RTO | Objetivo propuesto de 30 minutos |

RPO y RTO son objetivos de diseño pendientes de
validación con datos reales y backups programados.

La infraestructura actual no implementa alta
disponibilidad ni recuperación a un punto en el tiempo.

### 7.6. Observabilidad

| ID | Requerimiento | Criterio |
|---|---|---|
| RNF-032 | Logging | Registrar eventos y errores |
| RNF-033 | Trazabilidad | Identificar ejecuciones de pipelines |
| RNF-034 | Auditoría | Registrar cantidades procesadas |
| RNF-035 | Monitoreo | Detectar indisponibilidad de servicios |
| RNF-036 | Alertas | Notificar fallos relevantes cuando se implementen |

### 7.7. Usabilidad

| ID | Requerimiento | Criterio |
|---|---|---|
| RNF-037 | Navegación | Dashboard con estructura comprensible |
| RNF-038 | Visualización | Gráficos y mapas con unidades y referencias |
| RNF-039 | Idioma | Interfaz principal en español |
| RNF-040 | Transparencia | Mostrar fuentes, períodos y limitaciones |

## 8. Requerimientos de datos

| ID | Requerimiento |
|---|---|
| RD-001 | Utilizar fuentes públicas autorizadas |
| RD-002 | Registrar organismo proveedor |
| RD-003 | Registrar URL de origen |
| RD-004 | Registrar fecha de extracción |
| RD-005 | Preservar archivos originales |
| RD-006 | Calcular checksum de archivos originales |
| RD-007 | Documentar granularidad temporal |
| RD-008 | Documentar granularidad geográfica |
| RD-009 | Identificar períodos incompletos |
| RD-010 | Diferenciar datos faltantes de valores cero |
| RD-011 | Documentar unidades de medida |
| RD-012 | Normalizar identificadores geográficos |
| RD-013 | Documentar reglas de transformación |
| RD-014 | Identificar registros rechazados |
| RD-015 | Evitar duplicaciones según claves definidas |
| RD-016 | Mantener trazabilidad entre capas |
| RD-017 | Documentar condiciones de uso |
| RD-018 | Excluir información personal identificable |

## 9. Requerimientos Cloud

| ID | Requerimiento | Prioridad |
|---|---|---|
| RC-001 | Desplegar servicios mediante AWS EC2 | Must |
| RC-002 | Utilizar AWS S3 para almacenamiento | Must |
| RC-003 | Publicar dashboard mediante dominio | Must |
| RC-004 | Configurar HTTPS | Must |
| RC-005 | Configurar Security Groups | Must |
| RC-006 | Implementar IAM Role | Must |
| RC-007 | Configurar almacenamiento persistente | Must |
| RC-008 | Establecer control de costos | Must |
| RC-009 | Configurar backups remotos | Should |
| RC-010 | Documentar procedimiento de despliegue | Must |
| RC-011 | Automatizar infraestructura con Terraform | Could |
| RC-012 | Implementar monitoreo avanzado | Could |

Todos los requerimientos Cloud están pendientes
de implementación y validación.

## 10. Casos de uso principales

### CU-001 — Instalar entorno de desarrollo

Actor: integrante del equipo.

Precondiciones:

- Acceso al repositorio.
- Git instalado.
- Python 3.13 disponible.
- Docker operativo.

Flujo principal:

1. Clonar el repositorio.
2. Configurar el archivo .env.
3. Ejecutar el instalador correspondiente.
4. Inicializar PostgreSQL y PostGIS.
5. Aplicar migración y seed.
6. Ejecutar Health Check.
7. Ejecutar pruebas automatizadas.

Resultado esperado:

Entorno operativo y reproducible.

### CU-002 — Ejecutar ingesta

Actor: Data Engineer o proceso automatizado.

Flujo principal:

1. Consultar fuente pública.
2. Descargar información.
3. Registrar metadatos.
4. Calcular checksum.
5. Almacenar archivo original.
6. Registrar resultado.

Resultado esperado:

Dataset disponible en Bronze con trazabilidad.

### CU-003 — Procesar datos

Actor: Data Engineer o Apache Airflow.

Flujo principal:

1. Leer datos originales.
2. Validar estructura.
3. Identificar errores.
4. Transformar registros.
5. Cargar datos válidos en Silver.
6. Registrar métricas de procesamiento.

Resultado esperado:

Datos normalizados y disponibles para análisis.

### CU-004 — Generar modelos analíticos

Actor: Analytics Engineer o proceso automatizado.

Flujo principal:

1. Consultar fuentes Silver.
2. Ejecutar modelos dbt.
3. Ejecutar tests de datos.
4. Generar indicadores Gold.
5. Registrar resultado.

Resultado esperado:

Modelos analíticos verificables.

### CU-005 — Consultar dashboard

Actor: usuario final.

Flujo principal:

1. Acceder al dominio.
2. Seleccionar provincia.
3. Seleccionar período.
4. Consultar indicadores.
5. Visualizar gráficos y mapas.
6. Consultar fuentes y limitaciones.

Resultado esperado:

Información agregada comprensible y accesible.

### CU-006 — Generar backup

Actor: administrador o proceso autorizado.

Flujo principal:

1. Ejecutar backup_database.py.
2. Generar archivo Custom.
3. Verificar catálogo.
4. Calcular checksum.
5. Registrar metadatos.
6. Confirmar resultado.

Resultado esperado:

Backup verificable y disponible para restauración.

### CU-007 — Restaurar base de datos

Actor: administrador autorizado.

Flujo principal:

1. Seleccionar backup.
2. Verificar checksum.
3. Crear base independiente.
4. Ejecutar pg_restore.
5. Validar estructuras y registros.
6. Ejecutar Health Check.
7. Ejecutar pruebas de integración.

Resultado esperado:

Información recuperada sin afectar la base original.

## 11. Criterios de aceptación

| ID | Criterio | Estado |
|---|---|---|
| CA-001 | PostgreSQL y PostGIS operativos | Validado |
| CA-002 | Health Check con código 0 | Validado |
| CA-003 | Pipeline de laboratorio exitoso | Validado |
| CA-004 | Diez localidades sin duplicados | Validado |
| CA-005 | Exportación CSV y Parquet equivalente | Validado |
| CA-006 | Pruebas automatizadas exitosas | Validado |
| CA-007 | Cobertura src mayor o igual al 80% | Validado |
| CA-008 | Backup y restauración verificados | Validado |
| CA-009 | Instalador Windows operativo | Validado |
| CA-010 | Instalador Bash operativo en WSL2 | Validado |
| CA-011 | Instalación desde clon limpio remoto | Pendiente |
| CA-012 | Pipeline epidemiológico real | Pendiente |
| CA-013 | Integración de fuente ambiental | Pendiente |
| CA-014 | Modelos Silver y Gold operativos | Pendiente |
| CA-015 | Modelos dbt y tests de datos exitosos | Pendiente |
| CA-016 | Orquestación Airflow operativa | Pendiente |
| CA-017 | Dashboard funcional | Pendiente |
| CA-018 | Despliegue EC2 operativo | Pendiente |
| CA-019 | Almacenamiento S3 operativo | Pendiente |
| CA-020 | Dominio y HTTPS operativos | Pendiente |
| CA-021 | GitHub Actions exitoso | Pendiente |
| CA-022 | Documentación técnica completa | Parcial |
| CA-023 | Auditoría final de seguridad | Pendiente |

## 12. Matriz inicial de trazabilidad

| Requerimiento | Implementación o evidencia | Aceptación |
|---|---|---|
| RF-009 a RF-011 | validate_locations.py y tests unitarios | CA-003, CA-004 |
| RF-015 | export_files.py | CA-005 |
| RF-017 y RF-018 | Docker Compose y Health Check | CA-001, CA-002 |
| RF-044 | setup_dev.ps1 | CA-009 |
| RF-045 | setup_dev.sh | CA-010 |
| RF-047 | test_db_connection.py | CA-002 |
| RF-048 | seed_database.py | CA-004 |
| RF-049 | DAGs Airflow previstos | CA-016 |
| RF-052 | Workflow GitHub Actions previsto | CA-021 |
| RF-053 a RF-057 | Backup y restauración independiente | CA-008 |
| RNF-002 | Pytest-cov | CA-007 |
| RNF-003 | Pytest | CA-006 |
| RC-001 | Infraestructura EC2 prevista | CA-018 |
| RC-002 | Almacenamiento S3 previsto | CA-019 |
| RC-003 y RC-004 | Dominio y HTTPS previstos | CA-020 |

La matriz se actualizará a medida que se incorporen
nuevas funcionalidades.

## 13. Restricciones

- Fecha de entrega: 18/12/2026.
- Equipo de cinco integrantes.
- Presupuesto Cloud limitado.
- Dependencia de fuentes públicas.
- Recursos computacionales disponibles.
- Uso de AWS EC2 y S3.
- Publicación del dashboard mediante dominio.
- Cumplimiento de condiciones de uso de datasets.

## 14. Fuera del alcance

- Diagnóstico médico.
- Identificación de pacientes.
- Vigilancia epidemiológica oficial.
- Predicciones clínicas validadas.
- Garantías de disponibilidad 24/7.
- Alta disponibilidad multi-región.
- Procesamiento distribuido masivo.
- Kubernetes como requisito del MVP.

## 15. Gestión de cambios

Los nuevos requerimientos deberán:

1. Registrarse mediante GitHub Issues.
2. Evaluarse según impacto y prioridad.
3. Identificar dependencias.
4. Definir responsable.
5. Establecer criterios de aceptación.
6. Actualizar la documentación.
7. Integrarse mediante Pull Request.

Los cambios que comprometan la entrega deberán
evaluarse antes de incorporarse al MVP.

## 16. Definition of Done

Una funcionalidad se considerará terminada cuando:

- Cumpla el requerimiento asociado.
- Tenga código versionado.
- Incluya validaciones apropiadas.
- Gestione errores relevantes.
- No exponga credenciales.
- Cuente con pruebas cuando corresponda.
- Tenga documentación actualizada.
- Supere los criterios de aceptación.
- Sea revisada mediante Pull Request.
- Se integre correctamente en develop.

## 17. Control de versiones

| Versión | Fecha | Descripción |
|---|---|---|
| 1.0 | 04/12/2026 | Especificación inicial de requerimientos |

---

DengueWatch NEA — Equipo 8

Bootcamp Data + Cloud — Devlights, 2026.
