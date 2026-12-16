# Análisis de código del repositorio

## Alcance de inspección

Inventario de addons, dependencias declaradas y archivos Python/XML/JS/CSV de `repo_easiclinic`; es fuente técnica de referencia, no evidencia del QA desplegado. El barrido de manifests y archivos está en `inventario_qa.md`.

## Componentes candidatos

| Proceso | Addons encontrados | Área a revisar |
|---|---|---|
| Pacientes | `easi_patient` | `models/patient.py`, `models/res_partner.py`, ACL |
| Centro y aislamiento | `easi_medical_center` | modelos, reglas multi-compañía y grupos |
| Citas/turnero | `appointment_community`, `easi_attention_appointment`, `easi_sale_attention_appointment` | modelos, wizard de admisión |
| Venta/POS/caja | `easi_sale`, `easi_sale_attention_appointment`, `easi_sale_attention_requests` | sale, POS, account move y requests |
| Atención/historia | `easi_medical_attention`, `easi_clinic_history`, `easi_clinic_history_attention` | modelos médicos y vistas |
| Inventario/compras | `easi_medical_stock_location_route`, `easi_pharmacy` | rutas, stock moves, reglas y compras |
| Aprobaciones/firmas | `easi_medical_approvals`, `approvals_community` | ciclo de aprobación; confirmar dónde se persisten firmas |
| Chat | `chattonic`, `chattonic_appointment` | integración; requiere sandbox para mensajes |
| Odontograma | `kgc_odontogram_api` en otro repositorio de migración | controller/modelo/ACL |

## Máquina de estados y efectos observados en código fuente

- `easi_attention_requests/models/attention.py:15-81`: solicitud con estados `draft → requested → accepted → progress → terminated` y `cancelled`. Cada acción exige al menos una línea con producto; cancelar además exige motivo y cambia las líneas a canceladas. Esto genera pruebas negativas específicas, sujeto a confirmación documental.
- `easi_medical_attention/models/medical.py:236-253`: terminar una admisión bloquea acuerdos en `formalities`, solicitudes en `draft/requested/sent` y asignaciones abiertas si el tipo de admisión requiere datos de egreso. Luego fija etapa “Terminado”, fecha e indicador. `check_terminated` verifica fecha y motivo de egreso (líneas 311+), pero la invocación aparece comentada en el método observado; registrar como riesgo estático, no defecto confirmado, y comprobar expectativa documental/desplegada. Cancelar tiene dependencias y razón obligatoria (aprox. líneas 252-320).
- `easi_sale_attention_appointment/models/medical.py:11-98`: una solicitud puede generar movimiento de inventario. Exige ruta, regla tipo salida y ubicaciones origen/destino; crea picking con `sudo`, lo asocia a venta y confirma. Puede reutilizar el primer picking abierto asociado a ventas; probar prevención de duplicados, selección correcta de picking y aislamiento de clínica. Es comportamiento de código, no observado en QA.
- `easi_attention_appointment/models/calendar.py:1551-1580`: el wizard de reagendamiento conserva tipo, clínica, módulo, paciente y tratamientos y relaciona el evento original; al confirmar se invoca `change_done` con `sudo`. Debe probarse que no cambie las relaciones y que no duplique citas/órdenes.
- `easi_medical_center/security/ir_rules.xml:7-10`: regla de centros permite registros de compañías habilitadas o centros vinculados al usuario. Se requieren usuarios separados para comprobar aislamiento; no asumir cobertura de reglas en todos los modelos.
- `easi_medical_approvals/models/approval_request.py:8-23`: aprobación enlaza admisión y centro, deriva médico responsable y ofrece navegación a la admisión; no basta para concluir políticas de firma/aprobación.

Los efectos anteriores se extraen estáticamente. Solo los PDF y la ejecución autorizada fijarán criterios finales; no implican que el desplegado tenga el mismo código.

## Seguridad

Revisar `security/ir.model.access.csv`, reglas de registro XML, grupos y restricciones multi-clínica de `easi_medical_center`; luego probar con contextos aislados por rol. No usar admin como sustituto de autorización.

