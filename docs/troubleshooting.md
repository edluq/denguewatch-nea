
# Troubleshooting Guide — DengueWatch NEA

## 1. Información general

| Campo | Valor |
|---|---|
| Proyecto | DengueWatch NEA |
| Equipo | Equipo 8 |
| Versión | 1.0 |
| Fecha | 04/12/2026 |
| Responsable | Cloud & DataOps |
| Tipo | Knowledge Base |

## 2. Propósito

Centralizar procedimientos de diagnóstico
y resolución de problemas técnicos.

El objetivo es reducir tiempos de resolución,
facilitar la incorporación de integrantes
y conservar conocimiento operativo.

## 3. Metodología

1. Identificar el síntoma.
2. Determinar el componente afectado.
3. Recolectar evidencia.
4. Formular hipótesis.
5. Verificar posibles causas.
6. Aplicar una corrección controlada.
7. Validar el resultado.
8. Documentar la solución.

Evitar modificar múltiples componentes
simultáneamente sin identificar su impacto.

## 4. Diagnóstico inicial

Desde la raíz del repositorio:

```bash
git status
git branch --show-current
python --version
python -m pip check
docker info
docker compose version
docker compose ps
python -m scripts.verify_environment
python -m scripts.test_db_connection
```

No compartir resultados que contengan secretos.

## 5. DW-001 — Docker Engine no disponible

### Síntomas

- Cannot connect to the Docker daemon.
- Errores de named pipe.
- Docker CLI disponible pero Engine inaccesible.

### Diagnóstico

```bash
docker version
docker info
docker context ls
```

### Resolución

- Verificar que Docker Desktop esté iniciado.
- Esperar la inicialización del Engine.
- Revisar el contexto activo.
- Revisar integración WSL2.
- Reiniciar Docker Desktop si corresponde.

### Validación

```bash
docker info
docker compose ps
```

## 6. DW-002 — Docker no disponible en WSL

### Síntoma

```text
docker: command not found
```

### Diagnóstico

Desde PowerShell:

```powershell
wsl --status
wsl -l -v
```

Desde Ubuntu:

```bash
command -v docker
docker version
```

### Resolución

Si se utiliza Docker Desktop:

1. Abrir Settings.
2. Verificar el motor basado en WSL2.
3. Acceder a Resources / WSL Integration.
4. Habilitar la distribución correspondiente.
5. Aplicar los cambios.
6. Reiniciar la terminal Ubuntu.

No instalar otro Docker Engine sin evaluar
la arquitectura existente.

## 7. DW-003 — Conflicto de puertos

### Síntomas

- Port is already allocated.
- Address already in use.
- Error al iniciar un contenedor.

### Diagnóstico Windows

```powershell
Get-NetTCPConnection -LocalPort 5433 `
    -ErrorAction SilentlyContinue

Get-NetTCPConnection -LocalPort 5050 `
    -ErrorAction SilentlyContinue

docker ps
```

### Diagnóstico Linux

```bash
ss -ltnp
docker ps
```

### Resolución

Identificar el proceso o contenedor que
utiliza el puerto.

Modificar POSTGRES_PORT o PGADMIN_PORT
si es necesario.

No detener servicios ajenos al proyecto
sin conocer su función.

### Validación

```bash
docker compose config --quiet
docker compose up -d --wait --wait-timeout 180
docker compose ps
```

## 8. DW-004 — PostgreSQL no disponible

### Síntomas

- Connection refused.
- Connection timeout.
- Health Check fallido.

### Diagnóstico

```bash
docker compose ps
docker compose logs --tail=100 postgres
```

Desde PowerShell:

```powershell
Test-NetConnection 127.0.0.1 -Port 5433
```

Verificar PostgreSQL internamente:

```bash
docker compose exec -T postgres pg_isready
```

### Resolución

```bash
docker compose up -d --wait --wait-timeout 180
```

### Validación

```bash
python -m scripts.test_db_connection
```

Resultado esperado:

```text
STATUS: HEALTHY
```

## 9. DW-005 — Error de autenticación PostgreSQL

### Síntoma

```text
password authentication failed
```

### Posibles causas

- Contraseña incorrecta.
- Usuario incorrecto.
- Base incorrecta.
- Variables de entorno desactualizadas.
- Volumen inicializado con credenciales anteriores.

### Resolución

Verificar la configuración local de .env.

No compartir su contenido.

Las variables POSTGRES_USER y POSTGRES_PASSWORD
de la imagen inicializan la base cuando el
directorio de datos está vacío.

Cambiar estas variables no modifica automáticamente
los usuarios y contraseñas de una base existente.

