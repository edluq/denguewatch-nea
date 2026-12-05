
# Git Workflow — DengueWatch NEA

## 1. Propósito

Establecer una estrategia de control de versiones
que facilite el desarrollo paralelo, la revisión
de cambios y la integración del proyecto.

## 2. Repositorio

https://github.com/edluq/denguewatch-nea

Visibilidad: privado.

Plataforma: GitHub.

## 3. Estrategia de ramas

El proyecto utiliza una estrategia GitFlow simplificada.

| Rama | Propósito |
|---|---|
| main | Versiones estables |
| develop | Integración |
| feature/infra-dataops | Infraestructura |
| feature/etl-pipelines | Ingeniería de datos |
| feature/database-dbt | Modelado analítico |
| feature/data-analysis | Análisis |
| feature/dashboard-gis | Visualización |

Las ramas principales no deberán recibir cambios
directos sin seguir el procedimiento de integración.

## 4. Flujo general

```mermaid
flowchart LR
    A[Infra DataOps] --> F[develop]
    B[ETL Pipelines] --> F
    C[Database dbt] --> F
    D[Data Analysis] --> F
    E[Dashboard GIS] --> F
    F --> G[Validación integral]
    G --> H[main]
```

## 5. Configuración inicial

Consultar configuración:

```bash
git config --global user.name
git config --global user.email
```

Si todavía no está configurada:

```bash
git config --global user.name "Nombre Apellido"
git config --global user.email "correo@example.com"
```

Cada integrante deberá utilizar su propia identidad.

## 6. Clonar repositorio

```bash
git clone https://github.com/edluq/denguewatch-nea.git
cd denguewatch-nea
git fetch origin
git branch -a
```

## 7. Acceder a una rama existente

Ejemplo para Data Engineering:

```bash
git switch feature/etl-pipelines
```

Si la rama existe únicamente en el remoto:

```bash
git switch --track origin/feature/etl-pipelines
```

Verificar:

```bash
git branch --show-current
git status
```

## 8. Crear ramas específicas

Para funcionalidades pequeñas se recomienda crear
ramas adicionales desde una base actualizada.

Ejemplo:

```bash
git switch develop
git pull --ff-only origin develop
git switch -c feature/dengue-extraction
```

Otros ejemplos:

- feature/weather-extraction.
- feature/silver-epidemiology.
- feature/dashboard-filters.
- fix/database-timeout.
- docs/update-data-sources.

Las ramas específicas podrán integrarse mediante
Pull Request hacia develop o hacia la rama de área,
según lo acordado para cada tarea.

## 9. Actualización de referencias

```bash
git fetch origin --prune
```

Este comando actualiza las referencias remotas
sin modificar directamente los archivos locales.

Consultar diferencias:

```bash
git log --oneline --graph --decorate --all
```

## 10. Incorporar cambios de develop

Antes de integrar cambios:

```bash
git status
```

El directorio de trabajo debe encontrarse limpio.

Desde la rama de trabajo:

```bash
git fetch origin
git merge origin/develop
```

Resolver conflictos si existen.

Ejecutar las pruebas correspondientes después
de incorporar cambios.

No utilizar rebase sobre ramas compartidas sin
coordinarlo previamente con el equipo.

## 11. Revisar cambios

```bash
git status --short
git diff
git diff --stat
git diff --check
```

Revisar los archivos nuevos individualmente.

git diff no muestra por defecto el contenido
de archivos que todavía no están versionados.

## 12. Staging

Incorporar archivos específicos:

```bash
git add src/extract/extract_locations.py
git add tests/unit/test_validate_locations.py
```

Revisar:

```bash
git diff --cached --stat
git diff --cached
git diff --cached --check
```

Evitar git add . sin revisar previamente
los archivos nuevos y las reglas de exclusión.

## 13. Convención de commits

Formato:

```text
tipo(alcance): descripción
```

Tipos utilizados:

- feat.
- fix.
- docs.
- test.
- refactor.
- chore.
- ci.
- build.
- perf.

Ejemplos:

```bash
git commit -m "feat(etl): add dengue extraction"
git commit -m "fix(db): handle connection timeout"
git commit -m "docs: add deployment guide"
git commit -m "test: validate location pipeline"
```

Los commits deberán representar cambios coherentes.

Evitar mensajes ambiguos como cambios, arreglos
o actualización final.

## 14. Publicar una rama

Para una rama nueva:

```bash
git push -u origin feature/dengue-extraction
```

Para una rama que ya tiene upstream:

```bash
git push
```

Verificar:

```bash
git branch -vv
git status
```

No utilizar force push sobre ramas compartidas.

## 15. Pull Requests

Crear el Pull Request desde GitHub.

Configuración habitual:

- Base: develop.
- Compare: rama de trabajo.

Ejemplo:

```text
base: develop
compare: feature/infra-dataops
```

### Plantilla recomendada

