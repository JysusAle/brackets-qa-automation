"""Functional doctor assignment on dedicated admissions."""
from catalog_cases import fixture
from fixtures.medical import active_attention, ensure_open_admission, ensure_positive_amount_treatment, ensure_test_doctor


def wizard(page, admission, appointment_center, subject, previous, reason):
    from run_purchase_batch import rpc
    return rpc(page, "change.medical.personel", "create", {
        "admission_id": admission, "medical_center_id": appointment_center,
        "new_doctor_responsible_id": subject, "old_doctor_responsible_id": previous,
        "cause": reason,
    })


def medical_assignment(page, case):
    from run_purchase_batch import rpc
    from run_campaign import HOST, records

    scope = "ASIGNACION-" + case
    center = fixture(page, "patient.affiliation", "Clínica")
    treatment, _ = ensure_positive_amount_treatment(page, scope)
    specialty = fixture(page, "medical.specialty", scope + " Especialidad", key="QA202612-" + case,
                        treatments_ids=[[6, 0, [treatment]]])
    original = ensure_test_doctor(page, scope + "-A", center, specialty)
    target = ensure_test_doctor(page, scope + "-B", center, specialty)
    other = fixture(page, "hr.employee", scope + " No doctor", is_medical_personnel=False)
    admission, patient, _ = ensure_open_admission(page, scope + "-" + case, center, treatment)
    domain = [["id", "=", admission], ["patient_id", "=", patient]]
    reason = "QA-RUN " + case + " cambio con causa"
    change_domain = [["admission_id", "=", admission], ["cause", "=", reason]]
    [before] = records(page, "medical.admission", domain, "doctor_responsible_id status")
    previous = before["doctor_responsible_id"]
    if not previous:
        handle = wizard(page, admission, center, original, False, "QA-RUN asignación inicial " + case)
        rpc(page, "change.medical.personel", "action_change", [handle])
    active_attention(page, admission)
    [before] = records(page, "medical.admission", domain, "doctor_responsible_id status")
    old_id = before["doctor_responsible_id"][0]
    if case in {"MED", "MED-02"}:
        handle = wizard(page, admission, center, target, old_id, reason)
        [options] = records(page, "change.medical.personel", [["id", "=", handle]], "eligible_doctor_ids")
        assert target in options["eligible_doctor_ids"] and other not in options["eligible_doctor_ids"]
        employees = records(page, "hr.employee", [["id", "in", [original, target]]],
                            "is_medical_personnel employee_category hr_employee_line_ids")
        assert len(employees) == 2 and all(row["is_medical_personnel"] and row["employee_category"]
                                          and row["hr_employee_line_ids"] for row in employees)
        page.goto(f"{HOST}/odoo/medical.admission/{admission}")
        return "PASS", f"Selector real de reasignación de {admission} incluye médico QA elegible y excluye empleado no médico. Categoría y especialidad persistentes."
    history = records(page, "medical.admission.staff.change", change_domain,
                      "old_doctor_id new_doctor_id user_id change_date")
    if not history:
        assert old_id == original
        handle = wizard(page, admission, center, target, old_id, reason)
        if case == "ASG-02":
            busy, _, _ = ensure_open_admission(page, scope + "-OCUPADO", center, treatment)
            [busy_state] = records(page, "medical.admission", [["id", "=", busy]], "status doctor_responsible_id")
            if not busy_state["doctor_responsible_id"]:
                rpc(page, "change.medical.personel", "action_change",
                    [wizard(page, busy, center, target, False, "QA-RUN médico ocupado")])
            try:
                rpc(page, "change.medical.personel", "action_change", [handle])
            except RuntimeError as error:
                if "ValidationError" not in str(error):
                    raise
            else:
                return "FAIL", "El asistente aceptó reasignar a un médico ocupado en otra admisión sintética."
            [unchanged] = records(page, "medical.admission", domain, "doctor_responsible_id")
            assert unchanged["doctor_responsible_id"][0] == original
            rpc(page, "medical.admission", "write", [busy], {"reason_cancellation": "QA-RUN fin del escenario de médico ocupado"})
            rpc(page, "medical.admission", "action_cancelled", [busy])
        rpc(page, "change.medical.personel", "action_change", [handle])
    page.goto(f"{HOST}/odoo/medical.admission/{admission}")
    [after] = records(page, "medical.admission", domain, "doctor_responsible_id status")
    [audit] = records(page, "medical.admission.staff.change", change_domain,
                      "old_doctor_id new_doctor_id user_id change_date")
    assert after["status"] == "En Atención" and after["doctor_responsible_id"][0] == target
    assert audit["old_doctor_id"][0] == original and audit["new_doctor_id"][0] == target
    assert audit["user_id"] and audit["change_date"]
    return "PASS", f"Admisión {admission} permanece En Atención con el mismo paciente. Médico {original}→{target}. Causa, actor y fecha guardados."
