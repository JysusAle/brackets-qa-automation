# Pendientes de QA

## P0 — recuperar y aclarar el bloqueo crítico

1. En otra estación configurar dependencias y ejecutar el test de solo lectura para verificar los IDs 658685, 543018 y 1664819.
2. Inspeccionar en QA (solo lectura) el producto `Diagnostico Ortodoncia`, su precio de lista/precio de producto y sucursal aplicable. No modificar tarifa.
3. Resolver el criterio: ¿un tratamiento con precio cero debe mover admisión a `En Espera`? Hasta responderlo, dejar pago, turnero y atención en BLOCKED; no registrar un pago cero.
4. Si se confirma una tarifa válida y hay caja de pruebas aislada, continuar el E2E con una nueva operación sintética documentada, no duplicar la actual.

## P1 — flujos de negocio independientes

5. Revaluar las 77 pruebas NOT_RUN desde `results/test_cases.csv`: catálogos en modo lectura, médicos, solicitudes, abastecimiento, reglas de reaprovisionamiento, facturación de pruebas, monedero y asistencia.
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
