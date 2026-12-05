
# Backup & Disaster Recovery — DengueWatch NEA

## 1. Información general

| Campo | Valor |
|---|---|
| Proyecto | DengueWatch NEA |
| Equipo | Equipo 8 |
| Versión | 1.0 |
| Fecha | 04/12/2026 |
| Responsable | Cloud & DataOps |
| Estado | Backup y restauración local validados |

## 2. Propósito

Establecer procedimientos de respaldo,
verificación y recuperación de la información.

El objetivo es reducir el impacto de incidentes
que afecten la disponibilidad o integridad
de los datos del proyecto.

## 3. Alcance

Infraestructura actual:

- PostgreSQL.
- PostGIS.
- Esquemas de base de datos.
- Tablas.
- Registros.
- Índices.
- Restricciones.
- Migraciones SQL.
- Datos de laboratorio.

Componentes futuros:

- AWS S3.
- Volúmenes EBS.
- Metadatos Airflow.
- Configuración dbt.
- Datasets Bronze, Silver y Gold.
- Configuración de producción.

## 4. Escenarios de riesgo

| Riesgo | Impacto potencial |
|---|---|
| Eliminación accidental | Pérdida de registros |
| Eliminación de volumen | Pérdida de base de datos |
| Corrupción de datos | Información inconsistente |
| Fallo de almacenamiento | Indisponibilidad |
| Migración incorrecta | Daño estructural |
| Fallo del host | Pérdida de disponibilidad |
| Credenciales comprometidas | Acceso no autorizado |
| Error de pipeline | Datos incorrectos |

## 5. Objetivos de recuperación

### RPO

Recovery Point Objective.

Objetivo propuesto: 24 horas.

Representa la pérdida máxima de información
que se busca tolerar ante un incidente.

### RTO

Recovery Time Objective.

Objetivo propuesto: 30 minutos.

Representa el tiempo objetivo para recuperar
la disponibilidad del servicio.

Estos objetivos todavía no están garantizados
por una infraestructura de producción.

## 6. Estrategia de backup

Actualmente se utiliza backup lógico de PostgreSQL
mediante pg_dump en formato custom.

Ventajas:

- Portabilidad.
- Restauración mediante pg_restore.
- Posibilidad de restauración selectiva.
- Compresión.
- Independencia relativa del almacenamiento físico.

Limitaciones:

- No proporciona Point-in-Time Recovery.
- No incluye automáticamente roles globales.
- No respalda archivos externos a PostgreSQL.
- No reemplaza snapshots ni backups físicos.
- Requiere extensiones compatibles en destino.

## 7. Arquitectura de recuperación

```mermaid
flowchart TD
    A[PostgreSQL y PostGIS] --> B[pg_dump]
    B --> C[Archivo dump]
    C --> D[Validación de catálogo]
    D --> E[SHA-256]
    E --> F[Metadatos JSON]
    F --> G[Almacenamiento local]
    G -. Futuro .-> H[AWS S3 privado]
    G --> I[pg_restore]
    I --> J[Base independiente]
    J --> K[Health Check]
    K --> L[Pruebas de integración]
    L --> M[Recuperación validada]
```

## 8. Organización de archivos

```text
backups/
├── postgres/
│   └── .gitkeep
└── metadata/
    └── .gitkeep

reports/
└── recovery/
    └── .gitkeep
```

Los archivos de backup y metadatos privados
no deberán publicarse en GitHub.

## 9. Convención de nombres

Formato:

```text
denguewatch_YYYYMMDD_HHMMSS_identificador.dump
```

El identificador adicional reduce el riesgo
de colisiones entre ejecuciones.

Los timestamps del backup automatizado utilizan UTC.

## 10. Backup automatizado

Script:

scripts/backup_database.py

Ejecutar desde la raíz del proyecto:

```bash
python -m scripts.backup_database
```

El procedimiento:

1. Lee la configuración del entorno.
2. Verifica las variables requeridas.
3. Genera el nombre del backup.
4. Ejecuta pg_dump.
5. Verifica el catálogo mediante pg_restore.
6. Copia el archivo al host.
7. Verifica su existencia y tamaño.
8. Calcula SHA-256.
9. Genera metadatos JSON.
10. Publica los archivos locales.
11. Limpia archivos temporales.

Resultado esperado:

```text
BACKUP STATUS: SUCCESS
```

Verificar también el código de salida del script.

## 11. Metadatos

Los metadatos permiten identificar:

- Proyecto.
- Base de datos.
- Archivo generado.
- Tipo de backup.
- Formato.
- Fecha UTC.
- Tamaño.
- SHA-256.
- Duración.
- Validación de catálogo.
- Estado de restauración.
- Resultado de ejecución.

El campo restore_tested se inicializa como false.

Una restauración manual posterior no modifica
automáticamente ese campo.

La evidencia de restauración deberá registrarse
por separado o actualizarse mediante un proceso
controlado.

## 12. Verificación de integridad

### Windows