Si es necesario, realizar una modificación
controlada de credenciales mediante PostgreSQL.

No eliminar volúmenes para solucionar
un problema de autenticación.

## 10. DW-006 — pgAdmin no conecta a PostgreSQL

### Síntoma

Error de conexión al registrar el servidor.

### Configuración esperada

| Parámetro | Valor |
|---|---|
| Host interno | postgres |
| Puerto interno | 5432 |
| Base | Valor POSTGRES_DB |
| Usuario | Valor POSTGRES_USER |

pgAdmin se ejecuta dentro de la red Docker.

localhost desde el contenedor pgAdmin apunta
al propio contenedor, no a PostgreSQL.

Las aplicaciones ejecutadas en el host utilizan
localhost o 127.0.0.1 y el puerto publicado 5433.

## 11. DW-007 — PostGIS no disponible

### Síntoma

```text
function postgis_full_version() does not exist
```

### Diagnóstico

```sql
SELECT current_database();

SELECT extname, extversion
FROM pg_extension
WHERE extname = 'postgis';
```

### Resolución

Verificar que se utiliza la imagen PostGIS
definida en Docker Compose.

Si corresponde y se dispone de permisos:

```sql
CREATE EXTENSION IF NOT EXISTS postgis;
```

### Validación

```sql
SELECT PostGIS_Full_Version();
```

## 12. DW-008 — Esquemas faltantes

### Diagnóstico

```sql
SELECT schema_name
FROM information_schema.schemata
ORDER BY schema_name;
```

Esquemas esperados:

- bronze.
- silver.
- gold.
- audit.
- sandbox, para laboratorio.

### Posible causa

Los scripts docker-entrypoint-initdb.d se ejecutan
durante la inicialización de un directorio
de datos vacío.

No se vuelven a ejecutar automáticamente
cada vez que se inicia el contenedor.

### Resolución

Revisar los scripts de inicialización
y aplicar las migraciones correspondientes.

No eliminar el volumen existente.

## 13. DW-009 — Tabla sandbox.localidades inexistente

### Síntoma

```text
relation "sandbox.localidades" does not exist
```

### Resolución

En desarrollo o testing:

```bash
python -m scripts.seed_database
```

### Validación

```sql
SELECT provincia, COUNT(*)
FROM sandbox.localidades
GROUP BY provincia;
```

Resultado esperado: diez registros.

El seed no debe ejecutarse en producción.

## 14. DW-010 — Módulos Python faltantes

### Síntoma

```text
ModuleNotFoundError: No module named 'pandas'
```

### Diagnóstico

```bash
python --version
python -m pip --version
python -m pip check
```

### Resolución Windows

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Resolución Linux

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### Validación

```bash
python -c "import pandas; print(pandas.__version__)"
```

## 15. DW-011 — Versión Python incompatible

### Diagnóstico Windows

```powershell
py -0p
python --version
```

### Diagnóstico Linux

```bash
command -v python3.13
python3.13 --version
```

El proyecto utiliza Python 3.13.

No modificar el Python del sistema operativo
para satisfacer los requerimientos del proyecto.

Utilizar un entorno virtual independiente.

## 16. DW-012 — Entorno virtual incompatible

### Síntomas

- Ejecutable Python inexistente.
- Error al activar el entorno virtual.
- Entorno Windows utilizado desde Linux.

### Causa

Los entornos virtuales contienen ejecutables
y rutas dependientes del sistema operativo.

### Resolución

Mantener copias independientes del repositorio
para Windows y Linux.

Crear un entorno virtual compatible mediante
el instalador correspondiente.

No versionar el directorio .venv.

## 17. DW-013 — PowerShell bloquea scripts

### Síntoma

```text
PSSecurityException
```

### Diagnóstico

```powershell
Get-ExecutionPolicy -List
```

### Resolución

Si las políticas de la organización lo permiten:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Revisar el contenido del script antes de ejecutarlo.

No deshabilitar globalmente las políticas
de seguridad del sistema.

## 18. DW-014 — Problemas CRLF y LF

### Síntomas

- Avisos de Git sobre CRLF y LF.
- Errores de Bash relacionados con caracteres CR.
- Scripts shell que no ejecutan correctamente.

### Diagnóstico

```bash
git ls-files --eol
git diff --check
```

### Resolución

Respetar .gitattributes.

Configuración del proyecto:

- Bash: LF.
- Python: LF.
- SQL: LF.
- Markdown: LF.
- YAML: LF.
- PowerShell: CRLF.

En VS Code seleccionar el tipo de salto de línea
correspondiente y guardar el archivo.

