"""Dedicated clinical data for functional QA scenarios."""
from catalog_cases import fixture


def ensure_test_patient(page, scenario):
    from run_purchase_batch import get_or_create
    from run_campaign import records

    name = f"QA-RUN MED {scenario} Paciente"
    patient = get_or_create(page, "res.partner", [["name", "=", name]], {
        "name": name, "patient_name": f"QA-RUN MED {scenario}", "last_name": "Paciente",
        "is_patient": True, "is_company": False,
    })
    [saved] = records(page, "res.partner", [["id", "=", patient], ["name", "=", name]],
                      "is_patient is_company")
    assert saved["is_patient"] and not saved["is_company"]
    return patient


def ensure_test_doctor(page, scenario, center, specialty):
    from run_purchase_batch import get_or_create, rpc
    from run_campaign import records

    login = f"qa-run-med-{scenario.lower()}@example.invalid"
    user = get_or_create(page, "res.users", [["login", "=", login]], {
        "login": login, "name": f"QA-RUN MED {scenario}", "center_id": center,
    }) if rpc(page, "res.users", "search", [["login", "=", login]], limit=1) else rpc(
        page, "res.users", "create",
        {"login": login, "name": f"QA-RUN MED {scenario}", "center_id": center, "center_ids": [[6, 0, [center]]]} ,
        context={"no_reset_password": True, "mail_create_nosubscribe": True})
    [account] = records(page, "res.users", [["id", "=", user], ["login", "=", login]], "center_id")
    assert account["center_id"][0] == center
    categories = rpc(page, "employee.category", "search", [["name", "in", ["Doctor", "Médico"]]], limit=2)
    assert len(categories) == 1, "Se requiere una categoría Doctor inequívoca"
    name = f"QA-RUN MED {scenario} Médico"
    employee = get_or_create(page, "hr.employee", [["name", "=", name]], {
        "name": name, "employee_name": f"QA-RUN MED {scenario}", "father_lastname": "Médico",
        "employee_category": categories[0], "is_medical_personnel": True, "user_id": user,
    })
    get_or_create(page, "hr.employee.line", [["employee_id", "=", employee],
                                            ["medical_specialty", "=", specialty]],
                  {"employee_id": employee, "medical_specialty": specialty})
    [saved] = records(page, "hr.employee", [["id", "=", employee]], "employee_category is_medical_personnel user_id")
    assert saved["employee_category"][0] == categories[0] and saved["is_medical_personnel"]
    assert saved["user_id"][0] == user
    return employee


def ensure_positive_amount_treatment(page, scenario):
    from run_campaign import records

    service = fixture(page, "product.product", scenario + " Servicio", type="service", list_price=125,
                      taxes_id=[[6, 0, []]])
    [product] = records(page, "product.product", [["id", "=", service]], "type lst_price")
    assert product["type"] == "service" and product["lst_price"] > 0
    treatment = fixture(page, "medical.treatments", scenario + " Tratamiento", product_id=service)
    [saved] = records(page, "medical.treatments", [["id", "=", treatment]], "product_id")
    assert saved["product_id"][0] == service
    return treatment, service


def ensure_open_admission(page, scenario, center, treatment=None):
    from run_purchase_batch import get_or_create
    from run_campaign import records

    patient = ensure_test_patient(page, scenario)
    kind = fixture(page, "medical.type.admissions", scenario + " Tipo")
    identity = [["patient_id", "=", patient], ["medical_center_id", "=", center],
                ["type_admission_id", "=", kind]]
    module = fixture(page, "medical.assistance.module", scenario + " Módulo", medical_center_id=center)
    values = {"patient_id": patient, "partner_id": patient, "medical_center_id": center,
              "type_admission_id": kind, "assistance_module_id": module}
    if treatment:
        values["treatments_ids"] = [[6, 0, [treatment]]]
    admission = get_or_create(page, "medical.admission", identity, values)
    [saved] = records(page, "medical.admission", identity, "status")
    assert saved["id"] == admission and saved["status"] not in {"Terminado", "Cancelado"}
    return admission, patient, module


def active_attention(page, identifier):
    from run_purchase_batch import rpc
    from run_campaign import records

    [saved] = records(page, "medical.admission", [["id", "=", identifier]], "status patient_id")
    if saved["status"] != "En Atención":
        rpc(page, "medical.admission", "action_attention", [identifier])
    [active] = records(page, "medical.admission", [["id", "=", identifier]], "status date_attention")
    assert active["status"] == "En Atención" and active["date_attention"]
    return active
