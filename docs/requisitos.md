# Requisitos extraídos y clasificados

Se leyeron las 93 páginas de `Documentacion.pdf` y las 47 páginas de `Flujo de reunion de seguimiento.pdf`, incluido el texto y la inspección visual de las páginas renderizadas con capturas. Los datos identificables y credenciales históricos se omiten de este informe; todos los casos deberán usar datos `QA-RUN`.

## Criterios de interpretación

- **Confirmado documental**: procedimiento o resultado esperado descrito en el manual.
- **Observación histórica**: incidencia/estado reportado en una reunión pasada; debe reproducirse y no se presume vigente.
- **Tentativo**: nota marcada como posible, incierta o sin criterio de aceptación claro.
- **Contradicción**: fuentes describen expectativas opuestas; queda abierta hasta decisión funcional y observación en QA.

### R-CFG-01 — Confirmado documental (P1)

**Referencia:** Documentacion.pdf pp. 3-13.

**Requisito:** Configurar centro y módulo de asistencia vinculados; escoger ruta de stock y categorías de productos aplicables.

**Criterio/validación:** Al guardar, centro/ruta/categorías quedan relacionadas; cambio de centro obliga a revisar módulo/ruta.

### R-CFG-02 — Confirmado documental (P1)

**Referencia:** Documentacion.pdf pp. 14-17; Flujo de reunion de seguimiento.pdf pp. 1-6.

**Requisito:** Especialidad relaciona tratamientos; cada tratamiento tiene servicio facturable y puede asociar insumos. Servicio y categorías deben estar coherentes con módulo.

**Criterio/validación:** Relaciones persisten; categorías compatibles; permitir tratamiento sin insumos. Compatibilidad categórica también aparece como solución propuesta en reunión.

### R-RES-01 — Confirmado documental (P1)

**Referencia:** Documentacion.pdf pp. 22-25; Flujo de reunion de seguimiento.pdf pp. 1-4.

**Requisito:** Activar recursos de citas; relacionar nombre, centro, usuario, tipos de cita y horario. Referencia operativa indica lunes-sábado 10:00-19:00, turno 15 min, recursos con horario semanal.

**Criterio/validación:** Slots visibles solo para recurso/centro/tipo compatibles y horario habilitado. El horario concreto es dato de la configuración de referencia, no regla global.

### R-MED-01 — Confirmado documental (P1)

**Referencia:** Documentacion.pdf pp. 23-25.

**Requisito:** Médico debe ser personal médico y empleado Doctor; asignar profesión/ubicación, especialidades y tipos médicos.

**Criterio/validación:** Ficha mantiene atributos; solo médicos elegibles se ofrecen en asignaciones.

### R-PAC-01 — Confirmado documental (P1)

**Referencia:** Documentacion.pdf pp. 18-19; Flujo de reunion de seguimiento.pdf pp. 14-16.

**Requisito:** Paciente requiere nombre/apellido y marcación de Es paciente, con datos básicos; odontograma adulto e historial inicial/histórico accesibles. Campos de empresa no deben mostrarse en contactos persona.

**Criterio/validación:** Paciente sintético se registra; campos propios de empresa ausentes; odontograma permite crear y luego consultar historial desde vista inicial.

### R-CIT-01 — Confirmado documental (P1)

**Referencia:** Documentacion.pdf pp. 19-21, 34-36; Flujo de reunion de seguimiento.pdf pp. 9, 28-33, 46-47.

**Requisito:** Elegir tipo, tratamiento, fecha y slot libre; guardar crea cita en slot reservado y confirmar genera orden de venta y atención En espera. Calendario debe mostrar estado.

**Criterio/validación:** Un slot libre pasa a reservado y luego confirmado; mismo paciente/centro/tratamiento en cita/orden/atención, sin duplicar al reabrir.

### R-CIT-02 — Contradicción documental (P1)

**Referencia:** Documentacion.pdf pp. 34, 61-63; Flujo de reunion de seguimiento.pdf pp. 28, 32, 47.

**Requisito:** El manual dice que no se permiten fechas pasadas; observaciones de reunión indican que sí se permitía. Fuera de horario y días cerrados deben probarse.

**Criterio/validación:** Resultado actual por determinar en entorno; documentar como discrepancia hasta probar. No asumir expectativa reconciliada.

### R-CIT-03 — Observación histórica (P2)

**Referencia:** Flujo de reunion de seguimiento.pdf pp. 32, 47.

**Requisito:** Se reportó lentitud al cargar slots, cambio de duración de cita y Gantt que no permite volver a confirmar cita ya reservada.

**Criterio/validación:** Medir respuesta y comprobar recuperación/reagendamiento; histórico no confirma estado actual.

