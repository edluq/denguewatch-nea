# DengueWatch NEA — Security & DevSecOps

## 1. Objetivo

Establecer controles de seguridad reproducibles para el desarrollo, mantenimiento y futuro despliegue de la plataforma DengueWatch NEA.

## 2. Alcance

- Código fuente Python.
- Dependencias directas y transitivas.
- Imágenes Docker.
- Credenciales y secretos.
- Infraestructura PostgreSQL/PostGIS.
- Integración continua.
- Backup y recuperación.
- Gestión de riesgos y vulnerabilidades.

## 3. Herramientas de seguridad

| Herramienta | Versión | Clasificación |
|---|---|---|
| Bandit | 1.9.4 | SAST |
| pip-audit | 2.10.1 | SCA |
| Gitleaks | 8.30.1 | Secret Scanning |
| Trivy | 0.77.0 | Container Scanning |
| GitHub Actions | Servicio administrado | CI |

## 4. Controles implementados

- Exclusión de credenciales, backups y reportes sensibles mediante `.gitignore`.
- Uso de `.env.example` como plantilla sin credenciales reales.
- Publicación de PostgreSQL y pgAdmin exclusivamente mediante IPv4 loopback.
- Red Docker independiente.
- Validación de identificadores utilizados en comandos externos.
- Ejecución de subprocess sin shell.
- Directorios temporales únicos para backups.
- Validación SHA-256 de archivos de respaldo.
- Restauración lógica en ambientes independientes.
- Conservación de volúmenes originales para rollback.
- Separación de entornos Python de desarrollo y seguridad.
- Automatización de controles mediante workflows de GitHub Actions, pendiente de validación remota.

## 5. Resultados de auditoría

Fecha de referencia: 5 de diciembre de 2026.

| Control | Resultado observado |
|---|---|
| Bandit | 0 hallazgos reportados |
| Líneas analizadas por Bandit | 1.113 |
| Excepciones de Bandit | 6 |
| pip-audit, auditoría previa | 0 vulnerabilidades conocidas |
| Gitleaks, auditoría previa | 0 secretos detectados |
| Pytest | 51 pruebas aprobadas |
| Cobertura de src | 100% |

Las excepciones de Bandit corresponden al uso controlado de subprocess en scripts operativos. Deben revisarse cuando se modifique su implementación.

Los resultados representan el estado observado durante las auditorías y no garantizan la ausencia absoluta de vulnerabilidades.

## 6. Actualización de imágenes

| Componente | Anterior | Actual |
|---|---|---|
| PostgreSQL | 16.9 | 16.15 |
| PostGIS | 3.5.2 | 3.6.4 |
| pgAdmin | 9.0 | 9.19.0 |

La actualización se realizó mediante restauración lógica sobre nuevos volúmenes, preservando los anteriores como mecanismo de rollback.

## 7. Comparación de vulnerabilidades

| Severidad | Original | Candidata |
|---|---:|---:|
| Critical | 41 | 6 |
| High | 502 | 244 |
| Medium | 712 | 372 |
| Low | 668 | 423 |
| Unknown | 80 | 88 |
| Total | 2.003 | 1.133 |

Reducción observada de hallazgos: 43,43%.

Reducción observada de hallazgos críticos: 85,37%.

Los resultados corresponden a los escaneos realizados durante la selección de imágenes. Los recuentos pueden variar según la fecha y versión de la base de vulnerabilidades.

## 8. Riesgos residuales

| Riesgo | Estado | Tratamiento requerido |
|---|---|---|
| Cinco hallazgos críticos con corrección reportada | Abierto | Actualización o mitigación |
| Un hallazgo crítico sin corrección reportada | Abierto | Evaluación de exposición y mitigación |
| Hallazgos de severidad alta | Abierto | Priorización y remediación |
| Uso de superusuario PostgreSQL por la aplicación | Abierto | Separación de roles |
| Autenticación local trust dentro del contenedor | Abierto | Revisar y endurecer autenticación |
| Backups almacenados localmente | Parcial | Incorporar almacenamiento externo seguro |
| Automatización de retención de backups | Pendiente | Implementar política de retención |
| Referencias de GitHub Actions mediante etiquetas | Parcial | Evaluar fijación mediante SHA |

La utilización de las imágenes actualizadas se propone exclusivamente para desarrollo local. La aceptación temporal de riesgos requiere aprobación del equipo.

No existe aprobación de seguridad para producción.

## 9. Política de integración continua

Bandit, pip-audit y Gitleaks deberán finalizar sin hallazgos bloqueantes.

Trivy deberá generar reportes de todas las imágenes utilizadas por Docker Compose. Los hallazgos de contenedores tendrán carácter informativo en desarrollo mientras se evalúan los riesgos residuales.

Los errores de ejecución de los escáneres deberán provocar el fallo del workflow.

La aprobación de producción requerirá un control independiente de vulnerabilidades y riesgos pendientes.

Los reportes se conservarán durante 14 días en GitHub Actions.

## 10. Requisitos previos al despliegue AWS

- Implementar roles de mínimo privilegio para administración, ETL, dbt y dashboard.
- Revisar pg_hba.conf y los mecanismos de autenticación.
- Resolver o mitigar vulnerabilidades críticas.
- Evaluar vulnerabilidades altas según exposición.
- Restringir Security Groups.
- Evitar exposición pública de PostgreSQL y pgAdmin.
- Configurar HTTPS para el dashboard.
- Utilizar IAM Roles y permisos mínimos.
- Mantener S3 privado y cifrado.
- Implementar backups externos y pruebas periódicas de restauración.
- Definir responsables y procedimiento de respuesta a incidentes.

## 11. Estado de aprobación

- Validación funcional local: aprobada.
- Restauración lógica: aprobada.
- Pruebas automatizadas locales: aprobadas.
- Security CI remoto: pendiente.
- Aceptación formal de riesgos: pendiente.
- Seguridad de producción: no aprobada.

Este documento deberá actualizarse cuando cambien las dependencias, imágenes, arquitectura o resultados de auditoría.