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

- 3 `PASS`: `PAC`, `HIS`, `PAC-02`.
- 83 `BLOCKED`: prerrequisitos QA documentados; no son fallos funcionales.
- 0 `NOT_RUN`.
- 0 `FAIL`; 0 defectos de aplicación confirmados.
- Diseño de trazabilidad: 36/36 requisitos asociados. Los 86 casos tienen disposición: 86/86; PASS/disp. 3/86. La mayoría está bloqueada por aislamiento, importe cero, sandbox o cuentas QA.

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


## 15. Primer intento local — 16/12/2026 12:57

- Dependencias instaladas en `.venv`; `.env` presente e ignorado por Git. Credenciales leídas sin imprimir valores.
- Playwright Python configurado para Chromium headed local (`headless=False`, `slow_mo=300`) y navegador persistente durante la suite. Sesión gráfica local verificada (`DISPLAY=:0`, `WAYLAND_DISPLAY=wayland-0`).
- Se intentó `AUTO-E2E-READONLY` tres veces con los IDs existentes 658685 / 543018 / 1664819. Las tres cargas no mostraron el login; Cloudflare mostró HTTP 502 y el locator de correo agotó 30 s. No se consultaron ni mutaron datos. El caso está `BLOCKED`, no `FAIL`.
- Evidencia visual de host 502: `evidence/screenshots/AUTO-E2E-READONLY-blocked-auth-20261216.png`. No hay nuevos registros sintéticos.
- Totales de esta actualización: 9 intentados, 2 PASS, 7 BLOCKED, 0 FAIL funcionales, 77 NOT_RUN. El navegador cerró al acabar la suite.
- Próximo paso: cuando QA responda, reanudar con `AUTO-E2E-READONLY` usando IDs existentes; después seguir casos independientes.


## 16. Reanudación desde la raíz QA

- Se abrió `https://qamxbrackets.asimov.com.mx/` en Chromium headed local (`DISPLAY=:0`, `slow_mo=300`). La raíz puede presentar la página pública; la autenticación QA se confirmó por `/web/login?db=mig19_qa_demo` con `.env`, sin imprimir credenciales. Evitar el database manager deshabilitado.
- Verificación de solo lectura del run existente: paciente 658685 con 1 venta y 1 reunión; venta S542021 enlazada, tratamiento `Diagnostico Ortodoncia`, total $0.00. La etapa actual visible indica `Orden de venta`, distinta del estado Cotización anotado en el corte anterior.
- Admisión 1664819 muestra paciente, tratamiento y estado `Registrado`; el formulario no expone el campo `No Pagada`. No se pagó, editó ni creó ningún registro. El caso `AUTO-E2E-READONLY` queda `BLOCKED` parcial hasta confirmar pago/estado en una vista accesible y conciliar la etapa de venta.
- Evidencias locales: `evidence/screenshots/ENV-007-authenticated-launcher-20261216.png`, `evidence/screenshots/AUTO-E2E-READONLY-root-reload-20261216.png`, `evidence/screenshots/AUTO-E2E-READONLY-login-20261216.png`, `evidence/screenshots/AUTO-E2E-READONLY-patient-20261216.png`, `evidence/screenshots/AUTO-E2E-READONLY-sale-20261216.png`, `evidence/screenshots/AUTO-E2E-READONLY-retry-error-20261216.png`.
- Totales permanecen 9 intentados, 2 PASS, 7 BLOCKED, 0 FAIL funcionales y 77 NOT_RUN. El navegador cerró al terminar la inspección.
- El test `tests/test_e2e_observed_run.py` ahora parte de la raíz QA. El HTML/PDF se regeneraron desde resultados actuales; el PDF se imprimió desde HTML con Chromium porque no hay compilador LaTeX instalado. Continuar luego con la lista correcta de admisiones y casos independientes; no crear duplicados ni efectuar pagos.

- Investigación P0 adicional: en `Ventas > Productos`, la búsqueda exacta `Diagnostico Ortodoncia` en Ventas > Productos devolvió cero filas. Un intento posterior en Inventario no llegó a la aplicación porque la raíz no mostró formulario de login ni menú. No se abrió ni modificó producto; revisar el menú correcto de Inventario/Tratamientos cuando la sesión esté disponible.

- Desde el lanzador autenticado se abrió Inventario. La búsqueda del producto exacto `Diagnostico Ortodoncia` no encontró una coincidencia única; no se abrió ni cambió ningún registro.

- Reanudación posterior: con DB explícita, acceso autenticado confirmado. Atención médica > Admisiones abrió `action-796`, pero la búsqueda por el paciente sintético devolvió cero filas. Inventario > Productos y Atención médica > Catálogos > Tratamientos también dieron cero coincidencias exactas de Ortodoncia. No se abrieron ni modificaron registros; búsquedas inconclusas, sin cambiar el conteo de casos.

- HIS-02: se intentó generar el reporte con notas para admisión sintética 1664819; el acceso directo devolvió al lanzador en dos intentos. Se registró BLOCKED, sin modificar el expediente.

