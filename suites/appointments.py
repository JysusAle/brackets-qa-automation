"""Synthetic appointment matrix scenarios with isolated resources."""
from datetime import datetime, timedelta, timezone
from time import monotonic
from zoneinfo import ZoneInfo

from catalog_cases import fixture
from fixtures.medical import ensure_test_patient


def appointment_fixture(page, case):
    from run_purchase_batch import get_or_create
    slug = "CIT " + case
    center = fixture(page, "patient.affiliation", "Clínica")
    patient = ensure_test_patient(page, slug)
    specialty = fixture(page, "medical.specialty", "Especialidad", key="QA202612CAT")
    resource = fixture(page, "appointment.resource", slug + " Consultorio",
                       medical_center_id=center, medical_specialties_ids=[[6, 0, [specialty]]])
    kind = fixture(page, "appointment.type", slug + " Tipo", id_medical_appointment=True,
                   medical_center_id=center, schedule_based_on="resources",
                   resource_ids=[[6, 0, [resource]]])
    get_or_create(page, "appointment.type.specialty.capacity",
                  [["appointment_type_id", "=", kind], ["specialty_id", "=", specialty]],
                  {"appointment_type_id": kind, "specialty_id": specialty, "capacity": 1})
    get_or_create(page, "appointment.slot", [["appointment_type_id", "=", kind], ["weekday", "=", "1"]],
                  {"appointment_type_id": kind, "weekday": "1", "start_hour": 10, "end_hour": 11})
    return patient, kind, center, specialty, resource


def appointment_boundaries(page, case):
    from run_purchase_batch import rpc
    from run_campaign import HOST, ROOT, json, records

    patient, kind, center, specialty, resource = appointment_fixture(page, case)
    tz = ZoneInfo("America/Mexico_City")
    today = datetime.now(tz).date()
    monday = today + timedelta(days=7 - today.weekday())
    previous = monday - timedelta(days=14)
    tuesday = monday + timedelta(days=1)
    offclock = datetime.combine(monday, datetime.min.time(), tz).replace(hour=22)
    old = datetime.combine(previous, datetime.min.time(), tz).replace(hour=10)
    before = rpc(page, "calendar.event", "search", [["appointment_type_id", "=", kind]])
    evidence = {}

    def matrix(day):
        start = monotonic()
        result = rpc(page, "appointment.type", "get_slot_matrix_data", kind, day.isoformat(), patient)
        evidence[day.isoformat()] = {"seconds": round(monotonic()-start, 3), "slots": result["slots"]}
        assert result["appointment_type"]["id"] == kind
        assert any(item["id"] == specialty and resource in item["resource_ids"] for item in result["specialties"])
        return result

    valid = matrix(monday)
    choices = [item for item in valid["slots"] if item["is_bookable"] and not item["is_past"]]
    assert choices
    if case in {"CIT-LIM", "CIT-05"}:
        closed = matrix(tuesday)
        assert not any(slot["is_bookable"] for slot in closed["slots"])
        assert all(10 <= datetime.fromisoformat(slot["start"]).replace(tzinfo=timezone.utc).astimezone(tz).hour < 11
                   for slot in choices)
        context = {
            "default_appointment_type_id": kind, "appointment_type_id": kind,
            "start": offclock.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
            "stop": (offclock + timedelta(minutes=15)).astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
            "resource_ids": [resource], "default_medical_specialty_id": specialty, "patient_id": patient,
        }
        try:
            evidence["outside_window_accepted"] = rpc(page, "direct.medical.appointment",
                                                       "check_matrix_slot_availability", context)
        except RuntimeError as error:
            if not any(kind in str(error) for kind in ("ValidationError", "UserError")):
                raise
            evidence["outside_window_accepted"] = False
    if case in {"CIT-LIM", "CIT-04"}:
        past = matrix(previous)
        assert all(slot["is_past"] for slot in past["slots"])
        form = rpc(page, "direct.medical.appointment", "create", {
            "patient_id": patient, "appointment_type_id": kind,
            "appointment_date": old.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
        })
        try:
            rpc(page, "direct.medical.appointment", "create_direct_medical_appointment", [form])
        except RuntimeError as error:
            if "UserError" not in str(error):
                raise
            evidence["past_rejected"] = True
        else:
            evidence["past_rejected"] = False
    if case == "CIT-08":
        matrix(monday)
        matrix(tuesday)
    assert rpc(page, "calendar.event", "search", [["appointment_type_id", "=", kind]]) == before
    (ROOT / "evidence" / f"{case}-slot-matrix.json").write_text(json.dumps(evidence, indent=2) + "\n")
    page.goto(f"{HOST}/odoo/appointment.type/{kind}")
    [saved] = records(page, "appointment.type", [["id", "=", kind]], "medical_center_id resource_ids")
    assert saved["medical_center_id"][0] == center and saved["resource_ids"] == [resource]
    if case == "CIT-08":
        return "IN_PROGRESS", "Se midieron matrices de día abierto y cerrado en el fixture QA. Falta medir la matriz del escenario con citas reales de prueba y recorrer confirmación."
    verdicts = {key: value for key, value in evidence.items() if isinstance(value, bool)}
    return "IN_PROGRESS", f"Límites del turno QA verificados sin guardar citas: {verdicts}. Falta contrastar la reserva y confirmación exigidas en la matriz."
