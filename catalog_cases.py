"""Catalog tests against dedicated QA records in Odoo."""
from playwright.sync_api import expect

PREFIX = "QA-RUN CAT 202612"


def fixture(page, model, suffix, **values):
    from run_purchase_batch import get_or_create

    name = f"{PREFIX} {suffix}"
    return get_or_create(page, model, [["name", "=", name]], {"name": name, **values})


def visible_form(page, model, identifier, suffix):
    from run_campaign import HOST

    page.goto(f"{HOST}/odoo/{model}/{identifier}", wait_until="domcontentloaded")
    heading = page.get_by_text(f"{PREFIX} {suffix}", exact=True).filter(visible=True)
    name = page.locator('.o_field_widget[name="name"] input:visible')
    expect(heading.or_(name).first).to_be_visible(timeout=20000)


def center_catalog(page, case):
    from run_campaign import records
    from run_purchase_batch import rpc

    center = fixture(page, "patient.affiliation", "Clínica")
    category = fixture(page, "product.category", "Categoría")
    route = fixture(page, "stock.route", "Ruta")
    module = fixture(page, "medical.assistance.module", "Módulo", medical_center_id=center,
                     route_id=route, category_ids=[[6, 0, [category]]])
    visible_form(page, "medical.assistance.module", module, "Módulo")
    page.reload(wait_until="domcontentloaded")
    data, = records(page, "medical.assistance.module",
                    [["id", "=", module], ["name", "=", PREFIX + " Módulo"]],
                    "medical_center_id route_id category_ids")
    assert data["medical_center_id"][0] == center
    assert data["route_id"][0] == route and data["category_ids"] == [category]
    if case == "CTR":
        options = rpc(page, "patient.affiliation", "name_search", name=PREFIX + " Clínica",
                      domain=[["id", "=", center]], operator="=", limit=2)
        assert [item[0] for item in options] == [center]
    return "PASS", f"Centro QA {center} y módulo {module} asociados. Ruta {route} y categoría {category} persistentes."


def specialty_catalog(page):
    from run_campaign import records
    from run_purchase_batch import get_or_create, rpc

    center = fixture(page, "patient.affiliation", "Clínica")
    specialty = fixture(page, "medical.specialty", "Especialidad", key="QA202612CAT")
    service = fixture(page, "product.product", "Servicio", type="service", list_price=125)
    treatment = fixture(page, "medical.treatments", "Tratamiento", product_id=service)
    turn = fixture(page, "appointment.type", "Tipo", id_medical_appointment=True,
                   medical_center_id=center, treatment_id=treatment)
    get_or_create(page, "appointment.type.specialty.capacity",
                  [["appointment_type_id", "=", turn], ["specialty_id", "=", specialty]],
                  {"appointment_type_id": turn, "specialty_id": specialty, "capacity": 1})
    data, = records(page, "appointment.type", [["id", "=", turn]],
                    "medical_specialty_ids treatment_id")
    assert data["medical_specialty_ids"] == [specialty] and data["treatment_id"][0] == treatment
    material, = records(page, "product.product", [["default_code", "=", "QA-RUN STOCK COBERTURA"]],
                        "uom_id")
    supplies = [["treatment_id", "=", treatment], ["product_id", "=", material["id"]]]
    existing = rpc(page, "medical.treatments.supplies", "search", supplies)
    if existing:
        rpc(page, "medical.treatments.supplies", "unlink", existing)
    line, = records(page, "medical.treatments", [["id", "=", treatment]], "product_id supplies_lines_ids")
    assert line["product_id"][0] == service and not line["supplies_lines_ids"]
    supply = get_or_create(page, "medical.treatments.supplies", supplies,
                           {"treatment_id": treatment, "product_id": material["id"],
                            "product_uom_id": material["uom_id"][0], "product_qty": 1})
    visible_form(page, "medical.treatments", treatment, "Tratamiento")
    page.reload(wait_until="domcontentloaded")
    line, = records(page, "medical.treatments", [["id", "=", treatment]], "product_id supplies_lines_ids")
    assert line["product_id"][0] == service and line["supplies_lines_ids"] == [supply]
    return "PASS", f"Tipo {turn} vincula especialidad {specialty} y tratamiento {treatment}. Servicio {service} persiste con cero y un insumo QA."


