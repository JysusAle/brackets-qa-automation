"""Express request scenarios on scenario-specific clinical fixtures."""
from datetime import datetime, timezone
from decimal import Decimal

from catalog_cases import fixture
from fixtures.medical import active_attention, ensure_open_admission, ensure_positive_amount_treatment


def express_scenario(page, case):
    from run_campaign import HOST, ROOT, json, records
    from run_purchase_batch import get_or_create, rpc

    scenario = "EXP-" + case + (" NO-FACT" if case == "INV-03" else "")
    center = fixture(page, "patient.affiliation", "Clínica")
    treatment, service = ensure_positive_amount_treatment(page, scenario)
    admission, patient, module = ensure_open_admission(page, scenario, center)
    area = fixture(page, "medical.areas.attention", scenario + " Área", medical_center_id=center)
    active_attention(page, admission)
    get_or_create(page, "medical.area.allocation", [["admission_id", "=", admission],
                                                   ["area_attention_id", "=", area]], {
        "admission_id": admission, "area_attention_id": area, "center_medical_id": center,
        "date": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
    })
    if case != "EXP-03":
        [clinical] = records(page, "medical.admission", [["id", "=", admission]], "company_id")
        company = clinical["company_id"][0]
        sku = f"QA-RUN INSUMO {scenario if case == 'INV-03' else case}"
        product = get_or_create(page, "product.product",
                                [["default_code", "=", sku], ["company_id", "=", company]],
                                {"name": sku, "default_code": sku, "company_id": company,
                                 "type": "consu", "is_storable": True, "list_price": 40,
                                 "not_billable": case == "INV-03",
                                 "taxes_id": [[6, 0, []]]})
    else:
        product = service

    def totals():
        orders = records(page, "sale.order", [["admission_id", "=", admission], ["partner_id", "=", patient]],
                         "amount_total order_line picking_ids")
        lines = records(page, "sale.order.line", [["order_id", "in", [x["id"] for x in orders]],
                                                  ["product_id", "=", product]], "product_uom_qty price_total")
        return orders, sum(Decimal(str(line["price_total"])) for line in lines), sum(
            Decimal(str(line["product_uom_qty"])) for line in lines)

    identity = [["admission_id", "=", admission], ["treatment_id", "=", treatment]]
    checkpoint = ROOT / "evidence" / (f"{scenario}-express-transaction.json" if case == "INV-03" else f"{case}-express-transaction.json")
    state = json.loads(checkpoint.read_text()) if checkpoint.exists() else {}
    requests = records(page, "medical.request", identity, "status request_line_ids")
    if not state:
        assert not requests, "Solicitud anterior sin medición inicial"
        _, initial_amount, initial_qty = totals()
        state = dict(admission=admission, initial_amount=str(initial_amount), initial_qty=str(initial_qty))
        checkpoint.write_text(json.dumps(state, indent=2) + "\n")
    assert state["admission"] == admission
    if not requests:
        handle = rpc(page, "medical.request.express", "create", {
            "admission_id": admission, "assistance_module_id": module, "treatment_id": treatment,
            "express_line_ids": [[0, 0, {"product_id": product, "quantity": 1,
                                         "not_billable": case == "INV-03"}]],
        })
        response = page.request.post(
            f"{HOST}/web/dataset/call_kw/medical.request.express/create_request_express",
            data={"jsonrpc": "2.0", "method": "call", "params": {
                "model": "medical.request.express", "method": "create_request_express",
                "args": [[handle]], "kwargs": {},
            }}, timeout=90000,
        ).json()
        if "error" in response:
            detail = response["error"]["data"]
            if detail["name"].endswith(("UserError", "ValidationError")):
                return "IN_PROGRESS", f"Solicitud sintética rechazada antes de confirmar: {detail['message'][:200]}"
            raise RuntimeError(detail["name"])
        requests = records(page, "medical.request", identity, "status request_line_ids")
    [request] = requests
    [line] = records(page, "medical.request.line", [["id", "in", request["request_line_ids"]]],
                     "quantity product_id not_billable")
    assert line["quantity"] == 1 and line["product_id"][0] == product
    assert line["not_billable"] == (case == "INV-03"), "La línea no conserva la condición facturable del producto"
    initial = Decimal(state["initial_amount"])
    initial_qty = Decimal(state["initial_qty"])
    if case == "EXP-03":
        if request["status"] != "cancelled":
            _, amount, qty = totals()
            assert amount > initial and qty == initial_qty + 1, "No aumentó el importe o cantidad de la solicitud"
            state.update(active_amount=str(amount), active_qty=str(qty))
            checkpoint.write_text(json.dumps(state, indent=2) + "\n")
            rpc(page, "medical.request", "action_correct", [request["id"]])
        [request] = records(page, "medical.request", identity, "status")
        [saved] = records(page, "medical.admission", [["id", "=", admission]], "treatments_ids")
        _, amount, qty = totals()
        assert Decimal(state["active_amount"]) > initial and Decimal(state["active_qty"]) == initial_qty + 1
        assert request["status"] == "cancelled" and amount == initial and qty == initial_qty
        assert treatment not in saved["treatments_ids"]
        verdict = "PASS", f"Solicitud {request['id']} cancelada. Importe {initial}→{state['active_amount']}→{amount}, cantidad y tratamiento revertidos."
    else:
        orders, amount, qty = totals()
        picks = [ref for order in orders for ref in order["picking_ids"]]
        moves = records(page, "stock.move", [["picking_id", "in", picks], ["product_id", "=", product]],
                        "picking_id product_uom_qty state")
        if not moves:
            verdict = "IN_PROGRESS", f"Solicitud {request['id']} guardada. No apareció movimiento del SKU sintético en la venta vinculada."
        else:
            assert len(moves) == 1 and moves[0]["product_uom_qty"] == 1, f"Movimientos esperados: 1 de una unidad. Observados: {[(m['id'],m['product_uom_qty']) for m in moves]}"
            [pick] = records(page, "stock.picking", [["id", "=", moves[0]["picking_id"][0]]],
                             "partner_id picking_type_code")
            assert pick["partner_id"] and pick["partner_id"][0] == patient and pick["picking_type_code"] == "outgoing", "Salida no corresponde al paciente o tipo esperado"
            if case == "INV-03":
                if amount != initial:
                    verdict = "IN_PROGRESS", f"Salida no facturable vinculada, pero el importe de venta cambió de {initial} a {amount}. Falta cotejar el cobro simulado."
                else:
                    verdict = "IN_PROGRESS", "Salida no facturable vinculada sin incremento del importe de venta; falta validar el total efectivamente cobrado."
            elif case == "INS":
                verdict = "IN_PROGRESS", f"Solicitud facturable {request['id']} y salida {pick['id']} enlazadas. Falta verificar el escenario no facturable."
            else:
                verdict = "PASS", f"Solicitud {request['id']} y salida única {pick['id']} enlazadas con la venta y paciente {patient}; cantidad 1."
    page.goto(f"{HOST}/odoo/medical.request/{request['id']}")
    return verdict