- PAC-02 PASS: se creó/reabrió `QA-RUN-20261216-P02 Sintetico` (ID 658689, HC24); flag Es paciente persiste; Razón social y Nombre de empresa ausentes; vínculo de compañía vacío. Evidencia `evidence/screenshots/PAC-02-persisted-detail-20261216.png`.


## 17. Reanudación headed — 16/12/2026

- Se autenticó en `mig19_qa_demo` mediante la URL con DB explícita y Chromium visible local (`headless=False`, `slow_mo=300`). Las pantallas lentas esperaron 12–18 s. Se dejó cada ventana abierta al menos 12–15 s tras guardar o verificar.
- `ODO` / `ODO-02`: P02 (ID 658689, HC24) no tenía registros previos. Se seleccionó `Adulto`; persistió al recargar y se abrió la vista Inicial/New. Se intentó una marca sintética en diente 18; tras Guardar y recargar, el diente quedó sin marca y General History mostró `No records`. Resultado BLOCKED, no defecto confirmado. Evidencias: `evidence/screenshots/ODO-02-adult-type-reloaded-20261216.png`, `ODO-02-new-editor-20261216.png`, `ODO-02-saved-20261216.png`, `ODO-02-persisted-after-reload-20261216.png`.
- `RES-01`: se abrió Crear turno médico desde P02. Buscar `Diagnóstico` en Tipo de turno ofreció solo `Crear “Diagnóstico”` y `Crear y editar`; no se creó tipo global ni cita. Resultado BLOCKED. Evidencias: `evidence/screenshots/RES-01-slot-form-extended-20261216.png`, `RES-01-type-search-diagnostico-20261216.png`.
- Totales: 14/86 intentados, 3 PASS, 11 BLOCKED, 0 FAIL funcionales y 72 NOT_RUN. No hubo pagos, cambios de catálogo, mensajes externos ni mutaciones de POS.
- Próxima acción: ejecutar casos independientes con recursos QA existentes; mantener bloques de pago cero, POS compartido, CFDI/mensajería y odontograma hasta aclarar controles. CSV, JSON, JUnit y reportes se sincronizaron.


## 18. Flujos de asistencia y disponibilidad del host — 16/12/2026

- Se comprobó en Empleados que no había registros con el token nuevo `QA-RUN-20261216-ASI-01`; se creó una ficha sintética mínima y se guardó. No se configuró email/teléfono ni se seleccionó “Es personal médico”. Evidencia `evidence/screenshots/ASI-02-employee-saved-20261216.png`.
- Al volver a verificar empleado y abrir Asistencias, Cloudflare mostró HTTP 502 (evidencia `evidence/screenshots/ASI-02-host-502-retry-20261216.png`). No se creó entrada/salida ni se duplicó el empleado. `ASI` y `ASI-02` quedaron BLOCKED por infraestructura, no por defecto funcional.
- Totales actualizados: 16/86 intentados, 3 PASS, 13 BLOCKED, 0 FAIL funcionales y 70 NOT_RUN.
- Al recuperar el host, reabrir la ficha por el token `QA-RUN-20261216-ASI-01` y seguir el caso de asistencia con ese mismo empleado.


## 22. Cierre de prerrequisitos para los casos restantes — 16/12/2026

- Se revisaron los 57 casos NOT_RUN del corte anterior. 55 quedaron BLOCKED en prerrequisito (sin ejecutar la acción funcional): catálogos/globales y tipo de turno sin aislamiento; orden cero y admisión no pagada; sesiones POS compartidas; ubicaciones sin QA-RUN; sandbox CFDI/mensajería ausente; usuarios de rol no proporcionados. No se cuentan como errores funcionales.
- `REG` y `REG-02` siguen NOT_RUN para definir una reproducción histórica concreta sin alterar datos compartidos.
- Totales actuales: 71/86 con disposición: 3 PASS, 68 BLOCKED, 0 FAIL, 15 NOT_RUN.
- No se creó pago, cita, admisión, movimiento de stock, compra, factura, mensaje externo ni usuario de seguridad para forzar un caso.


## 23. Inventario y casos restantes — 16/12/2026

- En Inventario > Configuración > Ubicaciones, QA-RUN-20261216 devolvió cero filas. No se hicieron traslados, recepciones, salidas, compras ni cambios de reglas. Captura filtrada: `evidence/screenshots/INV-04-qa-location-search-20261216.png`.
- Se clasificaron 12 casos de inventario/compras como BLOCKED por no tener ubicación QA aislada, falta de admisión apta o ausencia de perfiles autorizados.
- En ASI, el filtro extendido del empleado QA no devolvió fila y Asistencias no mostró registro. Nuevo precargó Administrator y se cerró sin guardar. No recrear `QA-RUN-20261216-ASI-01`. ASI-03 queda bloqueado sin muestra facial sintética aprobada.
- Totales: 84/86 con disposición, 3 PASS, 81 BLOCKED, 0 FAIL y 2 NOT_RUN. Los bloqueos son de prerrequisito, no fallos funcionales.


