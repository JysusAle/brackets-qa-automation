# Instrucciones permanentes para agentes de QA

## Misión y límites

- Continúa la auditoría funcional de Brackets Odoo 19 en el ambiente QA autorizado `mig19_qa_demo`.
- No modifiques el código de la aplicación, no hagas commits funcionales ni despliegues.
- Usa solo datos sintéticos identificados con `QA-RUN`; no consultes ni alteres registros ajenos a la campaña.
- No repitas creaciones de paciente, cita, venta o admisión si los registros del run actual existen. Revisa `HANDOFF.md`, `progress.json` y la UI por los IDs anotados antes de crear cualquier dato.
- No pagues una orden con importe inesperado/cero. No cierres ni alteres sesiones POS compartidas. No timbres CFDI ni envíes mensajes externos; marca los casos correspondientes BLOCKED si no hay sandbox autorizado.

## Secretos y evidencia

- La credencial autorizada vive solo en `.env` local. Cárgala sin imprimir su contenido. Nunca copies credenciales de PDFs, ni escribas contraseñas, cookies, tokens, storage state o sesión autenticada en archivos.
- No imprimas el contenido completo de `.env`; verifica disponibilidad por nombres de variable o booleans.
- Evidencias deben usar datos sintéticos. Evita capturas de registros preexistentes, saldos POS o datos personales/médicos ajenos.
- Guarda capturas/artefactos bajo `evidence/` y asocia el nombre en `results/test_cases.csv`.
- Limita los reintentos de automatización a dos. Distingue fallo de selector/script de defecto funcional.

## Recuperación de campaña

1. Lee `HANDOFF.md`, `TODO.md`, `progress.json` y `results/test_cases.csv`.
2. Consulta el estado de los registros sintéticos ya creados antes de operar.
3. Ejecuta primero tareas independientes del bloqueo del pago cero.
4. Mantén actualizado `progress.json` por cada caso, luego sincroniza CSV, JSON, JUnit y reportes.
5. No marques PASS por ausencia de excepción: verifica estados, importes, relaciones y persistencia.

## Referencias de trabajo

- Requisitos y reglas: `docs/requisitos.md`, `docs/reglas_negocio.md`.
- Fuente técnica (no prueba versión desplegada): `docs/analisis_codigo.md`.
- Suite heredado: 85 casos; `results/test_cases.csv` tiene 86 casos al incluir `AUTO-E2E-READONLY`.
- Progreso y último punto: `progress.json`, `HANDOFF.md`.
- Instrucciones de instalación: `README.md`.
- Aplicación: `utils/generate_report.py` genera HTML y LaTeX desde CSV/progress; compilar el PDF desde `reports/`.

## Reglas de honestidad

- `PASS`, `FAIL`, `BLOCKED` y `NOT_RUN` son estados distintos. No atribuyas a la app un problema de selector o infraestructura.
- Los documentos históricos son requisitos/observaciones con fecha; conserva las contradicciones indicadas en `docs/reglas_negocio.md`.
- El repositorio puede diferir del QA. Presenta cualquier explicación de código como correlación probable hasta confirmar configuración y versión desplegada.