```powershell
$backup = Get-ChildItem .\backups\postgres\*.dump |
    Sort-Object LastWriteTime -Descending |
    Select-Object -First 1

if (-not $backup) {
    throw "No se encontraron backups"
}

$metadataPath = Join-Path `
    ".\backups\metadata" `
    ($backup.Name + ".json")

$metadata = Get-Content $metadataPath -Raw |
    ConvertFrom-Json

$hash = (Get-FileHash `
    -Path $backup.FullName `
    -Algorithm SHA256).Hash

if ($hash -ne $metadata.sha256) {
    throw "Backup integrity check failed"
}

Write-Host "Backup integrity: OK"
```

### Linux

```bash
sha256sum backups/postgres/NOMBRE_DEL_BACKUP.dump
```

Comparar el resultado con el SHA-256 registrado
en el archivo de metadatos correspondiente.

SHA-256 permite detectar diferencias respecto
al archivo cuyo hash fue registrado.

No garantiza por sí solo que el backup sea
restaurable ni que su contenido sea correcto.

## 13. Preparación de restauración

Antes de restaurar:

- Identificar el incidente.
- Seleccionar el backup.
- Verificar su fecha.
- Verificar su integridad.
- Confirmar compatibilidad de PostgreSQL.
- Confirmar disponibilidad de PostGIS.
- Verificar espacio disponible.
- Seleccionar una base de destino independiente.

Nunca restaurar directamente sobre producción
sin un procedimiento aprobado.

## 14. Restauración de laboratorio

El siguiente procedimiento está orientado
a PowerShell y al entorno local actual.

Utilizar una base de datos nueva para evitar
sobrescribir información existente.

### 14.1. Seleccionar backup

```powershell
$backup = Get-ChildItem .\backups\postgres\*.dump |
    Sort-Object LastWriteTime -Descending |
    Select-Object -First 1

if (-not $backup) {
    throw "No backup found"
}

$restoreDb = "denguewatch_restore_" +
    (Get-Date -Format "yyyyMMdd_HHmmss")

$remotePath = "/tmp/$($backup.Name)"
```

Verificar primero la integridad según la sección 12.

### 14.2. Crear base independiente

```powershell
docker compose exec -T postgres createdb `
    -U denguewatch_admin `
    -T template0 `
    $restoreDb

if ($LASTEXITCODE -ne 0) {
    throw "Database creation failed"
}
```

El usuario debe coincidir con POSTGRES_USER
del entorno local.

### 14.3. Copiar backup al contenedor

```powershell
docker compose cp `
    $backup.FullName `
    "postgres:$remotePath"

if ($LASTEXITCODE -ne 0) {
    throw "Backup copy failed"
}
```

### 14.4. Restaurar

```powershell
docker compose exec -T postgres pg_restore `
    -U denguewatch_admin `
    -d $restoreDb `
    --exit-on-error `
    --single-transaction `
    --verbose `
    $remotePath

if ($LASTEXITCODE -ne 0) {
    throw "Database restore failed"
}
```

La restauración se ejecuta sobre la nueva base.

## 15. Validación posterior

### PostgreSQL y PostGIS

```powershell
docker compose exec -T postgres psql `
    -U denguewatch_admin `
    -d $restoreDb `
    -c "SELECT current_database(), PostGIS_Full_Version();"
```

### Registros recuperados

```powershell
docker compose exec -T postgres psql `
    -U denguewatch_admin `
    -d $restoreDb `
    -c "SELECT provincia, COUNT(*) FROM sandbox.localidades GROUP BY provincia ORDER BY provincia;"
```

Resultado histórico del laboratorio:

| Provincia | Registros |
|---|---:|
| Chaco | 5 |
| Corrientes | 5 |

### Health Check y pruebas

```powershell
$previousDb = $env:POSTGRES_DB