## 24. Disposición final de REG y REG-02 — 16/12/2026

- Los dos casos agrupan varias observaciones históricas; no hay un fixture único. Sus subcasos mantienen estados propios. Se marcaron BLOCKED porque faltan catálogo/turno/stock aislados, POS y roles autorizados, y algunas expectativas de ratings/visibilidad siguen tentativas.
- La suite queda con disposición para los 86 casos: 3 PASS, 83 BLOCKED, 0 FAIL, 0 NOT_RUN. Los BLOCKED indican que no puede ejecutarse con seguridad en los recursos actuales; no prueban fallo ni aprobación.
- No se pagó la orden cero, se tocó stock/POS compartido ni se enviaron/timbraron integraciones.

## Reanudación clínica

- La admisión sintética 1664819 se reabrió Pagada y En Espera. Turnero mostró que no hay pacientes en espera para la sesión actual. Pendiente comprobar elegibilidad por médico y centro.
- Abrió Historia Clínica con Notas para 1664819. Tras pulsar Generar informe, el diálogo siguió en Cargando y no se verificó PDF ni orden de adjuntos.

- ASG: La admisión 1664819 está Pagada y En Espera. Re-Asignar con un médico seleccionado y causa vacía marcó la causa como obligatoria. Se canceló el asistente. Falta verificar guardado con causa e historial. Evidencia: evidence/screenshots/ASG-cause-required.png

- HIS-02: Segundo intento en admisión 1664819: Generar informe desde Historia Clínica con Notas siguió en Cargando tras 16 segundos. PDF y orden de adjuntos sin verificar. Evidencia: evidence/screenshots/HIS-02-second-observation.png

- HIS-02 → FAIL tras espera extendida. En el segundo intento, tras la espera extendida, Odoo mostró «Ocurrió un error» al generar Historia Clínica con Notas para la admisión 1664819. No se verificó PDF. Causa pendiente de diagnóstico. Evidencia: evidence/screenshots/HIS-02-extended-observation.png.

- ASG: Se guardó la reasignación con causa QA en la admisión 1664819. Al recargar, figuró Pagada y En Atención. Pendiente confirmar médico y causa en historial: el menú oculto y la pestaña tienen el mismo texto. No repetir guardado. Evidencia: evidence/screenshots/ASG-full-retry.png.

- ADM: La admisión 1664819 persistió En Atención al reabrirla. Falta comprobar toda la transición por el flujo de atención. Evidencia: evidence/screenshots/ADM-rerun-active.png

- ASG-02: La causa QA de la reasignación apareció en Historial de cambios de personal tras reabrir la admisión 1664819. Falta verificar actor y médico antes/después. Evidencia: evidence/screenshots/ASG-02-rerun-active.png

- EXP: Abrió el formulario Solicitud expresa desde la admisión En Atención. Falta guardar y conciliar tratamiento, importe y cancelación. Evidencia: evidence/screenshots/EXP-rerun-active.png

- FIR-03: Abrió el formulario Firma del coordinador. Falta completar firma y verificar decisión, actor y persistencia. Evidencia: evidence/screenshots/FIR-03-rerun-active.png

- Verificación de ASG y ASG-02: Asignación inicial guardada y verificada tras reabrir 1664819. El historial registra fecha, admisión, sucursal, médico nuevo, causa QA y actor. HC17 y Chilpancingo se mantienen y la ficha está En Atención. El médico anterior está vacío. Pendiente verificar una sustitución entre dos médicos con la atención ya iniciada. Evidencia: evidence/screenshots/ASG-history-validation.png.

- EXP: Desde admisión sintética 1664819 En Atención se creó SA1198039 (1199043). Persistió Completado con Diagnóstico Ortodoncia, cantidad 1 y referencia S1197801. Corregir → De acuerdo mostró Cancelado. Pendiente reabrir solicitud y conciliar cantidades, importe y reversión en S1197801.

- EXP PASS. SA1198039 (1199043) persistió Cancelado tras reabrir. La orden S542021 (543018) enlazada desde la admisión sintética registra cantidad 1→2 al crear y 2→1 al corregir, con cantidad facturada 1 y total final MXN 0.00, igual al inicial para este tratamiento gratuito. S1197801 figura como Sol. rel. y no devolvió coincidencia exacta en Ventas sin Mis cotizaciones.

- FIR-03 PASS. Firmas de coordinador, paciente y médico, decisión Aprobado, valoración de cuatro estrellas y PDF verificados después de reabrir 1664819. Evidencia: evidence/screenshots/FIR-03-runner.png; evidence/FIR-03-resumen-atencion.pdf.

## Lote de atención

FIR y FIR-02 verificados con el mismo evento de FIR-03. Admisión 1664819 terminada. Siguiente caso EXP-02, comprobar reversión del tratamiento y después preparar EXP-03 con tarifa positiva en otra admisión sintética. ADM-02 requiere comparar roles. FIN y APR-03 conservan comprobaciones pendientes.