def doctor_catalog(page):
    from run_campaign import records
    from run_purchase_batch import get_or_create, rpc

    specialty = fixture(page, "medical.specialty", "Especialidad", key="QA202612CAT")
    category = rpc(page, "employee.category", "search", [["name", "in", ["Doctor", "Médico"]]], limit=2)
    if len(category) != 1:
        return "BLOCKED", "El catálogo no identifica una categoría Doctor única para preparar la ficha QA."
    doctor = fixture(page, "hr.employee", "Profesional", is_medical_personnel=True,
                     employee_category=category[0], employee_name=PREFIX, father_lastname="Profesional")
    other = fixture(page, "hr.employee", "No médico", is_medical_personnel=False)
    get_or_create(page, "hr.employee.line", [["employee_id", "=", doctor],
                                             ["medical_specialty", "=", specialty]],
                  {"employee_id": doctor, "medical_specialty": specialty})
    visible_form(page, "hr.employee", doctor, "Profesional")
    page.reload(wait_until="domcontentloaded")
    row, = records(page, "hr.employee", [["id", "=", doctor]],
                   "is_medical_personnel employee_category hr_employee_line_ids")
    assert row["is_medical_personnel"] and row["employee_category"][0] == category[0]
    [line] = records(page, "hr.employee.line", [["id", "in", row["hr_employee_line_ids"]]], "medical_specialty")
    assert line["medical_specialty"][0] == specialty
    domain = [["id", "in", [doctor, other]], ["is_medical_personnel", "=", True]]
    assert rpc(page, "hr.employee", "search", domain) == [doctor]
    return "IN_PROGRESS", f"Profesional {doctor} conserva categoría y especialidad. El filtro de personal médico excluye {other}. Falta verificar elegibilidad en el selector de asignación."


def resource_schedule(page):
    from datetime import datetime, timedelta
    from zoneinfo import ZoneInfo

    from run_campaign import records
    from run_purchase_batch import get_or_create, rpc

    center = fixture(page, "patient.affiliation", "Clínica")
    specialty = fixture(page, "medical.specialty", "Especialidad", key="QA202612CAT")
    resource = fixture(page, "appointment.resource", "Consultorio", medical_center_id=center, medical_specialties_ids=[[6, 0, [specialty]]])
    kind = fixture(page, "appointment.type", "Horario", id_medical_appointment=True,
                   medical_center_id=center, schedule_based_on="resources", resource_ids=[[6, 0, [resource]]])
    get_or_create(page, "appointment.type.specialty.capacity",
                  [["appointment_type_id", "=", kind], ["specialty_id", "=", specialty]],
                  {"appointment_type_id": kind, "specialty_id": specialty, "capacity": 1})
    get_or_create(page, "appointment.slot", [["appointment_type_id", "=", kind], ["weekday", "=", "1"]],
                  {"appointment_type_id": kind, "weekday": "1", "start_hour": 10, "end_hour": 11})
    today = datetime.now(ZoneInfo("America/Mexico_City")).date()
    monday = today + timedelta(days=7 - today.weekday())
    tuesday = monday + timedelta(days=1)
    positive = rpc(page, "appointment.type", "get_slot_matrix_data", kind, monday.isoformat(), 658685)
    negative = rpc(page, "appointment.type", "get_slot_matrix_data", kind, tuesday.isoformat(), 658685)
    assert positive["appointment_type"]["id"] == kind
    [capacity] = positive["specialties"]
    assert capacity["id"] == specialty and capacity["resource_ids"] == [resource]
    tz = ZoneInfo(positive["appointment_type"]["timezone"])
    from datetime import timezone

    intervals = [
        tuple(datetime.fromisoformat(slot[key]).replace(tzinfo=timezone.utc).astimezone(tz)
              for key in ("start", "stop"))
        for slot in positive["slots"] if slot["is_bookable"] and not slot["is_past"]
    ]
    assert intervals and not any(slot["is_bookable"] for slot in negative["slots"])
    assert all(start.date() == monday and start.hour == 10 and stop.hour * 60 + stop.minute <= 660
               for start, stop in intervals)
    visible_form(page, "appointment.type", kind, "Horario")
    saved, = records(page, "appointment.type", [["id", "=", kind]], "resource_ids medical_center_id")
    assert saved["medical_center_id"][0] == center and saved["resource_ids"] == [resource]
    return "PASS", f"Matriz del tipo {kind}: {len(intervals)} slots el lunes entre 10 y 11, ninguno el martes. Centro {center}, recurso {resource} y especialidad {specialty} verificados."