Un aviso de normalización de Git no implica
necesariamente un error de ejecución.

## 19. DW-015 — Rutas Windows y Linux

### Windows PowerShell

```powershell
Set-Location D:\Proyecto-DengueWatch
Get-Location
```

### Ubuntu WSL2

```bash
cd /mnt/d/Proyecto-DengueWatch
pwd
```

El símbolo ~ representa el directorio personal
del usuario dentro del sistema correspondiente.

Una ruta de Ubuntu no se interpreta automáticamente
como una ruta válida de PowerShell.

Para acceder al entorno Linux:

```powershell
wsl -d Ubuntu-24.04
```

Para salir de Ubuntu:

```bash
exit
```

## 20. DW-016 — Markdown ejecutado en PowerShell

### Síntomas

- CommandNotFoundException.
- MissingExpressionAfterOperator.
- EmptyPipeElement.
- UnexpectedToken.

### Causa

Se pegó contenido Markdown directamente
en la terminal.

### Resolución

Abrir el archivo:

```powershell
code .\docs\contributing.md
```

Pegar el contenido dentro del editor de VS Code.

Guardar mediante Ctrl + S.

Si se ejecutaron accidentalmente comandos
incluidos en el documento, revisar:

```bash
git status
git diff
docker compose ps
python -m scripts.verify_environment
python -m scripts.test_db_connection
python -m pytest
```

No asumir que todos los comandos accidentales
fueron rechazados.

## 21. DW-017 — Validador Markdown recibe null

### Síntoma

```text
El valor no puede ser nulo.
Nombre del parámetro: input
```

### Causa

Get-Content -Raw puede devolver null
al leer un archivo vacío.

### Resolución

```powershell
if ($document.Length -eq 0) {
    continue
}

$content = [string](Get-Content `
    -LiteralPath $document.FullName `
    -Raw -Encoding UTF8 -ErrorAction Stop)
```

Los archivos vacíos deben contabilizarse
como documentación pendiente.

No interpretar una validación con excepciones
como una comprobación exitosa.

## 22. DW-018 — Pytest falla

### Diagnóstico

```bash
python -m pytest -x -vv --tb=long
```

### Ejecutar por categoría

```bash
python -m pytest -m unit
python -m pytest -m integration
python -m pytest -m e2e
```

### Posibles causas

- Dependencias faltantes.
- PostgreSQL detenido.
- Datos de laboratorio inexistentes.
- Cambios en el esquema.
- Regresión de código.
- Configuración incorrecta.

Resolver la causa antes de modificar
las expectativas de las pruebas.

## 23. DW-019 — Quality Gate no alcanzado

### Síntoma

Cobertura inferior al 80%.

### Diagnóstico

```bash
python -m pytest --cov=src --cov-report=term-missing
```

### Resolución

- Identificar sentencias sin cubrir.
- Agregar escenarios relevantes.
- Evaluar casos de error.
- Revisar condiciones límite.
- Ejecutar nuevamente las pruebas.

No excluir módulos únicamente para
incrementar artificialmente la cobertura.

## 24. DW-020 — Conexiones lentas

### Síntoma

Health Check y pruebas de integración
tardan varios segundos por conexión.

### Diagnóstico Windows

```powershell
Resolve-DnsName localhost

Measure-Command {
    python -m scripts.test_db_connection
}
```

Comparar con una configuración temporal:

```powershell
$previousHost = $env:POSTGRES_HOST

try {
    $env:POSTGRES_HOST = "127.0.0.1"

    Measure-Command {
        python -m scripts.test_db_connection
    }
}
finally {
    if ($null -eq $previousHost) {
        Remove-Item Env:POSTGRES_HOST `
            -ErrorAction SilentlyContinue
    }
    else {
        $env:POSTGRES_HOST = $previousHost
    }
}
```

### Hipótesis

- Resolución IPv4/IPv6.
- Sobrecarga Docker Desktop.
- Latencia del entorno virtualizado.
- Recursos insuficientes.

La causa exacta todavía no fue confirmada.

No considerar comparaciones aisladas entre
Windows y WSL como benchmarks controlados.

## 25. DW-021 — Error de backup

### Diagnóstico

```bash
docker compose ps
docker compose logs --tail=100 postgres
python -m scripts.backup_database
```

Verificar:

- Conectividad.
- Credenciales.
- Permisos.
- Espacio disponible.
- Directorio de salida.
- Disponibilidad de pg_dump.
- Compatibilidad de herramientas.

No considerar válido un backup incompleto.

## 26. DW-022 — SHA-256 no coincide

### Impacto

El archivo puede haber sido modificado,
corrompido o asociado a metadatos incorrectos.

### Resolución

- Verificar nombre del archivo.
- Verificar metadatos asociados.
- Recalcular SHA-256.
- Preservar evidencia.
- Seleccionar otra copia válida.

No restaurar sobre producción un backup
cuya integridad no fue verificada.

## 27. DW-023 — Error durante restauración

### Posibles causas

- Backup dañado.
- Extensiones no disponibles.
- Roles inexistentes.
- Permisos insuficientes.
- Base de destino no vacía.
- Incompatibilidad de versiones.

### Resolución

Revisar la salida de pg_restore.

Utilizar una base de destino independiente.

Verificar compatibilidad de PostgreSQL y PostGIS.

Consultar backup-recovery.md.

## 28. DW-024 — Problemas al cambiar de rama

### Diagnóstico

```bash
git status
git branch -vv
git diff
```

Los cambios sin commit pueden trasladarse
a otra rama si Git permite el cambio.

### Resolución

Guardar el trabajo mediante un commit
en la rama correspondiente o utilizar stash.

```bash
git stash push -u -m "temporary work"
```

No utilizar git reset --hard para solucionar
un problema de ramas sin revisar los cambios.

## 29. DW-025 — Error al clonar repositorio

### Posibles causas

- URL incorrecta.
- Repositorio privado.
- Invitación pendiente.
- Autenticación incorrecta.
- Problemas de conectividad.

### Diagnóstico

```bash
git remote -v
git remote get-url origin
```

Repositorio del proyecto:

```text
https://github.com/edluq/denguewatch-nea.git
```

Verificar permisos antes de clonar.

No utilizar literalmente placeholders como
URL_DEL_REPOSITORIO.

## 30. DW-026 — Recursos insuficientes

### Síntomas

- Contenedores detenidos inesperadamente.
- Procesos finalizados.
- Lentitud general.
- Errores de memoria.

### Diagnóstico

```bash
docker stats --no-stream
docker system df
docker compose ps
```

Desde Linux:

```bash
free -h
df -h
```

Revisar los recursos asignados a Docker Desktop.

Airflow y otros componentes futuros pueden
requerir memoria adicional.

No ejecutar docker system prune indiscriminadamente.

## 31. Recolección de evidencia

Registrar:

- Fecha y hora.
- Componente afectado.
- Entorno.
- Rama Git.
- Versión.
- Mensaje de error.
- Comandos ejecutados.
- Logs relevantes.
- Resultado esperado.
- Resultado obtenido.

Ocultar credenciales, tokens y datos sensibles.

## 32. Clasificación de incidentes

| Severidad | Descripción |
|---|---|
| P1 | Servicio crítico indisponible o pérdida de datos |
| P2 | Funcionalidad importante afectada |
| P3 | Problema con alternativa disponible |
| P4 | Consulta o mejora menor |

La clasificación deberá adaptarse al impacto
real sobre el proyecto.

## 33. Acciones que deben evitarse

No ejecutar sin evaluar consecuencias:

- docker compose down -v.
- docker volume prune.
- docker system prune -a.
- git reset --hard.
- git clean -fd.
- DROP DATABASE.
- DROP SCHEMA CASCADE.
- Eliminación manual de backups.

Antes de operaciones destructivas:

- Identificar el entorno.
- Verificar recursos afectados.
- Generar backup cuando corresponda.
- Obtener aprobación del responsable.
- Definir procedimiento de recuperación.

## 34. Escalamiento

Escalar al responsable correspondiente cuando:

- Exista riesgo de pérdida de datos.
- Se detecten credenciales comprometidas.
- La recuperación falle.
- Existan conflictos arquitectónicos.
- Un incidente bloquee a otros integrantes.
- Se afecte un entorno compartido.

## 35. Incidentes Cloud futuros

Se incorporarán procedimientos para:

- Conectividad EC2.
- Security Groups.
- Permisos IAM.
- Acceso S3.
- Certificados TLS.
- DNS.
- Nginx.
- Airflow.
- dbt.
- Dashboard.
- Costos y capacidad.

Estos componentes todavía requieren
implementación y validación.

## 36. Referencias internas

- [Deployment Guide](deployment-guide.md)
- [Testing Plan](testing-plan.md)
- [Backup y recuperación](backup-recovery.md)
- [Git Workflow](git-workflow.md)
- [Arquitectura](architecture.md)

## 37. Control de versiones

| Versión | Fecha | Descripción |
|---|---|---|
| 1.0 | 04/12/2026 | Base inicial de conocimiento técnico |

---

DengueWatch NEA — Equipo 8

Bootcamp Data + Cloud — Devlights, 2026.