## Limitación

Este análisis no inspecciona el código instalado en QA ni prueba el backend. La app no está montada localmente. No se atribuye causalidad de defectos sin reproducirlos y correlacionar la versión desplegada.


## Hallazgos estáticos dirigidos por los requisitos documentales

- `easi_attention_requests/models/attention.py:44-81`: cada transición de solicitud requiere línea con producto; cancelar requiere `reason` y cancela las líneas. Casos negativos `EXP-02` y `EXP-03`; no se probó en QA.
- `easi_medical_attention/models/medical.py:236-253`: finalizar revisa acuerdos en formalities, solicitudes abiertas y asignaciones si egreso lo requiere. `check_terminated()` valida fecha/motivo de egreso (método posterior), pero no se invoca desde la transición observada; registrarlo como riesgo a cotejar, no como defecto confirmado.
- `easi_sale_attention_appointment/models/medical.py:11-98`: `create_move_picking` comprueba ruta/regla outgoing/ubicaciones, puede crear picking con `sudo()` y usa un picking activo vinculado a ventas. Probar línea no billable/billable, operación de salida, relación a venta/admisión y duplicados. No asumir que `sudo` demuestra bypass explotable.
- `easi_attention_appointment/models/calendar.py:1551-1580`: el wizard de reagendar pasa paciente, centro, tratamiento, módulo y evento fuente; confirmar cita llama `change_done()` con `sudo()`. Inspeccionar que slot anterior/nuevo no se dupliquen.
- `easi_medical_center/security/ir_rules.xml:7-10`: regla de centros incluye registros por compañías habilitadas o usuarios vinculados; validar contra accesos de inventario/admisiones por clínica, pues esta regla no prueba aislamiento de los demás modelos.
- `easi_medical_approvals/models/approval_request.py:8-23`: approval enlaza admisión/centro y deriva médico responsable; no define aquí firma/política de rechazo.

Estos puntos orientan pruebas y análisis de causa. La versión desplegada no se obtuvo; no se atribuye ninguno como raíz de un bug observado.

## Correlación con primera ejecución funcional de QA

El repositorio es una referencia técnica; no se verificó su hash contra el servidor QA y no se asume que el desplegado sea idéntico.

- **Cita confirmada → admisión:** `easi_attention_appointment/models/calendar.py:1320-1331` cambia el turno a `registered` y llama `create_medical_admission()` al confirmar. `:1404-1423` inicializa la admisión en etapa `Registrado` con paciente y centro del tipo de turno; `:1438-1486` añade tratamientos/solicitudes y enlaza la admisión al evento. Esto coincide con la reserva y admisión observadas en QA.
- **Cotización de $0:** `easi_sale/models/sale_request_mixin.py:141-147` toma precio de la lista si hay regla de producto, y en caso contrario usa `product.lst_price`. La orden observada tenía precio unitario e importe $0.00. No se ha inspeccionado la configuración del producto/precio desplegada ni el servidor; por tanto, el origen es **probable configuración de catálogo**, no causa confirmada ni bug.
- **Pago → En Espera:** `easi_sale/models/medical.py:170-200` calcula el estado de pago desde líneas POS; cuando no hay líneas mantiene `not_paid`. `:245-254` cambia `Registrado` a `En Espera` tras detectar todas las líneas pagadas. `easi_attention_appointment/wizard/medical_admission_turner.py:35-45, 78-81` solo incluye admisiones `En Espera` y rechaza la cola vacía. La admisión sin pago y la respuesta vacía de Turnero observadas son consistentes con esta lógica.
- **Finalización:** `easi_sale/models/medical.py:261-269` impide `action_terminated()` si el estado de pago no es `paid` o `partial_refund`. No se ejecutó el cierre.
- **Estado de investigación:** no hay defecto de aplicación confirmado en esta ejecución. El importe cero requiere cotejo de producto, tarifa y requisito de gratuidad en QA antes de atribuirlo a código. No se modificó el código fuente.
