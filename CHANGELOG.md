# Changelog de campaña

## 2026-12-16 — Continuidad y checkpoint

- Se cargó `QA_PASSWORD` desde `.env` sin imprimir el valor y se autenticó Playwright MCP en `mig19_qa_demo`.
- Se confirmaron documentos fuente: 93 páginas de `Documentacion.pdf`, 47 páginas de `Flujo de reunion de seguimiento.pdf`, revisados en texto e imagen.
- Se revisaron los 85 casos heredados; se separaron estados `PASS`, `BLOCKED` y `NOT_RUN`.
- Se creó el paciente sintético `QA-RUN-20261216-P01 Sintetico` (ID 658685, HC17) y se verificó persistencia.
- Se reservó/confirmó un turno en Chilpancingo para 17/12/2026 10:00–10:15 con `Diagnóstico Ortodoncia`.
- Se verificaron venta `S542021` (ID 543018, una línea, $0.00, cotización) y admisión ID 1664819 (Registrado/No Pagada, sin médico). Se registró el bloqueo E2E sin efectuar pago.
- Turnero indicó que no había pacientes en espera. Se generó Historia clínica PDF sintética y se verificó nombre/HC.
- Se revisó POS de forma pasiva: había sesiones preexistentes compartidas. No se alteraron.
- Se exploraron Inventario y Compras en modo de lectura, sin mutaciones.
- Se investigó repositorio y se correlacionó lógica de confirmación, estado de pago y filtros de turnero. No se declaró causa confirmada para precio cero.
- Se añadió `tests/test_e2e_observed_run.py` y POM de solo lectura para verificar el run sin recrear ni pagar.
- Se añadió `AUTO-E2E-READONLY` al CSV/matriz para trazar esa prueba adicional; queda `NOT_RUN` hasta disponer de Pytest/Playwright Python.
- Se actualizó README, reglas, análisis, resultados CSV/JSON/JUnit, progress y reportes HTML/PDF con capturas reales.
- Se generaron HANDOFF/TODO/AGENTS para continuidad.
- Pytest no fue ejecutable por dependencia ausente; instalación limitada por DNS. Esto permanece como restricción documentada.

## 2026-12-15 — Preparación previa

- Se preparó estructura QA, documentación, trazabilidad de 36 requisitos y suite de 85 casos; inicialmente todos estaban bloqueados por precondiciones de acceso.
- Se intentó pytest antes de que el proceso heredara `.env`; no se recolectaron pruebas en ese intento.
