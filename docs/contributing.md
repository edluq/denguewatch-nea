
# Contributing Guide — DengueWatch NEA

## 1. Propósito

Este documento establece las prácticas de colaboración,
desarrollo, revisión e integración del Equipo 8.

El objetivo es mantener un proyecto consistente,
reproducible, seguro y fácil de mantener.

## 2. Principios de colaboración

- Comunicación frecuente.
- Responsabilidades claramente asignadas.
- Colaboración transversal.
- Cambios pequeños y verificables.
- Revisión de código.
- Documentación actualizada.
- Respeto por las decisiones del equipo.
- Priorización del MVP.

Cada área tendrá un responsable principal.

La asignación de responsabilidades no impide que
otros integrantes colaboren en su implementación.

## 3. Incorporación al proyecto

1. Aceptar la invitación de GitHub.
2. Clonar el repositorio.
3. Consultar README.md.
4. Consultar architecture.md.
5. Consultar requirements.md.
6. Configurar el entorno local.
7. Ejecutar el instalador.
8. Verificar Health Check.
9. Ejecutar las pruebas.
10. Acceder a la rama asignada.
11. Consultar las tareas pendientes.

Consultar deployment-guide.md para la instalación.

La incorporación mediante develop requiere que la
infraestructura haya sido integrada previamente.

## 4. Responsabilidades

| Área | Responsable | Rama |
|---|---|---|
| Cloud y DataOps | Edgar Yamil Luque Acosta | feature/infra-dataops |
| Data Engineering | Gonzalo Alegre | feature/etl-pipelines |
| Analytics Engineering | Adrian Ezequiel Maidana | feature/database-dbt |
| Data Analysis | Tomas Collar | feature/data-analysis |
| BI y GIS | Marcelo Bengochea | feature/dashboard-gis |

Las responsabilidades podrán ajustarse de común acuerdo.

## 5. Gestión de tareas

Las tareas deberán registrarse mediante GitHub Issues.

Cada tarea debería contener:

- Título descriptivo.
- Objetivo.
- Descripción.
- Responsable.
- Prioridad.
- Dependencias.
- Criterios de aceptación.
- Fecha objetivo cuando corresponda.

### Estados propuestos

- Backlog.
- Ready.
- In Progress.
- In Review.
- Blocked.
- Done.

No considerar una tarea terminada únicamente
porque el código funciona en un equipo local.

## 6. Estructura de desarrollo

| Directorio | Responsabilidad |
|---|---|
| src/extract | Extracción |
| src/validation | Validación |
| src/transform | Transformación |
| src/load | Carga y exportación |
| src/utils | Utilidades compartidas |
| database | SQL, migraciones y modelos |
| airflow/dags | Orquestación |
| dbt | Modelos analíticos |
| notebooks | Análisis exploratorio |
| dashboard | Visualización |
| infra | Infraestructura |
| tests | Pruebas automatizadas |
| docs | Documentación |

Los componentes compartidos deberán modificarse
coordinadamente con los responsables correspondientes.

## 7. Convenciones Python

Utilizar como referencia PEP 8.

- Variables y funciones en snake_case.
- Clases en PascalCase.
- Constantes en UPPER_CASE.
- Nombres descriptivos.
- Indentación de cuatro espacios.
- Imports organizados.
- Funciones con responsabilidades específicas.
- Type hints cuando resulten apropiados.
- Docstrings para componentes públicos relevantes.
- Manejo explícito de errores.

Ejemplo:

```python
import pandas as pd


def normalize_locations(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """Normalize location names without modifying input."""
    result = dataframe.copy()
    result["nombre"] = result["nombre"].str.strip()

    return result
```

Evitar rutas absolutas específicas de un equipo.

Utilizar pathlib para gestionar rutas de archivos.

## 8. Convenciones SQL

- Nombres de tablas y columnas en snake_case.
- Utilizar nombres de esquemas explícitos.
- Definir claves primarias.
- Definir restricciones según el modelo.
- Utilizar claves foráneas cuando corresponda.
- Documentar unidades de medida.
- Documentar granularidad.
- Evitar modificaciones destructivas sin revisión.
- Versionar los cambios estructurales.

Ejemplo:

```sql
SELECT
    provincia,
    COUNT(*) AS total_localidades
FROM sandbox.localidades
GROUP BY provincia
ORDER BY provincia;
```

Las consultas dinámicas desde Python deberán
utilizar parámetros en lugar de concatenar
valores externos directamente en SQL.

## 9. Convenciones geoespaciales

- Documentar el sistema de referencia espacial.
- Utilizar EPSG:4326 para coordenadas geográficas
  cuando corresponda.
- Mantener el orden longitud, latitud.
- Validar rangos de coordenadas.
- Utilizar geography o proyecciones métricas
  para distancias en metros.
- Incorporar índices espaciales cuando se justifique.
- Documentar la fuente de geometrías.

## 10. Calidad de datos

Los pipelines deberán considerar:

- Columnas obligatorias.
- Tipos de datos.
- Valores faltantes.
- Duplicados.
- Rangos válidos.
- Unidades de medida.
- Granularidad temporal.
- Granularidad geográfica.
- Integridad referencial.
- Trazabilidad.