### R-CIT-04 — Tentativo (P2)

**Referencia:** Documentacion.pdf pp. 32-33; Flujo de reunion de seguimiento.pdf p. 14.

**Requisito:** Próximo mantenimiento suele ser 25-30 días; campos “repositions/under warranty” deberían ocultarse y reservar turno ser readonly (nota histórica).

**Criterio/validación:** Revisar campos/intervalo con operación actual; validar comportamiento previsto solo tras aceptación funcional.

### R-AUS-01 — Confirmado documental (P1)

**Referencia:** Flujo de reunion de seguimiento.pdf pp. 33-34.

**Requisito:** Estado absent debe asignarlo automáticamente el sistema; usuario no debe marcarlo manualmente.

**Criterio/validación:** Al pasar ventana/condiciones configuradas el sistema cambia a absent; acciones manuales no ofrecen estado. Momento exacto pendiente configuración.

### R-POS-01 — Confirmado documental (P1)

**Referencia:** Documentacion.pdf pp. 25-29; Flujo de reunion de seguimiento.pdf pp. 6-10.

**Requisito:** POS de clínica asociado al centro; métodos de pago asociados a caja; pago de orden relacionada a cita desde presupuesto/recibo y POS.

**Criterio/validación:** Orden correcta recuperada y cobrada una sola vez; importes conciliados entre cotización, pago y atención. No cerrar sesión compartida.

### R-POS-02 — Observación histórica (P1)

**Referencia:** Flujo de reunion de seguimiento.pdf pp. 1, 7.

**Requisito:** Se reportó QR duplicado y discrepancia de total entre cotización de solicitud express y pantalla de pago.

**Criterio/validación:** Comparar mismo SKU/cantidad/impuestos en cotización y pago; QR único si auto facturación está configurada.

### R-TUR-01 — Confirmado documental (P1)

**Referencia:** Documentacion.pdf pp. 29-30, 60; Flujo de reunion de seguimiento.pdf pp. 9-10, 46.

**Requisito:** Médico acepta turno desde turnero; estado pasa a En Atención e inician temporizadores.

**Criterio/validación:** Atención asignada al mismo paciente/cita; estado y tiempos registrados coherentes.

### R-ATN-01 — Confirmado documental (P1)

**Referencia:** Documentacion.pdf pp. 30-32, 52-59; Flujo de reunion de seguimiento.pdf pp. 9-11, 28-31.

**Requisito:** Atención admite agregar notas/evolución y tratamientos; reasignación de médico requiere causa cuando se libera al anterior; corrección de solicitud elimina tratamiento y marca solicitud cancelada.

**Criterio/validación:** Cambio de médico y estados reflejados sin cambiar paciente/centro; corregir solicitud restaura estado de pago descrito en manual.

### R-ATN-02 — Observación histórica (P1)

**Referencia:** Flujo de reunion de seguimiento.pdf pp. 10-11, 46-47.

**Requisito:** Read-only una vez iniciada (con excepciones indicadas) y después de terminar; datos del paciente deben verse; limpiar secciones/campos no pertinentes; permisos médicos definidos por rol.

**Criterio/validación:** Verificar permisos/campos como defectos/regresión históricos, no asumir especificación aprobada donde la nota pide cambios.

### R-EXP-01 — Confirmado documental (P1)

**Referencia:** Documentacion.pdf pp. 30-32, 55-57; Flujo de reunion de seguimiento.pdf pp. 10-11, 27, 30.

**Requisito:** Solicitud express agrega tratamiento/insumo; cajero cobra; corrección cancela y revierte líneas asociadas.

**Criterio/validación:** Total, estado parcial/pagado/cancelado y línea de atención coinciden, sin duplicidad.

### R-INV-01 — Observación histórica (P1)

**Referencia:** Documentacion.pdf pp. 40-47; Flujo de reunion de seguimiento.pdf pp. 10-14, 21-25, 27-32.

**Requisito:** La solicitud express de insumo debe crear salida de stock; reunión reportó que no la crea. Probar producto facturable/no facturable; el último debe seguir trazable aunque no genere cobro.

**Criterio/validación:** Movimiento asociado a paciente/admisión/venta, cantidad exacta, tipo salida correcto; no inventar criterio de facturación del no billable.

### R-INV-02 — Confirmado documental (P1)

**Referencia:** Documentacion.pdf pp. 37-47; Flujo de reunion de seguimiento.pdf pp. 11-14, 18-25.

**Requisito:** Ruta multi paso Central→tránsito clínica→stock clínica; ruta de push/pull y entrega aplicable; movimientos y stock deben verificarse en reportes.

**Criterio/validación:** Cantidades y ubicaciones concilian después de cada transferencia y recepción; sin movimiento duplicado.

