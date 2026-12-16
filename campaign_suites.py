"""Functional suites and reusable handlers for the QA matrix."""

GROUPS = {
    "catalogos": "CFG CTR ESP REC MED CFG-02 ESP-02 RES-01 MED-02",
    "pacientes": "PAC PAC-02 ODO ODO-02",
    "citas": "CIT CIT-LIM AUS CIT-04 CIT-05 CIT-06 CIT-07 CIT-08 CIT-09",
    "ventas-pos": "POS CAJ PAG POS-02 POS-03 CAJ-02",
    "admisiones": "ADM ADM-02 TUR TUR-02",
    "atencion": "HIS HIS-02 APR APR-02 APR-03 FIN",
    "tratamientos": "ASG ASG-02",
    "express": "EXP EXP-02 EXP-03",
    "firmas": "FIR FIR-02 FIR-03",
    "compras": "COM COM-02",
    "inventario": "INS SAL TRA INV-02 INV-03 INV-04",
    "reabastecimiento": "RUT REA INV-05",
    "facturacion": "FAC FAG DEV REC-FAC FAC-02 FAC-03 FAG-02 DEV-02",
    "monedero": "MON MON-02 MON-03",
    "asistencia": "ASI ASI-02 ASI-03",
    "chat-tonic": "CHAT CHAT-02",
    "permisos": "PER PER-02 PER-03 INV-06",
    "regresion": "REG REG-02 E2E-01 E2E-02 E2E-03 E2E-04 E2E-05 E2E-06 AUTO-E2E-READONLY",
}


def supplier_and_receipt(page, verify_form=False):
    from playwright.sync_api import expect
    from run_campaign import HOST, records
    from run_purchase_batch import TOKEN, get_or_create, purchase

    product, = records(page, "product.product", [["default_code", "=", TOKEN]], "company_id")
    company = product["company_id"][0]
    name = "QA-RUN PROVEEDOR COBERTURA"
    supplier = get_or_create(
        page, "res.partner", [["name", "=", name], ["company_id", "=", company]],
        {"name": name, "is_company": True, "company_id": company, "supplier_rank": 1},
    )
    result = purchase(page, product["id"], company, supplier)
    if verify_form:
        page.goto(f"{HOST}/odoo/res.partner/{supplier}")
        expect(page.locator('.o_field_widget[name="name"] input:visible').first).to_have_value(name)
        partner, = records(page, "res.partner", [["id", "=", supplier]], "is_company supplier_rank")
        assert partner["is_company"] and partner["supplier_rank"]
        expect(page.get_by_text("Es paciente", exact=True).filter(visible=True)).to_have_count(0)
    return "PASS", result


def purchase_supplier_form(page):
    return supplier_and_receipt(page, verify_form=True)


def isolated_pos(page):
    from run_campaign import open_admission, records

    open_admission(page)
    sessions = records(page, "pos.session", [["name", "ilike", "QA-RUN"],
                                             ["state", "=", "opened"]], "name state")
    if not sessions:
        return "BLOCKED", "No hay caja abierta identificada como QA-RUN."
    return "IN_PROGRESS", "Existe una caja QA-RUN. Falta verificar su configuración y ejecutar el flujo."


def inventory_chain(page, case):
    from playwright.sync_api import expect
    from run_campaign import HOST, records

    token = "QA-RUN STOCK COBERTURA"
    product, = records(page, "product.product", [["default_code", "=", token]], "company_id")
    ids = {"TRA": [400269], "INV-04": [400269, 400270], "SAL": [400271]}[case]
    moves = []
    for picking_id in ids:
        picking, = records(page, "stock.picking", [["id", "=", picking_id],
                                                    ["origin", "ilike", token]],
                           "name state move_ids partner_id picking_type_code")
        assert picking["state"] == "done"
        move, = records(page, "stock.move", [["id", "in", picking["move_ids"]],
                                              ["product_id", "=", product["id"]]],
                        "quantity location_id location_dest_id")
        assert move["quantity"] == (1 if case == "SAL" else 3)
        moves.append(move)
        if case == "SAL":
            assert picking["partner_id"][0] == 658685 and picking["picking_type_code"] == "outgoing"
        page.goto(f"{HOST}/odoo/stock.picking/{picking_id}")
        expect(page.get_by_text(picking["name"], exact=True).first).to_be_visible()
    if len(moves) == 2:
        assert moves[0]["location_dest_id"] == moves[1]["location_id"]
    return "IN_PROGRESS", f"Movimientos QA {ids} persistentes y cantidades conciliadas. Para repetir el criterio completo se requiere medir existencias antes y después de una nueva operación."


def persisted_patient(page, patient_id, label):
    from playwright.sync_api import expect
    from run_campaign import HOST, records

    url = f"{HOST}/odoo/action-772/{patient_id}"
    page.goto(url, wait_until="domcontentloaded")
    expect(page.get_by_role("heading", name=label)).to_be_visible()
    page.reload(wait_until="domcontentloaded")
    expect(page.get_by_role("heading", name=label)).to_be_visible()
    patient, = records(page, "res.partner", [["id", "=", patient_id], ["name", "=", label]],
                       "name is_patient is_company parent_id")
    assert patient["is_patient"] and not patient["is_company"] and not patient["parent_id"]
    for label in ("Razón social", "Nombre de empresa"):
        expect(page.get_by_text(label, exact=True).filter(visible=True)).to_have_count(0)
    return "PASS", f"Paciente sintético {patient_id} persistente por nombre completo, marcado paciente y sin campos de empresa visibles."


def staff_change_history(page):
    from run_campaign import admission_record, open_admission, records

    open_admission(page)
    admission, = admission_record(page, "doctor_responsible_id medical_center_id status")
    changes = records(page, "medical.admission.staff.change", [["admission_id", "=", 1664819]],
                      "old_doctor_id new_doctor_id cause change_date user_id medical_center_id")
    if not changes:
        return "IN_PROGRESS", "Admisión sintética localizada. Falta preparar una reasignación en una atención activa."
    latest = changes[0]
    assert latest["new_doctor_id"] == admission["doctor_responsible_id"]
    assert latest["medical_center_id"] == admission["medical_center_id"]
    assert latest["cause"] and latest["change_date"] and latest["user_id"]
    return "IN_PROGRESS", f"Reasignación {latest['id']} persistente con causa, actor, fecha y médico final. La admisión ya terminó, falta repetir el cambio en estado En Atención."
