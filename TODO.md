# Pendientes de QA

## P0 — recuperar y aclarar el bloqueo crítico

1. Completar la vista de solo lectura de admisión para el caso AUTO-E2E-READONLY con IDs 658685, 543018 y 1664819. La raíz y login ya responden; conciliar estado de pago y etapa actual de S542021. Dependencias en `.venv`.
2. Buscar en el menú correcto de Inventario/Tratamientos el producto `Diagnostico Ortodoncia` y su precio/lista por sucursal. La búsqueda exacta en Ventas > Productos devolvió cero filas; no modificar tarifa.
3. Resolver el criterio: ¿un tratamiento con precio cero debe mover admisión a `En Espera`? Hasta responderlo, dejar pago, turnero y atención en BLOCKED; no registrar un pago cero.
4. Si se confirma una tarifa válida y hay caja de pruebas aislada, continuar el E2E con una nueva operación sintética documentada, no duplicar la actual.

## P1 — flujos de negocio independientes

5. Caracterizar REG y REG-02; los demás casos se clasificaron según prerrequisitos documentados desde `results/test_cases.csv`: catálogos en modo lectura, médicos, solicitudes, abastecimiento, reglas de reaprovisionamiento, facturación de pruebas, monedero y asistencia.
6. Obtener evidencia de una caja/sesión POS formalmente aislada; mientras tanto no abrir, vender ni cerrar las sesiones visibles compartidas.
7. Ejecutar pruebas de cancelación/reagendamiento, fechas pasadas/fuera de horario y ausencias usando registros QA sintéticos nuevos y con estados previos documentados.
8. Probar roles/aislamiento solo con usuarios de QA aprovisionados/autorizados; no usar credenciales antiguas de los PDFs.

## P2 — automatización y cierre

9. Implementar/validar suites por flujo conforme se confirmen selectores y reglas; probar Python/pytest en entorno con dependencias instalables.
10. Mantener `progress.json`, CSV, JUnit y HTML/PDF sincronizados tras cada grupo de casos.
11. Mantener defectos agrupados; solo abrir bug si el resultado contradice un criterio confirmado y se reproduce en QA.
12. Al concluir los 85 casos heredados y el adicional `AUTO-E2E-READONLY` (86 en total), o documentar razón definitiva de no ejecución, volver a generar `reports/results.html`, `reports/reporte_qa.tex` y `reports/reporte_qa.pdf`.

## No hacer

- No re-crear el paciente QA de este handoff.
- No editar precios/catálogos para forzar el E2E.
- No cerrar cajas compartidas, enviar mensajes externos o timbrar CFDI.


## Estado de la última reanudación

- 14/86 casos intentados: 3 PASS, 11 BLOCKED, 0 FAIL funcionales, 72 NOT_RUN.
- ODO/ODO-02: Adulto persiste en P02; la marca intentada no aparece tras guardar/recargar. Revisar permisos/control del odontograma antes de reintentar.
- RES-01: el selector solo ofrece crear el tipo “Diagnóstico”; no se creó catálogo ni cita.
- Evidencia nueva en `evidence/screenshots/ODO-02-*` y `RES-01-*`. HTML/PDF/JUnit/JSON deben mantenerse sincronizados en siguientes cortes.

- ASI/ASI-02: ficha sintética `QA-RUN-20261216-ASI-01` creada; HTTP 502 bloqueó la asistencia. Reusar la ficha, no duplicarla. El host QA debe recuperarse.

- Último corte: 71/86 con disposición: 3 PASS, 68 BLOCKED, 15 NOT_RUN. Los BLOCKED requieren recursos QA aislados, sandbox o perfiles de prueba; no son fallos funcionales.

- Último corte: 84/86 con disposición; 3 PASS, 81 BLOCKED, 2 NOT_RUN. REG y REG-02 conservan NOT_RUN hasta contar con reproducción concreta.

- REG/REG-02: BLOCKED; escenarios compuestos, notas históricas y fixtures aislados ausentes. La suite tiene 86/86 casos con disposición: 3 PASS, 83 BLOCKED, 0 FAIL. Reanudar al aprovisionar recursos QA aislados.

## Reanudación clínica

- La admisión sintética 1664819 se reabrió Pagada y En Espera. Turnero mostró que no hay pacientes en espera para la sesión actual. Pendiente comprobar elegibilidad por médico y centro.
- Abrió Historia Clínica con Notas para 1664819. Tras pulsar Generar informe, el diálogo siguió en Cargando y no se verificó PDF ni orden de adjuntos.

- HIS-02 → FAIL tras espera extendida. En el segundo intento, tras la espera extendida, Odoo mostró «Ocurrió un error» al generar Historia Clínica con Notas para la admisión 1664819. No se verificó PDF. Causa pendiente de diagnóstico. Evidencia: evidence/screenshots/HIS-02-extended-observation.png.

- EXP: Desde admisión sintética 1664819 En Atención se creó SA1198039 (1199043). Persistió Completado con Diagnóstico Ortodoncia, cantidad 1 y referencia S1197801. Corregir → De acuerdo mostró Cancelado. Pendiente reabrir solicitud y conciliar cantidades, importe y reversión en S1197801.

## Lote de atención

FIR y FIR-02 verificados con el mismo evento de FIR-03. Admisión 1664819 terminada. Siguiente caso EXP-02, comprobar reversión del tratamiento y después preparar EXP-03 con tarifa positiva en otra admisión sintética. ADM-02 requiere comparar roles. FIN y APR-03 conservan comprobaciones pendientes.