### R-INV-03 — Confirmado documental (P1)

**Referencia:** Documentacion.pdf pp. 38, 44-47; Flujo de reunion de seguimiento.pdf pp. 11-14, 21-25.

**Requisito:** Reglas min/max disparan abastecimiento; regla CHILP documentada con min 30/max 100 y otra prueba 100/300; ruta Comprar puede generar solicitud/orden de compra.

**Criterio/validación:** Pedido se genera por déficit y ruta; recepción incrementa ubicación objetivo exactamente; respetar min/max configurados.

### R-INV-04 — Observación histórica (P1)

**Referencia:** Flujo de reunion de seguimiento.pdf pp. 13-14.

**Requisito:** Se mencionaron cinco ubicaciones de abastecimiento por clínica y visibilidad de inventario limitada a la clínica.

**Criterio/validación:** Probar aislamiento con dos clínicas y no fijar cardinalidad 5 como requisito confirmado hasta validar con owner.

### R-COM-01 — Confirmado documental (P1)

**Referencia:** Documentacion.pdf pp. 45-47; Flujo de reunion de seguimiento.pdf pp. 15-16.

**Requisito:** Proveedor empresa con NIF; crear compra de Elemento 11, confirmar y recibir; regla de reabastecimiento debe conectar con RFQ/orden. Contacto empresa no debe mostrar campos exclusivos de paciente.

**Criterio/validación:** Compra y recepción aumentan inventario en Central; solicitud de reabastecimiento conserva origen y proveedor; formulario empresa limpia campos personales.

### R-APR-01 — Observación histórica (P1)

**Referencia:** Documentacion.pdf pp. 57-59; Flujo de reunion de seguimiento.pdf pp. 16-17, 46-47.

**Requisito:** Aprobación corresponde a coordinador; campos sugeridos: fecha, solicitante, médico, cantidad, autocompletados. Relación con admisión y firma recibida fue tentativa/ambigua.

**Criterio/validación:** Comparar contenido de aprobación con origen; probar aprobación/rechazo y filtros rating/aprobado. Regla exacta de bloqueo por firma pendiente de aclaración.

### R-FIR-01 — Confirmado documental (P1)

**Referencia:** Documentacion.pdf pp. 57-60, 65-68; Flujo de reunion de seguimiento.pdf pp. 41-45.

**Requisito:** Finalización muestra firma paciente y médico, rating/comentario; PDF se adjunta. Coordinador firma admisión y marca aprobado/rechazado.

**Criterio/validación:** Firmas ligadas a la misma admisión, attachment y rating persistidos; aprobador/timestamp correctos. No usar firmas personales reales.

### R-FIN-01 — Confirmado documental (P1)

**Referencia:** Documentacion.pdf pp. 52-60, 62-68.

**Requisito:** Atención termina tras solicitudes completas, cobros y wizard de firmas; temporizadores coherentes; mantenimiento seguimiento.

**Criterio/validación:** Cierre no duplica datos y bloquea dependencias incompletas según reglas actuales; reportar diferencias.

### R-HIS-01 — Confirmado documental (P2)

**Referencia:** Documentacion.pdf pp. 32-33; Flujo de reunion de seguimiento.pdf pp. 47.

**Requisito:** Historia clínica se imprime como PDF; opción con notas; adjuntos desde ficha paciente. Atención no debería exponer impresión en engranaje (histórico).

**Criterio/validación:** PDF generado enlaza paciente/episodios; versión con notas incluye notas; adjuntos persistentes. Acceso según rol.

### R-FAC-01 — Confirmado documental (P1)

**Referencia:** Documentacion.pdf pp. 69-89.

**Requisito:** CFDI 4.0: modo prueba, certificado de QA, configuración de empresa, RFC/código postal/régimen/uso CFDI del cliente, claves de producto/unidad, impuestos SAT, tipo comprobante, CFDI y REP con UUID. No timbrar PAC salvo sandbox y permiso verificado.

**Criterio/validación:** Validación local/configuración segura; timbrado externo solo en ambiente de prueba confirmado. Errores CFDI históricos son evidencia pasada, no expectativa actual.

### R-FAG-01 — Confirmado documental (P1)

**Referencia:** Documentacion.pdf pp. 69-78, 90-91.

**Requisito:** Factura global desde filtros o pedidos, rango de fechas, POS, método, cliente público general, modalidad detallada/una partida/CFDI/compacta; validar factura y relación pedidos; devolución configura nota crédito; opciones ticket y cliente.

**Criterio/validación:** Mismos pedidos/montos y modalidad seleccionada; pedidos devueltos/cliente no alterados según flags. CFDI externo bloqueado si no sandbox.

### R-DEV-01 — Confirmado documental (P1)