try {
    $env:POSTGRES_DB = $restoreDb

    python -m scripts.test_db_connection

    if ($LASTEXITCODE -ne 0) {
        throw "Restored database health check failed"
    }

    python -m pytest -m "integration or e2e"

    if ($LASTEXITCODE -ne 0) {
        throw "Restored database tests failed"
    }
}
finally {
    if ($null -eq $previousDb) {
        Remove-Item Env:POSTGRES_DB `
            -ErrorAction SilentlyContinue
    }
    else {
        $env:POSTGRES_DB = $previousDb
    }
}
```

El pipeline E2E utiliza archivos de salida
del entorno local de pruebas.

## 16. Comparación de datos

Comparar origen y destino mediante:

- Cantidad de registros.
- Distribución provincial.
- Claves primarias.
- Restricciones.
- Índices.
- Geometrías.
- Consultas funcionales.
- Hash de contenido ordenado.

Ejemplo para sandbox.localidades:

```sql
SELECT md5(
    string_agg(
        row_to_json(t)::text,
        E'\n'
        ORDER BY id_localidad
    )
)
FROM sandbox.localidades AS t;
```

Ejecutar la misma consulta sobre ambas bases.

La coincidencia de este hash permite comparar
el contenido serializado de esta tabla.

No constituye una verificación completa de
todos los objetos de la base de datos.

## 17. Limpieza posterior

Eliminar la copia temporal del backup dentro
del contenedor después de verificar la restauración:

```powershell
docker compose exec -T postgres rm -f $remotePath
```

La base de recuperación podrá conservarse
para auditoría o eliminarse posteriormente.

Antes de eliminarla, confirmar explícitamente
que no se trata de la base original.

No automatizar la eliminación de bases sin
controles de seguridad.

## 18. Evidencia histórica de recuperación

Fecha: 04/12/2026.

| Indicador | Resultado |
|---|---|
| Backup | denguewatch_20261204_013224_f84c1928.dump |
| Tamaño | 9800 bytes |
| Duración backup | 2,18 segundos |
| Duración restauración SQL | 1,427806 segundos |
| Base restaurada | denguewatch_restore_test |
| Integridad SHA-256 | Verificada |
| Registros originales | 10 |
| Registros restaurados | 10 |
| Comparación de contenido | Coincidente |
| PostGIS | Operativo |
| Esquemas del proyecto | 5 |
| Health Check | HEALTHY |
| Integración | 11 pruebas exitosas |
| E2E | 1 prueba exitosa |

SHA-256 histórico:

```text
44c5920bddaaeb143f6e8fca548c3b462d5f7dc08fb076a9480827d857773b5f
```

El tiempo de restauración SQL no representa
el RTO completo de un incidente.

## 19. Política de frecuencia propuesta

| Entorno | Frecuencia |
|---|---|
| Desarrollo | Antes de cambios relevantes |
| Testing | Según necesidad |
| Producción | Diaria |
| Migraciones críticas | Antes de ejecutar |
| Releases | Antes del despliegue |

Estado: ejecución manual implementada.

La programación automática permanece pendiente.

## 20. Política de retención propuesta

| Tipo | Retención |
|---|---:|
| Diario | 7 copias |
| Semanal | 4 copias |
| Mensual | 3 copias |

La retención deberá ajustarse al volumen de datos,
presupuesto y necesidades de recuperación.

No existe todavía un proceso automático
de eliminación de backups.

## 21. Estrategia 3-2-1

Objetivo futuro:

- Tres copias de la información.
- Dos tipos o ubicaciones de almacenamiento.
- Una copia fuera del entorno principal.

La infraestructura actual utiliza backups locales.

Por lo tanto, todavía no cumple completamente
la estrategia 3-2-1.

## 22. Almacenamiento AWS S3

Diseño previsto:

- Bucket privado.
- Bloqueo de acceso público.
- Cifrado en reposo.
- Permisos IAM mínimos.
- Versionado cuando corresponda.
- Políticas de ciclo de vida.
- Verificación de integridad.
- Registro de operaciones.
- Control de costos.

La instancia EC2 utilizará preferentemente
un IAM Role en lugar de claves AWS estáticas.

Estado: pendiente de implementación.

## 23. Procedimiento ante incidentes

1. Detectar el incidente.
2. Evaluar el impacto.
3. Informar al equipo.
4. Contener el problema.
5. Preservar evidencia.
6. Seleccionar el backup.
7. Verificar integridad.
8. Preparar destino independiente.
9. Restaurar.
10. Validar datos y servicios.
11. Aprobar recuperación.
12. Restablecer acceso.
13. Documentar el incidente.

## 24. Pruebas periódicas

Se propone realizar una restauración de prueba
semanal durante la operación del proyecto.

Validaciones:

- Integridad del archivo.
- Compatibilidad.
- Restauración completa.
- Disponibilidad de PostGIS.
- Esquemas.
- Registros.
- Health Check.
- Pruebas automatizadas.
- Tiempo de recuperación.

## 25. Seguridad

- No publicar backups en Git.
- No almacenar contraseñas en scripts.
- Restringir acceso a los respaldos.
- Utilizar cifrado cuando corresponda.
- No compartir archivos con información sensible.
- Verificar el destino antes de restaurar.
- Rotar credenciales comprometidas.

## 26. Limitaciones actuales

- No existe backup automático programado.
- No existe copia externa AWS validada.
- No existe PITR.
- No existe recuperación automática.
- No existe alta disponibilidad.
- Los roles globales requieren tratamiento separado.
- No se evaluaron grandes volúmenes de datos.
- RPO y RTO son objetivos propuestos.

## 27. Referencias internas

- [Arquitectura](architecture.md)
- [Deployment Guide](deployment-guide.md)
- [Testing Plan](testing-plan.md)
- [Troubleshooting](troubleshooting.md)

## 28. Control de versiones

| Versión | Fecha | Descripción |
|---|---|---|
| 1.0 | 04/12/2026 | Backup lógico y recuperación local |

---

DengueWatch NEA — Equipo 8

Bootcamp Data + Cloud — Devlights, 2026.
