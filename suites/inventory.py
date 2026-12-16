"""Isolated inventory operations with persisted before/after measurements."""
from decimal import Decimal
import json



def inventory_fixture(page, case):
    from run_purchase_batch import get_or_create, rpc
    from run_campaign import records

    token = f"QA-RUN INV MEDICION {case}"
    [company_seed] = records(page, "product.product", [["default_code", "=", "QA-RUN STOCK COBERTURA"]],
                             "company_id")
    company = company_seed["company_id"][0]
    product = get_or_create(page, "product.product", [["default_code", "=", token]], {
        "name": token, "default_code": token, "company_id": company, "type": "consu", "is_storable": True,
    })
    locations = [
        get_or_create(page, "stock.location", [["name", "=", f"{token} {name}"], ["company_id", "=", company]],
                      {"name": f"{token} {name}", "company_id": company, "usage": usage})
        for name, usage in (("Central", "internal"), ("Tránsito", "internal"),
                            ("Clínica", "internal"), ("Cliente", "customer"))
    ]
    return token, company, product, locations


def measured_transfer(page, case):
    from run_purchase_batch import get_or_create, rpc
    from playwright.sync_api import expect
    from run_campaign import HOST, ROOT, records

    token, company, product, locations = inventory_fixture(page, case)
    checkpoint = ROOT / "evidence" / f"{case}-stock-measurements.json"
    trail = json.loads(checkpoint.read_text()) if checkpoint.exists() else {}

    def balance():
        return [
            sum(Decimal(str(row["quantity"])) for row in records(
                page, "stock.quant", [["product_id", "=", product], ["location_id", "=", loc]], "quantity"))
            for loc in locations
        ]

    if balance() == [0, 0, 0, 0] and not trail:
        quant = rpc(page, "stock.quant", "create",
                    {"product_id": product, "location_id": locations[0], "inventory_quantity": 6},
                    context={"inventory_mode": True})
        rpc(page, "stock.quant", "action_apply_inventory", [quant])
    hops = [(0, 3)] if case == "SAL" else [(0, 1)] if case == "TRA" else [(0, 1), (1, 2)]
    patient = None
    if case == "SAL":
        from fixtures.medical import ensure_test_patient

        patient = ensure_test_patient(page, "SAL")
    for index, (origin, dest) in enumerate(hops):
        kind = "outgoing" if dest == 3 else "internal"
        [operation, *_] = records(page, "stock.picking.type",
                                  [["company_id", "=", company], ["code", "=", kind]], "code")
        origin_id, dest_id = locations[origin], locations[dest]
        reference = f"{token} {index+1}"
        picking = get_or_create(page, "stock.picking", [["origin", "=", reference]], {
            "origin": reference, "company_id": company, "picking_type_id": operation["id"],
            "location_id": origin_id, "location_dest_id": dest_id, "partner_id": patient or False,
            "move_ids": [[0, 0, {"company_id": company, "product_id": product, "product_uom_qty": 3,
                                "location_id": origin_id, "location_dest_id": dest_id}]],
        })
        [data] = records(page, "stock.picking", [["id", "=", picking]],
                         "name state move_ids picking_type_code partner_id location_id location_dest_id")
        marker = str(index)
        if marker not in trail:
            assert data["state"] != "done", "Movimiento previo sin medición inicial"
            trail[marker] = {"picking": picking, "before": list(map(str, balance()))}
            checkpoint.write_text(json.dumps(trail, indent=2) + "\n")
        assert trail[marker]["picking"] == picking
        delta = list(map(Decimal, trail[marker]["before"]))
        delta[origin] -= 3
        delta[dest] += 3
        if data["state"] != "done":
            assert balance() == list(map(Decimal, trail[marker]["before"]))
            rpc(page, "stock.picking", "action_confirm", [picking])
            rpc(page, "stock.picking", "action_assign", [picking])
            rpc(page, "stock.move", "write", data["move_ids"], {"quantity": 3, "picked": True})
            rpc(page, "stock.picking", "button_validate", [picking], context={"skip_sms": True})
        [saved] = records(page, "stock.picking", [["id", "=", picking]],
                          "state picking_type_code partner_id location_id location_dest_id move_ids")
        [move] = records(page, "stock.move", [["id", "in", saved["move_ids"]]], "quantity product_id")
        assert saved["state"] == "done" and saved["picking_type_code"] == kind
        assert move["product_id"][0] == product and move["quantity"] == 3
        assert saved["location_id"][0] == origin_id and saved["location_dest_id"][0] == dest_id
        if patient:
            assert saved["partner_id"][0] == patient
        if marker not in trail or "after" not in trail[marker]:
            assert balance() == delta
            trail[marker]["after"] = list(map(str, balance()))
            checkpoint.write_text(json.dumps(trail, indent=2) + "\n")
        assert list(map(Decimal, trail[marker]["after"])) == delta
    assert balance() == delta
    page.goto(f"{HOST}/odoo/stock.picking/{picking}")
    expect(page.get_by_text(data["name"], exact=True).first).to_be_visible(timeout=20000)
    if case == "RUT":
        return "IN_PROGRESS", f"Tramos y mediciones guardados en {checkpoint.name}. Falta validar generación por reglas de ruta, ya que se ejecutaron manualmente."
    return "PASS", f"Movimiento de SKU {token} conciliado antes y después. Evidencia {checkpoint.name}; saldo final {list(map(str, delta))}."