**Referencia:** Documentacion.pdf pp. 72-74.

**Requisito:** Configuración POS define si devolución incluye pedido origen en factura global y crea nota de crédito; ticket puede usar código o recibo; flag evita cambiar cliente de recibo.

**Criterio/validación:** Devolución y crédito conciliados; pedidos del periodo incluidos/excluidos según configuración, sin duplicación.

### R-MON-01 — Confirmado documental (P1)

**Referencia:** Documentacion.pdf pp. 91-93.

**Requisito:** Programa monedero en MXN y POS; recarga y uso con cliente; saldo/historial actualiza según uso (ejemplo histórico $500 menos $1.16 = $498.84).

**Criterio/validación:** En datos sintéticos, saldo inicial menos pagos coincide con ledger; rechazar sobreuso; no reutilizar contacto/saldo históricos.

### R-ASI-01 — Confirmado documental (P2)

**Referencia:** Documentacion.pdf pp. 47-48; Flujo de reunion de seguimiento.pdf pp. 25-27.

**Requisito:** Asistencia empleado registra empleado, entrada y salida posterior. Face recognition requiere habilitación y foto de referencia.

**Criterio/validación:** Entrada/salida consistentes; detección facial solo con personal ficticio y medio autorizado. Sin medio, BLOCKED.

### R-CHAT-01 — Confirmado documental con restricción de integración (P2)

**Referencia:** Documentacion.pdf pp. 48-51; Flujo de reunion de seguimiento.pdf pp. 26-27.

**Requisito:** Conexión Chat-Tonic WhatsApp/Gupshup y envío template/free text se describen, pero destino externo real; solo sandbox/número autorizado.

**Criterio/validación:** Probar configuración/test connection si es read-only y endpoint QA; mensaje queda bloqueado si no se acredita destinatario sandbox. Nunca usar secreto del PDF.

### R-PER-01 — Confirmado documental (P1)

**Referencia:** Flujo de reunion de seguimiento.pdf pp. 10-17, 46-47; Documentacion.pdf pp. 59-60.

**Requisito:** Probar médico, coordinador, recepción y usuario sin acceso; aislamiento inventario/centro; médico puede operar turnero con permisos mínimos; coordinador revisa/firma.

**Criterio/validación:** Acceso permitido solo por rol y centro; vistas/acciones restringidas; no leakage de paciente entre clínicas.

### R-REG-01 — Observación histórica (P1)

**Referencia:** Flujo de reunion de seguimiento.pdf pp. 1, 9-11, 16-17, 27-33, 46-47.

**Requisito:** Regresiones anotadas: doble QR, diferencia de precio, insumo sin salida, estado de cita absent, calendario no muestra estado, formulario de empresa con campos de paciente, approvals fields, lentitud slots, reagendamiento Gantt, ratings readonly, medical menu/print visibility.

**Criterio/validación:** Reproducir cada una en QA; pasar/fallar solo según comportamiento aprobado actual.

### R-E2E-01 — Confirmado documental (P1)

**Referencia:** Documentacion.pdf pp. 19-32, 52-60; Flujo de reunion de seguimiento.pdf pp. 9-11, 28-31, 41-45.

**Requisito:** Paciente→cita→orden→pago→admisión→médico→tratamiento/express→inventario→firma paciente/médico→cierre→firma coordinador.

**Criterio/validación:** Vínculos de la misma persona/centro/atención; importes, cantidades, estados, timelogs y attachments concilian; no duplicidad.

### R-E2E-02 — Confirmado documental (P1)

**Referencia:** Documentacion.pdf pp. 38-47, 69-78; Flujo de reunion de seguimiento.pdf pp. 11-14, 21-25.

**Requisito:** Abastecimiento compra/reposición→recepción central→transferencias→ubicación clínica→consumo/salida por atención.

**Criterio/validación:** Trazabilidad total de SKU/cantidad/ubicación/origen; compra y existencia conciliadas.

### R-E2E-03 — Confirmado documental (P1)

**Referencia:** Documentacion.pdf pp. 69-93.

**Requisito:** Facturación individual/global y devoluciones con moneda/importes/pedidos consistentes; wallet acumula/consume y ledger cuadra.

**Criterio/validación:** Verificar a nivel funcional en QA; CFDI/REP externo bloqueado hasta confirmar sandbox.

## Dependencias del proceso E2E

Catálogo y recursos → paciente → cita confirmada → venta/cobro → turnero/admisión → médico/tratamiento → solicitud express → movimiento de stock/compra → firmas y rating → cierre/historia → aprobación coordinador. La rama fiscal depende de configuración mexicana y sandbox PAC; Chat-Tonic depende de sandbox WhatsApp.
