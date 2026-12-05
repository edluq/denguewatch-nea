
# Deployment Guide — DengueWatch NEA

## 1. Información general

| Campo | Valor |
|---|---|
| Proyecto | DengueWatch NEA |
| Equipo | Equipo 8 |
| Versión | 1.0 |
| Fecha | 04/12/2026 |
| Responsable | Technical Lead / Cloud & DataOps |
| Estado | Instalación local validada |

## 2. Propósito

Este documento describe los procedimientos necesarios
para instalar, configurar, ejecutar y mantener la
infraestructura de DengueWatch NEA.

La instalación local fue validada en Windows y Ubuntu
24.04 mediante WSL2.

El despliegue AWS se documentará progresivamente
durante su implementación.

## 3. Prerrequisitos

### Software

- Git.
- Python 3.13.
- Docker Desktop o Docker Engine.
- Docker Compose con soporte para up --wait.
- PowerShell en Windows.
- Bash en Linux.
- Editor de código, preferentemente Visual Studio Code.

### Recursos orientativos

| Recurso | Recomendación inicial |
|---|---|
| CPU | 4 núcleos lógicos |
| RAM | 4 GB disponibles |
| Almacenamiento | 10 GB libres |
| Red | Conexión a Internet |

Estos valores corresponden a la infraestructura base.

Airflow, dbt y el dashboard pueden requerir recursos
adicionales.

## 4. Compatibilidad

| Plataforma | Estado |
|---|---|
| Windows con Docker Desktop | Validado |
| Ubuntu 24.04 mediante WSL2 | Validado |
| Linux nativo | Pendiente |
| macOS | Pendiente |
| AWS EC2 | Pendiente |

## 5. Acceso al repositorio

El repositorio es privado.

Los integrantes deberán aceptar la invitación de
GitHub antes de realizar la clonación.

Repositorio:

https://github.com/edluq/denguewatch-nea

Clonar:

```bash
git clone https://github.com/edluq/denguewatch-nea.git
cd denguewatch-nea
```

Una vez integrada la infraestructura en develop:

```bash
git switch develop
git pull --ff-only origin develop
```

Mientras el Pull Request de infraestructura esté
pendiente, develop puede no contener los instaladores
ni los componentes necesarios.

## 6. Verificación de prerrequisitos

### Windows

```powershell
git --version
py -3.13 --version
docker --version
docker info
docker compose version
```

### Linux

```bash
git --version
python3.13 --version
docker --version
docker info
docker compose version
```

Docker Engine debe encontrarse operativo.

La disponibilidad del comando docker no garantiza
que el motor de contenedores esté iniciado.

## 7. Configuración del entorno

El archivo .env.example contiene la plantilla de
configuración del proyecto.

No contiene credenciales de producción.

### Windows

```powershell
if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
}

code .env
```

### Linux

```bash
if [ ! -f .env ]; then
    cp .env.example .env
fi

chmod 600 .env
```

Editar las contraseñas antes de ejecutar el instalador.

### Variables principales

| Variable | Propósito |
|---|---|
| POSTGRES_DB | Nombre de base de datos |
| POSTGRES_USER | Usuario PostgreSQL |
| POSTGRES_PASSWORD | Contraseña PostgreSQL |
| POSTGRES_HOST | Host de conexión |
| POSTGRES_PORT | Puerto publicado |
| PGADMIN_DEFAULT_EMAIL | Usuario de pgAdmin |
| PGADMIN_DEFAULT_PASSWORD | Contraseña de pgAdmin |
| PGADMIN_PORT | Puerto web de pgAdmin |
| APP_ENV | Tipo de entorno |
| TZ | Zona horaria |

Consultar .env.example para conocer la configuración
completa y vigente.

Nunca publicar el archivo .env.

No utilizar contraseñas de ejemplo en entornos reales.

## 8. Instalación automatizada Windows

Desde la raíz del repositorio:

```powershell
.\scripts\setup_dev.ps1
```

Si PowerShell bloquea la ejecución del script,
revisar la política de ejecución:

```powershell
Get-ExecutionPolicy -List
```

Si la política de la organización lo permite:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Activar el entorno virtual:

```powershell
.\.venv\Scripts\Activate.ps1
```

Verificar:

```powershell
python --version
python -m pip check
```

### Instalación sin pruebas

```powershell
.\scripts\setup_dev.ps1 -SkipTests
```

Esta opción permite una instalación más rápida,
pero no reemplaza la validación completa.

## 9. Instalación automatizada Linux

