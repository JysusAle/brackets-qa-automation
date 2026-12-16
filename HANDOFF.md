# HANDOFF — Campaña QA Brackets Odoo 19

Último corte: 16 de diciembre de 2026 (UTC de Playwright; zona local America/Mexico_City). La campaña sigue abierta.

## 1. Objetivo

Auditar funcionalmente procesos de negocio, integraciones y permisos en Odoo QA; documentar trazabilidad, resultados reales, defectos y evidencias. El foco es paciente → cita → venta/pago → admisión → médico/atención → solicitudes/inventario → firmas/aprobaciones → finalización y flujos independientes de POS, compras, facturación, monedero, asistencia y roles.

## 2. Ambiente

- URL: `https://qamxbrackets.asimov.com.mx/web/login?redirect=%2Fodoo%3Fdb%3Dmig19_qa_demo`
- Base: `mig19_qa_demo`
- Usuario: `admin`
- Contraseña: configurada en `.env` local; no se incluye aquí ni en archivos versionables.
- Autenticación real completada con Playwright MCP. No se exportaron cookies ni storage state.

## 3. Fuentes analizadas

- `Documentacion.pdf`: 93 páginas, texto y revisión visual completa.
- `Flujo de reunion de seguimiento.pdf`: 47 páginas, texto y revisión visual completa.
- Se revisaron capturas, observaciones y flujos de las 140 páginas renderizadas. Se omitieron credenciales/PII históricas de cualquier dato de prueba.
- Módulos y reglas extraídos se detallan en `docs/requisitos.md`, `docs/reglas_negocio.md`, `docs/analisis_codigo.md`, `docs/inventario_qa.md` y `docs/matriz_trazabilidad.csv`.
- El código local es solo referencia; no se verificó hash/versión frente al servidor QA.

## 4. Reglas/contradicciones relevantes

- Reserva libre → cita confirmada; en una ejecución observada produjo venta y admisión ligadas al mismo paciente/sucursal.
- En el repositorio, confirmación de cita crea admisión en `Registrado`; el cómputo de pago mueve a `En Espera` cuando las líneas están pagadas, y Turnero filtra admisiones `En Espera`.
- En QA la línea del tratamiento estaba en $0.00 MXN y la cotización quedó no pagada. No se alteró precio ni se intentó pagar. Si debía ser gratis y si una orden cero debe avanzar son criterios pendientes; no es defecto confirmado.
- Citas con fechas pasadas: el manual exige rechazo; reuniones históricas reportan que se permitía. No inventar el esperado del despliegue.
- Firma de paciente/medico/coordinador, insumos facturables/no facturables y estados históricos tentativos se separan en `docs/reglas_negocio.md`.
- CFDI/PAC y Chat-Tonic requieren sandbox verificado. No timbrar ni enviar mensajes reales.

## 5. Estado de suite (85 casos heredados + 1 caso adicional)

- 2 `PASS`: `PAC`, `HIS`.
- 6 `BLOCKED`: `CIT`, `ADM`, `TUR`, `POS`, `CAJ`, `E2E-01`.
- 78 `NOT_RUN`: los 77 pendientes del suite heredado más `AUTO-E2E-READONLY`, añadido para verificar relaciones existentes sin mutar.
- 0 `FAIL`; 0 defectos de aplicación confirmados.
- Diseño de trazabilidad: 36/36 requisitos asociados. Casos intentados: 8/86 (9.3%). PASS/intentados: 2/8 (25%). Cobertura/stabilidad del sistema todavía insuficiente.

## 6. Pruebas reales realizadas

### PAC — paciente sintético

`QA-RUN-20261216-P01 Sintetico` se creó y se reabrió luego desde la lista/página del paciente, tras navegar por otros módulos. Tiene `Es paciente`, ID 658685, HC17, correo de dominio reservado `.invalid` y teléfono sintético. Resultado `PASS` para registro/persistencia.

### CIT + integración parcial

