"""Attendance checks on separate synthetic employees per scenario."""
from datetime import datetime, timedelta, timezone

from catalog_cases import fixture


def attendance_roundtrip(page, case):
    from playwright.sync_api import expect
    from run_campaign import HOST, records
    from run_purchase_batch import get_or_create, rpc

    employee = fixture(page, "hr.employee", case + " Asistencia", is_medical_personnel=False)
    scope = [["employee_id", "=", employee]]
    rows = records(page, "hr.attendance", scope, "check_in check_out worked_hours")
    assert len(rows) <= 1, "Más de una asistencia para el empleado exclusivo de este escenario"
    if rows:
        check_in = datetime.fromisoformat(rows[0]["check_in"])
        attendance = rows[0]["id"]
    else:
        check_in = (datetime.now(timezone.utc) - timedelta(days=1)).replace(microsecond=0, tzinfo=None)
        attendance = get_or_create(page, "hr.attendance", scope,
                                   {"employee_id": employee, "check_in": str(check_in)})
    expected = check_in + timedelta(hours=4)
    if not rows or not rows[0]["check_out"]:
        try:
            rpc(page, "hr.attendance", "write", [attendance],
                {"check_out": str(check_in - timedelta(minutes=1))})
        except RuntimeError as error:
            if "ValidationError" not in str(error):
                raise
        else:
            return "FAIL", f"La asistencia sintética {attendance} aceptó una salida anterior a la entrada."
        [open_record] = records(page, "hr.attendance", scope, "check_out")
        assert not open_record["check_out"]
        rpc(page, "hr.attendance", "write", [attendance], {"check_out": str(expected)})
    page.goto(f"{HOST}/odoo/hr.attendance/{attendance}")
    expect(page.locator('.o_field_widget[name="employee_id"]:visible').first).to_be_visible(timeout=20000)
    page.reload(wait_until="domcontentloaded")
    [saved] = records(page, "hr.attendance", scope, "employee_id check_in check_out worked_hours")
    assert saved["id"] == attendance and saved["employee_id"][0] == employee
    assert datetime.fromisoformat(saved["check_in"]) == check_in
    assert datetime.fromisoformat(saved["check_out"]) == expected and saved["worked_hours"] == 4
    return "PASS", f"Asistencia {attendance} del empleado sintético {employee}: entrada y salida posterior persistentes, 4 horas."