Desde la raíz del repositorio:

```bash
chmod +x scripts/setup_dev.sh
bash scripts/setup_dev.sh
```

Activar el entorno virtual:

```bash
source .venv/bin/activate
```

Verificar:

```bash
python --version
python -m pip check
```

### Instalación sin pruebas

```bash
bash scripts/setup_dev.sh --skip-tests
```

## 10. Consideraciones WSL2

Windows y Linux utilizan entornos virtuales diferentes.

No reutilizar el directorio .venv de Windows desde
Ubuntu ni viceversa.

Se recomienda mantener una copia independiente del
repositorio dentro del sistema de archivos Linux.

Ejemplo:

```text
/home/usuario/projects/denguewatch-nea
```

Desde Windows, el proyecto puede encontrarse en:

```text
D:\Proyecto-DengueWatch
```

Desde Ubuntu, esa unidad se encuentra bajo:

```text
/mnt/d/Proyecto-DengueWatch
```

Para ejecutar Docker desde Ubuntu mediante Docker
Desktop, habilitar la integración WSL correspondiente.

## 11. Instalación manual

Este procedimiento permite diagnosticar problemas
sin depender del instalador automatizado.

### Crear entorno virtual en Windows

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Crear entorno virtual en Linux

```bash
python3.13 -m venv .venv
source .venv/bin/activate
```

### Instalar dependencias

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
```

### Verificar entorno

```bash
python -m scripts.verify_environment
```

Resultado esperado:

```text
ENVIRONMENT STATUS: READY
```

### Validar Docker Compose

```bash
docker compose config --quiet
```

### Levantar servicios

```bash
docker compose up -d --wait --wait-timeout 180
docker compose ps
```

### Aplicar migraciones y seed

```bash
python -m scripts.seed_database
```

Resultado esperado:

```text
SEED STATUS: SUCCESS
```

### Ejecutar Health Check

```bash
python -m scripts.test_db_connection
```

Resultado esperado:

```text
STATUS: HEALTHY
```

### Ejecutar pruebas

```bash
python -m pytest --cov=src --cov-report=term-missing --cov-fail-under=80
```

La cantidad histórica de pruebas de la infraestructura
base es de 51.

Este número aumentará durante el desarrollo.

## 12. Servicios locales

| Servicio | Dirección | Puerto |
|---|---|---|
| PostgreSQL | 127.0.0.1 | 5433 |
| pgAdmin | 127.0.0.1 | 5050 |

Los puertos indicados corresponden a los valores
predeterminados del proyecto.

Acceso web:

http://localhost:5050

### Registrar PostgreSQL en pgAdmin

| Campo | Valor |
|---|---|
| Name | DengueWatch NEA |
| Host | postgres |
| Port | 5432 |
| Maintenance database | Valor de POSTGRES_DB |
| Username | Valor de POSTGRES_USER |
| Password | Valor de POSTGRES_PASSWORD |

pgAdmin utiliza el nombre interno del servicio Docker.

Las aplicaciones ejecutadas desde el host utilizan
el puerto publicado configurado en .env.

## 13. Validación de base de datos

Desde la herramienta Query Tool de pgAdmin:

```sql
SELECT current_database(), current_user;

SELECT version();

SELECT PostGIS_Full_Version();