```markdown
## Descripción

Explicar el objetivo del cambio.

## Issue asociado

Indicar la tarea correspondiente.

## Cambios realizados

- Cambio principal.
- Componentes modificados.

## Validaciones

- [ ] Pruebas unitarias.
- [ ] Pruebas de integración.
- [ ] Health Check.
- [ ] Documentación actualizada.
- [ ] Sin credenciales incorporadas.

## Resultados

Registrar resultados relevantes.

## Riesgos y limitaciones

Indicar pendientes o consideraciones.
```

## 16. Revisión de código

El revisor deberá comprobar:

- Cumplimiento del requerimiento.
- Claridad del código.
- Compatibilidad con la arquitectura.
- Manejo de errores.
- Calidad de datos.
- Pruebas.
- Seguridad.
- Documentación.
- Impacto sobre otros componentes.

Los comentarios deberán orientarse a mejorar
la implementación y facilitar la colaboración.

## 17. Integración

Antes de aprobar un Pull Request:

1. Revisar cambios.
2. Verificar conflictos.
3. Ejecutar validaciones.
4. Verificar CI cuando esté disponible.
5. Resolver observaciones.
6. Aprobar la integración.

Se recomienda Squash and Merge para ramas pequeñas
de funcionalidades independientes.

Para ramas de área compartidas y de larga duración,
evaluar Merge Commit para conservar su historial
y facilitar integraciones posteriores.

La estrategia definitiva deberá acordarse con el equipo.

## 18. Resolución de conflictos

Consultar estado:

```bash
git status
```

Abrir los archivos afectados y resolver
las diferencias.

Después:

```bash
git add archivo-resuelto
git commit
```

Ejecutar las pruebas correspondientes.

Si se necesita cancelar una operación merge
todavía en curso:

```bash
git merge --abort
```

No eliminar cambios de otros integrantes
sin comprender su propósito.

## 19. Uso de stash

Guardar temporalmente cambios:

```bash
git stash push -m "work in progress"
```

Incluir archivos nuevos no versionados:

```bash
git stash push -u -m "work in progress"
```

Consultar:

```bash
git stash list
```

Recuperar conservando el stash:

```bash
git stash apply
```

Eliminar el stash únicamente después de verificar
que los cambios fueron recuperados correctamente.

Stash no reemplaza los commits ni los backups.

## 20. Deshacer cambios

Retirar un archivo del staging sin eliminar
sus modificaciones locales:

```bash
git restore --staged archivo
```

Descartar modificaciones locales no staged:

```bash
git restore archivo
```

El segundo comando puede eliminar trabajo
no versionado en commits.

Para revertir un commit ya publicado:

```bash
git revert HASH_DEL_COMMIT
```

No utilizar git reset --hard ni git clean -fd
sin revisar sus consecuencias.

## 21. Protección de ramas

Configuración propuesta, sujeta a las capacidades
del plan GitHub utilizado:

### main

- Pull Request obligatorio.
- Revisión previa.
- Validaciones exitosas.
- Bloqueo de force push.
- Protección contra eliminación.

### develop

- Pull Request obligatorio.
- Revisión de cambios.
- Quality Gate cuando CI esté disponible.
- Bloqueo de force push.

Estas protecciones todavía deben configurarse
y verificarse en GitHub.

Si alguna función no está disponible para el
repositorio privado, mantener los controles
mediante acuerdos operativos del equipo.

## 22. Seguridad antes de publicar

Verificar archivos sensibles:

```bash
git ls-files -- .env
git ls-files -- "*.dump"
git ls-files -- "*.backup"
git ls-files -- "*.pem"
git ls-files -- "*.key"
```

Verificar reglas:

```bash
git check-ignore -v .env
```

La ausencia de archivos sensibles en estas
consultas no garantiza que no existan secretos
dentro del código o del historial.

Revisar también los cambios staged y aplicar
controles adicionales cuando corresponda.

## 23. Releases

Las versiones estables se publicarán desde main.

Convención propuesta:

```text
v0.1.0
v0.2.0
v1.0.0
```

La versión v1.0.0 podrá representar la entrega
final del proyecto cuando cumpla los criterios
de aceptación.

Ejemplo de publicación, únicamente después
de aprobar una versión estable:

```bash
git switch main
git pull --ff-only origin main
git tag -a v1.0.0 -m "DengueWatch NEA final release"
git push origin v1.0.0
```

## 24. Code Freeze

Fecha objetivo: 15/12/2026.

Durante el Code Freeze se priorizarán:

- Corrección de errores.
- Validación integral.
- Seguridad.
- Documentación.
- Estabilidad.
- Preparación de la presentación.

Las nuevas funcionalidades deberán evaluarse
según su impacto sobre la entrega.

## 25. Control de versiones

| Versión | Fecha | Descripción |
|---|---|---|
| 1.0 | 04/12/2026 | Estrategia inicial Git y colaboración |

---

DengueWatch NEA — Equipo 8

Bootcamp Data + Cloud — Devlights, 2026.