- Desde Crear un turno médico se escogió `Chilpancingo`, `Diagnóstico Ortodoncia`, 17/12/2026 10:00–10:15.
- Reserva confirmada; detalle indicó paciente sintético, sucursal `2. MXB Chilpancingo`, tratamiento y estado `Registrado` tras confirmar.
- En la página del paciente se observaron 1 venta y 1 reunión; en la admisión, 1 solicitud. No se detectó duplicación en las relaciones visibles de este paciente.
- Una orden vinculada `S542021` (ID 543018) quedó en `Cotización`, línea `Diagnostico Ortodoncia`, cantidad 1, precio/total $0.00 MXN.
- Una admisión vinculada ID 1664819 quedó `Registrado`, `No Pagada`, sin médico, sucursal y tratamiento correctos.
- `CIT`/`E2E-01`: `BLOCKED` para el resto del flujo por la venta con importe cero. No pagar, alterar tarifa ni duplicar pedido.

### ADM / TUR

- Admisión leída en UI. Estados `Terminado`, `En Atención`, `En Espera`, `Registrado` estaban deshabilitados en estado no pagado.
- Abrir Turnero devolvió `Operación no válida: No hay pacientes en espera de atención en el turnero.`. Esto coincide con la admisión `Registrado/No Pagada`; no es defecto confirmado.
- `ADM` y `TUR` están bloqueados en el avance del proceso.

### HIS

- Generado un PDF de historia clínica sintética desde la admisión. Verificado texto con nombre sintético y HC17.
- `HIS` `PASS` para generación/identidad básica. Notas/adjuntos ordenados no probados.

### POS / CAJ

- Se observó el tablero POS en modo lectura. Había sesiones previas de distintas sucursales, varias abiertas/con ventas; ninguna identificada como aislada de la campaña.
- No se abrió, vendió, pagó ni cerró caja compartida. `POS` y `CAJ` `BLOCKED`. No capturar saldos de sesiones ajenas.

### Exploración de módulos sin transacciones

- Se abrió Inventario (resumen de almacenes/sucursales con operaciones preexistentes) y Compras (lista con registros previos); no se mutó nada.
- El caso de compras y las suites de inventario siguen `NOT_RUN`, pues no se ejecutaron procesos sobre datos sintéticos.

## 7. Errores/incidentes

- No hay bug funcional confirmado.
- Playwright tuvo timeout al clicar una celda de turno porque el pie de un diálogo Odoo interceptó el click; no se clasificó como bug. La cita se pudo reservar usando el flujo interactivo real.
- Tras generar el PDF y navegación rápida, el indicador global `Cargando` permaneció visible un tiempo; abrir directamente Turnero llevó al mensaje legítimo de cola vacía. No se observaron errores de consola JS (`0` errores; ~194 warnings en la sesión).
- Pytest no arrancó por falta del módulo (`No module named pytest`). `pip install -r requirements.txt` falló por DNS restringido. No se afirma ejecución de la prueba Python.

## 8. Registros sintéticos creados

| Tipo | Identificador | Detalle |
|---|---|---|
| Paciente | ID 658685, HC17 | `QA-RUN-20261216-P01 Sintetico` |
| Cita/turno | ID de evento no capturado | 17/12/2026 10:00–10:15, Chilpancingo; treatment Diagnóstico Ortodoncia; estado Registrado |
| Venta/cotización | `S542021`, ID 543018 | Una línea, qty 1, $0.00 MXN, Cotización |
| Admisión | ID 1664819 | Registrado, No Pagada, sin médico |
| Historia clínica PDF | `evidence/Historia-clinica-QA-RUN-20261216-P01.pdf` | PDF descargado, 5 páginas |

No crear otros registros con esos mismos datos. La siguiente sesión debe reabrirlos por ID y continuar sin duplicarlos.

## 9. Último paso ejecutado

Se regeneraron `reports/results.html`, `reports/reporte_qa.tex` y `reports/reporte_qa.pdf` desde los resultados del corte. La compilación LaTeX pasó y el PDF incluye seis capturas/resultados visuales, estadísticas, módulos y hallazgos. Se visualizó el PDF y la tabla de resultados.

Se cerró el navegador autenticado al terminar el checkpoint. No se guardó cookie ni storage state; la siguiente sesión debe autenticarse de nuevo usando el `.env` local.

## 10. Siguiente acción exacta