No eliminar registros inválidos silenciosamente.

Las decisiones de limpieza deberán documentarse.

No interpretar automáticamente un valor faltante
como cero.

## 11. Logging

Utilizar el módulo logging de Python.

Niveles recomendados:

| Nivel | Propósito |
|---|---|
| DEBUG | Diagnóstico detallado |
| INFO | Eventos normales |
| WARNING | Situaciones recuperables |
| ERROR | Fallos de procesamiento |
| CRITICAL | Fallos graves |

Ejemplo:

```python
import logging

logger = logging.getLogger(__name__)

logger.info("Starting data extraction")
```

No registrar contraseñas, tokens ni información
personal identificable.

## 12. Gestión de dependencias

Las nuevas dependencias deberán:

1. Tener una justificación técnica.
2. Ser compatibles con el entorno correspondiente.
3. Incorporarse al archivo requirements apropiado.
4. Validarse mediante pip check.
5. Probarse antes de integrar los cambios.

Archivos disponibles:

- requirements/base.txt.
- requirements/dev.txt.
- requirements/analytics.txt.
- requirements/cloud.txt.

Airflow y dbt podrán utilizar entornos independientes
para evitar conflictos de dependencias.

No reemplazar automáticamente las dependencias
del proyecto mediante pip freeze.

## 13. Seguridad

Nunca incorporar al repositorio:

- Archivos .env reales.
- Contraseñas.
- Tokens.
- Claves privadas.
- Credenciales AWS.
- Backups.
- Datos sensibles.
- Archivos temporales innecesarios.

Utilizar .env.example para documentar configuración.

Antes de publicar cambios, revisar los archivos
incorporados mediante Git.

Si se publica accidentalmente una credencial,
informar al equipo y revocarla o rotarla.

Eliminar el archivo en un commit posterior no
garantiza que desaparezca del historial.

## 14. Pruebas automatizadas

Las funcionalidades deberán incluir pruebas
cuando corresponda.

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

### Quality Gate

```bash
python -m pytest --cov=src --cov-report=term-missing --cov-fail-under=80
```

Las pruebas de integración requieren PostgreSQL
operativo y datos de laboratorio.

No modificar pruebas únicamente para ocultar
errores de implementación.

## 15. Notebooks

Los notebooks deberán:

- Identificar su objetivo.
- Documentar fuentes de datos.
- Utilizar rutas reproducibles.
- Explicar las transformaciones.
- Documentar resultados.
- Identificar limitaciones.
- Evitar credenciales.
- Evitar archivos de salida excesivamente grandes.

La lógica reutilizable deberá trasladarse a módulos
Python cuando corresponda.

## 16. Documentación

Cada cambio relevante deberá actualizar la
documentación correspondiente.

Ejemplos:

| Cambio | Documento |
|---|---|
| Nueva fuente | data-sources.md |
| Nueva tabla | data-dictionary.md |
| Nueva dependencia | deployment-guide.md |
| Cambio arquitectónico | architecture.md |
| Nuevo requerimiento | requirements.md |
| Nueva prueba | testing-plan.md |

Utilizar UTF-8 y respetar .gitattributes.

## 17. Flujo de contribución

1. Seleccionar una tarea.
2. Confirmar la rama correspondiente.
3. Actualizar referencias remotas.
4. Implementar el cambio.
5. Ejecutar pruebas.
6. Actualizar documentación.
7. Revisar git diff.
8. Crear un commit descriptivo.
9. Publicar la rama.
10. Crear Pull Request.
11. Atender observaciones.
12. Integrar en develop.

Consultar git-workflow.md para los comandos.

## 18. Pull Requests

Cada Pull Request deberá incluir:

- Descripción del cambio.
- Issue asociado, si existe.
- Componentes modificados.
- Pruebas ejecutadas.
- Resultados obtenidos.
- Dependencias nuevas.
- Cambios de configuración.
- Riesgos o limitaciones.

Se recomienda al menos una revisión de otro
integrante antes de integrar cambios relevantes.

No integrar cambios con pruebas fallidas sin
una decisión explícita y documentada del equipo.

## 19. Definition of Done

Una tarea se considera terminada cuando:

- Cumple los criterios de aceptación.
- El código está versionado.
- Las pruebas correspondientes son exitosas.
- No incorpora secretos.
- La documentación está actualizada.
- Los cambios fueron revisados.
- La integración en develop es exitosa.

## 20. Comunicación y bloqueos

Cuando exista un bloqueo, informar:

- Tarea afectada.
- Descripción del problema.
- Acciones realizadas.
- Mensajes de error relevantes.
- Dependencias afectadas.
- Ayuda necesaria.

No compartir credenciales en capturas,
mensajes o registros de errores.

## 21. Consideraciones metodológicas

El proyecto tiene fines educativos y de investigación.

Las conclusiones estadísticas deberán distinguir
asociación de causalidad.

No presentar resultados experimentales como
diagnósticos ni predicciones clínicas validadas.

## 22. Control de versiones

| Versión | Fecha | Descripción |
|---|---|---|
| 1.0 | 04/12/2026 | Guía inicial de colaboración |

---

DengueWatch NEA — Equipo 8

Bootcamp Data + Cloud — Devlights, 2026.
