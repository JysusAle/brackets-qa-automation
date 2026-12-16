"""Separate browser contexts for explicitly provisioned QA role accounts."""
import os
from contextlib import contextmanager



@contextmanager
def ensure_authorized_test_user(page, role):
    from run_campaign import authenticate, credentials

    login = os.getenv(f"QA_ROLE_{role}_USER")
    password = os.getenv(f"QA_ROLE_{role}_PASSWORD")
    if not login or not password:
        yield None
        return
    cfg = credentials()
    if cfg["QA_USER"] == login:
        yield None
        return
    cfg.update(QA_USER=login, QA_PASSWORD=password)
    role_page = authenticate(page.context.browser, cfg)
    try:
        yield role_page
    finally:
        role_page.context.close()


def authorization_case(page, case):
    from run_campaign import HOST, records
    from run_purchase_batch import rpc

    capability = "UNAUTHORIZED" if case in {"PER", "PER-02"} else "CLINIC"
    with ensure_authorized_test_user(page, capability) as role:
        if role is None:
            return "BLOCKED", f"Faltan credenciales separadas de la cuenta de prueba QA_ROLE_{capability}."
        listed = records(page, "medical.admission", [["patient_id.name", "ilike", "QA-RUN MED"]],
                         "patient_id medical_center_id doctor_responsible_id status")
        if not listed:
            return "BLOCKED", "Falta una admisión sintética preparada en un centro ajeno al rol."
        centers = {item["medical_center_id"][0] for item in listed}
        session = role.request.post(f"{HOST}/web/session/get_session_info",
                                    data={"jsonrpc": "2.0", "method": "call", "params": {}}).json()["result"]
        [user] = records(role, "res.users", [["id", "=", session["uid"]]], "center_id center_ids")
        active = user["center_id"][0] if user["center_id"] else False
        foreign = [item for item in listed if item["medical_center_id"][0] != active]
        if not foreign:
            return "BLOCKED", "Falta una admisión QA en un centro distinto al activo del rol."
        row = foreign[0]
        model = "medical.admission"
        identifier = row["id"]
        if case == "INV-06":
            stock = records(page, "stock.picking", [["origin", "ilike", "QA-RUN INV MEDICION"]],
                            "name")
            if not stock or not active or active not in centers:
                return "BLOCKED", "Falta un traslado QA cuya clínica de origen pueda cotejarse con el centro activo."
            return "IN_PROGRESS", "Traslados sintéticos identificados. Falta verificar que la ubicación tenga una clínica privada explícita."
        def access(operation, *args):
            try:
                return rpc(role, model, operation, *args)
            except RuntimeError as error:
                if "AccessError" not in str(error):
                    raise
                return []
        visible = access("search", [["id", "=", identifier]])
        direct = access("read", [identifier], ["id"])
        if visible or direct:
            return "FAIL", f"El rol de prueba pudo consultar la admisión sintética {identifier} de otro centro."
        if case == "PER-03":
            own = [item for item in listed if item["medical_center_id"][0] == active]
            if not own:
                return "BLOCKED", "El rol no puede comprobar el turnero sin una admisión QA en su centro."
            allowed = rpc(role, model, "search", [["id", "=", own[0]["id"]]])
            assert allowed == [own[0]["id"]]
            return "IN_PROGRESS", "El rol clínico ve su admisión y el servidor deniega la del otro centro. Falta aceptar un turno desde el asistente."
        page.goto(f"{HOST}/odoo/medical.admission/{identifier}")
        return "IN_PROGRESS", "Acceso directo y búsqueda denegados para la admisión QA ajena. Falta confirmar aislamiento del stock asociado."


def admission_editability(page):
    from catalog_cases import fixture
    from fixtures.medical import active_attention, ensure_open_admission
    from run_campaign import HOST, records
    from playwright.sync_api import expect

    center = fixture(page, "patient.affiliation", "Clínica")
    draft, draft_patient, _ = ensure_open_admission(page, "ADM-LECTURA", center)
    active, active_patient, _ = ensure_open_admission(page, "ADM-ACTIVA", center)
    active_attention(page, active)

    def form_permissions(browser_page, identifier, patient, status):
        [row] = records(browser_page, "medical.admission", [["id", "=", identifier],
                                                            ["patient_id", "=", patient]], "medical_center_id status")
        assert row["medical_center_id"][0] == center and row["status"] == status
        browser_page.goto(f"{HOST}/odoo/medical.admission/{identifier}")
        field = browser_page.locator('.o_field_widget[name="doctor_responsible_id"]:visible').first
        expect(browser_page.get_by_text("Médico responsable", exact=True).filter(visible=True).first).to_be_visible(timeout=20000)
        return field.locator("input:not([readonly]):not([disabled])").count() > 0

    [initial] = records(page, "medical.admission", [["id", "=", draft]], "status")
    assert initial["status"] == "Registrado"
    admin_draft = form_permissions(page, draft, draft_patient, "Registrado")
    admin_active = form_permissions(page, active, active_patient, "En Atención")
    assert not admin_active, "Médico responsable editable durante una atención activa"
    with ensure_authorized_test_user(page, "CLINIC") as role:
        if role is None:
            return "BLOCKED", f"Admisiones {draft} y {active} listas. Estado comparado con administrador; falta cuenta clínica QA separada para el centro {center}."
        role_draft = form_permissions(role, draft, draft_patient, "Registrado")
        role_active = form_permissions(role, active, active_patient, "En Atención")
        if role_active or (role_draft and not admin_draft):
            return "FAIL", "El perfil clínico permite editar al médico responsable en un estado o perfil restringido."
        return "PASS", f"Paciente y centro verificados en ambas admisiones. Edición registrado/activo: administrador {admin_draft}/{admin_active}, clínica {role_draft}/{role_active}."