1. En la otra computadora, clona/abre el workspace y lee `AGENTS.md`, este archivo y `TODO.md`.
2. Copia `.env` de forma segura (no a Git ni al chat) o configura las cuatro variables QA autorizadas en el entorno local. No imprimas los valores.
3. Instala requirements/Chromium cuando haya acceso a PyPI; revisa `pytest_attempt.log` para el intento previo. Los IDs de la campaña actual ya están en variables locales opcionales `QA_PATIENT_ID`, `QA_SALE_ORDER_ID`, `QA_ADMISSION_ID`.
4. Primero ejecuta la prueba automatizada de solo lectura `tests/test_e2e_observed_run.py` contra estos IDs para verificar que siguen relacionados. No recrea ni paga registros.
5. En UI QA, inspecciona de forma solo lectura el producto `Diagnostico Ortodoncia` y la lista de precios aplicable en sucursal 2. Documenta precio/base/unidad e historial disponible; no cambies configuración. Resuelve si el cero era tarifario o catálogo antes de reanudar cualquier tramo pagable.
6. Continúa casos independientes con datos sintéticos nuevos y prefijo/run ID nuevo. Mantén secuencial cualquier prueba que comparta recursos.

## 11. Selectores/recorridos reconocidos

- Login: label `Correo electrónico`, `Contraseña`; botón `Iniciar sesión`.
- Lanzador de aplicaciones: `getByTitle('Menú de Inicio')`; apps visibles Pacientes, Atención médica, Punto de venta, Inventario, Compras, Facturación, Aprobaciones, Asistencias.
- Pacientes: botón `Nuevo`; `Crear un turno médico`; formulario con label `Tratamientos`.
- Buscar paciente por nombre (la búsqueda normal no ofreció nombre): botón `Buscar…` → `Filtro personalizado...` → `.o_model_field_selector_value` → botón `Nombre` → operador `contiene` → `.o_tree_editor_condition input` → botón `Búsqueda`; `Escape` cierra sugerencias.
- Selección de slot: sucursal/tipo en modalidad de turno; botón `Buscar horario de turno`; matriz por fecha/recurso; unidad libre `title=Click to create turn`; formulario del turno combobox `Tratamientos`; opción `Diagnóstico Ortodoncia`; botón `Guardar`.
- Evento: click sobre texto de paciente; panel `Turno` con botón `Confirmar turno`. Después del click queda `Registrado`.
- Relación paciente: smart buttons accesibles `1 Ventas`, `1 Reuniones`; venta abrible por fila `S542021`.
- Atención: app `Atención médica` → `Admisiones`, `Turnero`. La lista muestra una fila paciente QA. `Historia Clínica` → botón `Generar informe`.
- Turnero sin cola: mensaje/modal con `Cerrar`.
- POS no operado; solo se observó el tablero con sesiones compartidas. No usar el botón `Abrir caja registradora` ni `Seguir vendiendo` sin sesión aislada.

Los IDs de refs como `f3e...` caducan al navegar; usa nombres/roles/textos/IDs de registro persistentes.

## 12. Infraestructura y dependencias

`requirements.txt` especifica pytest, playwright, plugins HTML/JSON/pytest-playwright. La estación anterior no pudo descargar paquetes por DNS restringido. El `.venv` local no debe copiarse. La campaña manual Playwright MCP sí alcanzó QA y ejecutó las pruebas reales descritas.

## 13. Evidencias

- Capturas: `evidence/screenshots/PAC-001-patient-persisted-20261216.png`, `CIT-001-confirmed-20261216.png`, `CIT-001-patient-relations-20261216.png`, `E2E-01-sale-order-zero-20261216.png`, `E2E-01-admission-list-20261216.png`, `ADM-001-registered-unpaid-20261216.png`, `TUR-001-no-waiting-admissions-20261216.png`, `HIS-001-report-first-page-1.png`.
- PDF clínico sintético: `evidence/Historia-clinica-QA-RUN-20261216-P01.pdf`.
- Reporte: `reports/results.html`, `reports/reporte_qa.tex`, `reports/reporte_qa.pdf`.
- Casos/bugs/consolidado: `results/test_cases.csv`, `results/bugs.csv`, `results/results.json`, `results/junit.xml`.
- `progress.json` conserva estado caso por caso.
- No hay trazas de falla funcional; los timeouts de selector fueron incidentes de automatización. No hay cookies ni storage state guardados.

## 14. Recuperación sin duplicados

Reabrir primero IDs 658685, 543018, 1664819. Verificar que el paciente aún tenga 1 venta y 1 reunión. Mantener la orden cero impaga; no crear venta o cita sustitutiva hasta investigar la tarifa y definir si se conserva este run. Cualquier flujo independiente que necesite paciente debe crear uno nuevo con `QA-RUN-<nuevo identificador>`. No borrar registros ni editar el catálogo global para “limpiar” el escenario.
