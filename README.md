# Campaña QA Brackets Odoo 19

Suite funcional de solo QA para `mig19_qa_demo`. No modifica código de la aplicación. La credencial vive en `.env`, excluido por `.gitignore`; no se deben reutilizar usuarios o contraseñas históricos contenidos en documentos.

## Requisitos

Python 3.11+, Pytest, Playwright Python, Chromium y los plugins indicados en `requirements.txt`. La sesión manual se ejecutó con Playwright MCP. En esta estación, la instalación de los paquetes falló por DNS restringido y Pytest no pudo recolectar pruebas; por ello, los resultados manuales y los resultados de pytest se reportan por separado.

## Configuración y ejecución

```bash
cd qa_brackets
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
cp .env.example .env  # en una estación nueva; completar localmente y no versionar
set -a
. ./.env
set +a
pytest tests/ -v --maxfail=0 \
  --screenshot=only-on-failure \
  --tracing=retain-on-failure \
  --output=evidence/playwright \
  --json-report --json-report-file=results/results.json \
  --junitxml=results/junit.xml \
  --html=reports/results.html --self-contained-html
```

Si `.env` ya existe, no lo sobrescribas. No compartas su contenido ni guardes una sesión/cookie de navegador.

La prueba `test_e2e_observed_run.py` es una comprobación de solo lectura del recorrido sintético observado. Usa los IDs locales `QA_PATIENT_ID`, `QA_SALE_ORDER_ID` y `QA_ADMISSION_ID`, que están en el `.env` de esta ejecución y vacíos en `.env.example`. Al cambiar de base o de run, actualiza esos IDs. No intenta pagar la cotización de cero pesos.

## Evidencia manual actual

- Paciente sintético `QA-RUN-20261216-P01` creado y persistido (PAC: PASS).
- Reserva del 17/12/2026, 10:00–10:15, Chilpancingo, confirmada. Se encontró una venta y una admisión ligadas al mismo paciente.
- La venta `S542021` tiene una línea de tratamiento por $0.00 y permanece como cotización; la admisión `1664819` figura Registrado/No Pagada. No se ejecutó pago y el Turnero indicó que no hay pacientes en espera. El tramo E2E queda bloqueado por el importe nulo.
- Se generó y revisó el PDF de historia clínica del paciente sintético.
- Las sesiones POS visibles eran preexistentes y compartidas. No se abrió, modificó ni cerró ninguna.

## Resultados y archivos

- `docs/`: requisitos, reglas, análisis del repositorio, inventario y trazabilidad.
- `results/test_cases.csv`: 85 casos heredados más 1 verificación automatizada de solo lectura; estados y evidencias por caso.
- `results/results.json` y `results/junit.xml`: consolidación actual de la campaña; incluyen ejecuciones manuales. Los casos bloqueados se expresan como skipped en JUnit.
- `evidence/`: capturas, registros y PDF sintético generado.
- `reports/`: reporte HTML y reporte LaTeX/PDF; regenerar después de completar nuevas suites.
- `progress.json`: estado persistente de ejecución.

Para reconstruir informes desde los CSV/progreso: ejecutar `python utils/generate_report.py`; después compilar `reports/reporte_qa.tex` con `pdflatex -interaction=nonstopmode reporte_qa.tex` dos veces desde `reports/`.

No se declara la campaña aprobada: los flujos de pago, atención, inventario, firmas y cierre permanecen pendientes o bloqueados. La disponibilidad de selectores en pantalla no cuenta como éxito funcional.

### Ejecutor secuencial de campaña

Desde este directorio y con las dependencias del entorno virtual instaladas:

```bash
.venv/bin/python run_campaign.py --pending --headed --slow-mo 300 --continue-on-failure
```

El ejecutor usa Chromium local visible y las credenciales de `.env` o del
entorno. Guarda cada intento en `progress.json` bajo `campaign_runner` y
actualiza los reportes al acabar la suite. El CSV conserva el resultado integral
de cada caso. Un intento de verificación parcial no lo cambia a PASS.

La suite registrada verifica aspectos de ADM-02 y FIR-03 sobre la admisión
sintética 1664819. El ejecutor enumera los casos pendientes sin automatización en
`campaign_runner.unimplemented_pending`. Al reiniciar repite las verificaciones
de lectura sin volver a firmar ni crear registros.

### Selección y recuperación de la campaña

- `.venv/bin/python run_campaign.py --list` muestra la matriz por suite. Un asterisco indica que hay una función registrada.
- `.venv/bin/python run_campaign.py --pending --headed --slow-mo 100 --continue-on-failure` recorre los casos abiertos con función registrada.
- `--all` incluye casos con resultado concluyente. `--suite compras` y `--case COM` acotan la selección.
- `--resume` retoma la cola guardada en progress.json, incluido el caso interrumpido. Los flujos con escrituras deben reconciliar sus registros antes de repetirlas.
- `--report` genera los informes al finalizar. Sin esta opción solo se guardan resultados, capturas y progreso.
- El código de salida es 1 ante FAIL o ERROR y 2 si faltan implementaciones en la selección. Los casos sin implementación conservan su estado funcional.
