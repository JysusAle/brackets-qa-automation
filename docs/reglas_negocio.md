# Reglas de negocio y estado de evidencia

## Reglas confirmadas por documentación

1. **Centro y módulo**: módulo asistencia asociado a centro, ruta de stock y categorías de productos. Especialidad agrupa tratamientos; tratamiento tiene servicio facturable y puede no tener insumos. (Manual pp. 3-17)
2. **Agenda**: recurso habilitado y relacionado con centro/usuario/tipo de cita y horario. Selección de slot libre crea una reserva; confirmar cita genera orden de venta y atención en espera. (Manual pp. 19-25; reunión pp. 1-10)
3. **Atención**: médico toma turno, pasa a En Atención y comienza registro de tiempos; notas y tratamientos adicionales pueden asociarse. Solicitud express se procesa por POS; corregirla cancela solicitud y revierte tratamiento. (Manual pp. 29-32, 52-59)
4. **Cierre**: deben coincidir atención, pagos y solicitudes; paciente y médico firman/califican; coordinador firma y aprueba/rechaza. Adjuntos de firma deben quedar en la admisión. (Manual pp. 57-60; reunión pp. 41-45)
5. **Inventario**: salida requiere producto y ruta/tipo de operación adecuados; transferencias enlazan ubicación central, tránsito y clínica; reabastecimiento min/max puede comprar o reponer desde almacén. (Manual pp. 37-47; reunión pp. 11-14, 18-25)
6. **Factura global**: conjunto de pedidos filtrado, cliente/POS/método y formato; configuración decide manejo de devoluciones, ticket y cliente. (Manual pp. 69-78, 90-91)
7. **CFDI**: empresa, contacto, producto, impuesto, diario y factura llevan datos fiscales; REP tiene forma de pago. Solo operar en modo prueba y PAC sandbox verificado. (Manual pp. 69-89)
8. **Monedero**: cada uso genera línea/ledger y reduce saldo por importe efectivamente cubierto; transacción rechazada si supera saldo. (Manual pp. 91-93)
9. **Asistencia**: entrada/salida asociadas a empleado; face recognition necesita feature flag/foto autorizada. (Manual pp. 47-48)
10. **Seguridad**: atención, clínica, datos médicos e inventario deben probarse por rol; administración no sustituye a autorización de rol. (Reunión pp. 10-17, 46-47)

## Observaciones históricas, no resultados actuales

- Se reportó cita en pasado permitida, insumo express sin salida, QR doble, precio distinto entre cotización y pago, ausencia no calculada/visible, tardanza al buscar slot, cita Gantt no confirmable, errores de permisos/campos/read-only, campos de aprobación incompletos y campos personales en empresa.
- Reunión documentó configuraciones y algunos resultados de ciclos anteriores (incluido CFDI exitoso); son antecedentes, no evidencia de esta campaña.
- Transferencia multi etapa, min/max 30/100 y 100/300, entrega a ubicación clínica y compra automática son escenarios para reproducir, no configuración que se deba cambiar globalmente durante el test.

## Contradicciones y criterios abiertos

- **Fecha pasada:** manual pp. 34 y 61-63 dice que el sistema no permite; reunión pp. 28, 32, 47 señala que sí permitía. Test de regresión sigue planificado y la expectativa desplegada permanece indeterminada.
- **Firma paciente:** el flujo de cierre requiere firma paciente y médico (manual pp. 57-60); una nota de reunión deja como tentativo bloquear cierre cuando el paciente marque recibido (p. 17). No convertir la segunda nota en regla firme.
- **Inventario no facturable:** se espera salida trazable de insumo no facturable, pero el documento registra que no se creó y no especifica tratamiento monetario final. Probar salida e importe por separado.
- **Abastecimiento:** cinco ubicaciones por clínica es una observación y no se confirma como cardinalidad requerida.
- **CFDI:** notas históricas reportan bypass y un timbrado de prueba, mientras manual pide configuración fiscal formal. No repetir bypass ni timbrar hasta comprobar el sandbox autorizado; nunca producción.
- **Chat-Tonic:** documentación incluye parámetros/secreto históricos. No se copiaron al test; test de envío bloqueado hasta sandbox y destinatario controlado.

## Restricciones de seguridad aplicadas

No se usan nombres, teléfonos, saldos, pacientes, certificados, credenciales ni destinatarios encontrados en documentos como datos de prueba. Las interacciones de WhatsApp y PAC se consideran externas; si su sandbox no está confirmado quedan BLOCKED. No cerrar caja/cerrar sesión POS compartida ni alterar catálogos/rutas globales sin confirmación de aislamiento.

## Ejecución observada en QA (2026-12-16)

Este bloque describe una sola operación sintética del ambiente desplegado; no se extrapola a otros productos, clínicas o versiones:

- **Confirmado en esta ejecución:** al confirmar una reserva, se creó una orden de venta y una admisión para el mismo paciente y sucursal. Se observó una orden, una admisión, el tratamiento `Diagnóstico Ortodoncia` en ambas relaciones y estado `Registrado` en la admisión.
- **Resultado obtenido:** la línea de venta tenía cantidad 1 e importe $0.00 MXN; el pedido permaneció como cotización, y la admisión indicó `No Pagada`. No se realizó pago.
- **Efecto observado:** los estados de admisión estaban deshabilitados y Turnero respondió que no había pacientes en espera. Esto coincide con el gate de pago descrito en el repositorio, pero no demuestra que un servicio con precio cero deba bloquearse en negocio.
- **Criterio abierto:** confirmar si `Diagnóstico Ortodoncia` debe ser gratuito y, en ese caso, si una orden de total cero debe mover la admisión a `En Espera`. Hasta definirlo, el recorrido se clasifica BLOCKED por configuración/criterio y no como defecto confirmado.
- **POS:** el tablero mostró sesiones existentes de varias sucursales, algunas abiertas. No había una caja de prueba identificada; por ello no se hizo venta ni cierre.
- **Historia clínica:** se generó el PDF de la admisión sintética; el archivo verificó el paciente de prueba y su HC. Esto valida impresión básica; aún no valida notas médicas ni adjuntos ordenados.