SELECT schema_name
FROM information_schema.schemata
WHERE schema_name IN (
    'bronze',
    'silver',
    'gold',
    'audit',
    'sandbox'
)
ORDER BY schema_name;
```

Validar localidades de demostración:

```sql
SELECT provincia, COUNT(*) AS total
FROM sandbox.localidades
GROUP BY provincia
ORDER BY provincia;
```

Resultado esperado:

| Provincia | Total |
|---|---:|
| Chaco | 5 |
| Corrientes | 5 |

## 14. Ejecutar pipeline de demostración

```bash
python -m scripts.run_locations_pipeline
```

Archivos esperados:

```text
data/sandbox/localidades_demo.csv
data/sandbox/localidades_demo.parquet
```

El pipeline utiliza datos de laboratorio y no
información epidemiológica real.

## 15. Operación diaria

### Iniciar servicios

```bash
docker compose up -d --wait --wait-timeout 180
```

### Consultar estado

```bash
docker compose ps
```

### Consultar logs

```bash
docker compose logs --tail=100 postgres
docker compose logs --tail=100 pgadmin
```

### Consultar consumo de recursos

```bash
docker stats --no-stream
```

### Detener servicios

```bash
docker compose stop
```

### Reiniciar PostgreSQL

```bash
docker compose restart postgres
```

Ejecutar nuevamente el Health Check después
de reiniciar el servicio.

## 16. Persistencia y protección de datos

PostgreSQL y pgAdmin utilizan volúmenes Docker.

Los datos se conservan al detener los contenedores.

El comando siguiente elimina contenedores y redes,
pero conserva normalmente los volúmenes nombrados:

```bash
docker compose down
```

No ejecutar docker compose down -v sobre entornos
con información que deba conservarse.

La opción -v elimina volúmenes asociados al proyecto.

## 17. Backup

Ejecutar:

```bash
python -m scripts.backup_database
```

Directorios:

```text
backups/postgres/
backups/metadata/
```

Los backups y sus metadatos privados no deben
incorporarse al repositorio.

Consultar backup-recovery.md para conocer los
procedimientos de restauración.

## 18. Actualización del entorno

Antes de actualizar:

```bash
git status
```

Guardar o versionar los cambios propios antes
de incorporar modificaciones del equipo.

Actualizar develop:

```bash
git switch develop
git pull --ff-only origin develop
```

Volver a ejecutar el instalador correspondiente.

Si se modificaron dependencias:

```bash
python -m pip install -r requirements.txt
python -m pip check
```

Ejecutar Health Check y pruebas después de actualizar.

## 19. Entornos independientes

Para ejecutar una segunda instalación en el mismo
equipo deberán utilizarse:

- Directorios independientes.
- Entornos virtuales independientes.
- Nombre de proyecto Compose diferente.
- Puertos publicados diferentes.
- Credenciales independientes.
- Volúmenes independientes.

Ejemplo de configuración de laboratorio:

| Parámetro | Principal | Laboratorio |
|---|---|---|
| Proyecto Compose | denguewatch-nea | denguewatch-test |
| PostgreSQL | 5433 | 5434 |
| pgAdmin | 5050 | 5051 |
| Base de datos | denguewatch | denguewatch_test |

Verificar el nombre efectivo del proyecto Compose
antes de iniciar o eliminar recursos.

## 20. Despliegue AWS — Planificado

### Arquitectura propuesta

- Instancia EC2.
- Almacenamiento persistente EBS.
- Docker Compose.
- PostgreSQL y PostGIS.
- Apache Airflow.
- dbt Core.
- Streamlit.
- Nginx como reverse proxy.
- AWS S3 privado.
- IAM Role.
- Security Groups.
- Dominio y certificado TLS.

### Etapas previstas

1. Definir región y presupuesto.
2. Configurar alertas de costos.
3. Crear permisos IAM.
4. Configurar almacenamiento S3.
5. Crear instancia EC2.
6. Configurar Security Groups.
7. Instalar Docker y dependencias.
8. Obtener una versión estable del repositorio.
9. Configurar variables de producción.
10. Desplegar servicios.
11. Ejecutar migraciones de producción.
12. Configurar dominio y HTTPS.
13. Validar conectividad y seguridad.
14. Verificar backups.
15. Documentar operación y recuperación.

El instalador de desarrollo no debe utilizarse
directamente como instalador de producción.

El seed de laboratorio no debe ejecutarse
en producción.

La configuración definitiva se documentará después
de validar la infraestructura AWS.

## 21. Checklist de aceptación

- [ ] Acceso al repositorio.
- [ ] Git disponible.
- [ ] Python 3.13 disponible.
- [ ] Docker Engine operativo.
- [ ] Variables de entorno configuradas.
- [ ] Dependencias instaladas.
- [ ] Docker Compose válido.
- [ ] PostgreSQL operativo.
- [ ] pgAdmin operativo.
- [ ] PostGIS habilitado.
- [ ] Migraciones aplicadas.
- [ ] Seed de laboratorio ejecutado.
- [ ] Health Check exitoso.
- [ ] Pipeline de demostración exitoso.
- [ ] Pruebas automatizadas exitosas.
- [ ] Cobertura mínima alcanzada.
- [ ] Credenciales excluidas de Git.

## 22. Troubleshooting

Consultar:

- troubleshooting.md.
- backup-recovery.md.
- testing-plan.md.
- architecture.md.

## 23. Control de versiones

| Versión | Fecha | Descripción |
|---|---|---|
| 1.0 | 04/12/2026 | Instalación local y planificación Cloud |

---

DengueWatch NEA — Equipo 8

Bootcamp Data + Cloud — Devlights, 2026.
