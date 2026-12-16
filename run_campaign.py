"""Sequential QA runner for registered Brackets cases."""
import argparse
import csv
import json
import os
import subprocess
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from time import monotonic

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parent
HOST = "https://qamxbrackets.asimov.com.mx"
ADMISSION = "/odoo/action-796/1664819"
KEYS = ("QA_DB", "QA_USER", "QA_PASSWORD")


def credentials():
    values = {}
    path = ROOT / ".env"
    if path.exists():
        for line in path.read_text().splitlines():
            key, sep, value = line.partition("=")
            if sep and key.strip() in KEYS:
                values[key.strip()] = value.strip().strip('"').strip("'")
    values.update({key: os.environ[key] for key in KEYS if os.environ.get(key)})
    if values.get("QA_DB") != "mig19_qa_demo" or not all(values.get(k) for k in KEYS):
        raise SystemExit("Se requieren credenciales locales para mig19_qa_demo.")
    return values


def open_admission(page):
    page.goto(HOST + ADMISSION, wait_until="domcontentloaded")
    expect(page.get_by_text("HC17", exact=True)).to_be_visible(timeout=60000)
    expect(page.locator(".o_statusbar_status").first).to_be_visible()


def verify_admission(page):
    for _ in range(2):
        open_admission(page)
        expect(page.get_by_text("2. MXB Chilpancingo", exact=True).first).to_be_visible()
        expect(page.get_by_text("QA-RUN-20261216-P01 Sintetico", exact=False).first).to_be_visible()
    return "IN_PROGRESS", "Paciente sintético, centro y estado persistieron. Falta comparar editabilidad con un usuario de clínica y un estado distinto."


def verify_coordinator(page):
    open_admission(page)
    tab = page.get_by_role("tab", name="Firma del coordinador", exact=True)
    expect(tab).to_be_visible(timeout=30000)
    tab.click()
    fields = {
        key: page.locator(f'.o_field_widget[name="{key}"]').filter(visible=True).first
        for key in ("coordinator_signature", "coordinator_approved",
                    "coordinator_sign_user_id", "coordinator_signed_date")
    }
    for field in fields.values():
        expect(field).to_be_visible()
    signature = fields["coordinator_signature"].locator("img")
    expect(signature.first).to_be_visible()
    expect(fields["coordinator_approved"].locator('input[type="checkbox"]')).to_be_checked()
    for key in ("coordinator_sign_user_id", "coordinator_signed_date"):
        expect(fields[key]).not_to_have_text("")
    return complete_patient_signatures(page)


def draw_signature(page, field, reverse=False):
    field.get_by_text("FIRMA", exact=True).click()
    dialog = page.get_by_role("dialog").filter(visible=True).last
    canvas = dialog.locator("canvas").first
    expect(canvas).to_be_visible()
    box = canvas.bounding_box()
    x = box["x"] + box["width"] * .25
    y = box["y"] + box["height"] * .5
    page.mouse.move(x, y)
    page.mouse.down()
    for dx, dy in ((12, 15), (25, -13), (42, 12), (60, -5), (80, 5)):
        page.mouse.move(x + dx, y + (-dy if reverse else dy), steps=4)
    page.mouse.up()
    dialog.get_by_role("button", name="Adoptar y firmar").click()
    expect(field.locator("img").first).to_be_visible()


def complete_patient_signatures(page):
    tab = page.locator('[name="patient_doctor_signature_tab"]').filter(visible=True).first
    comment = "QA-RUN FIR-03: valoración sintética"
    if not tab.count():
        page.get_by_role("button", name="Terminado", exact=True).filter(visible=True).first.click()
        dialog = page.get_by_role("dialog").filter(visible=True).last
        finish = dialog.get_by_role("button", name="Firmar y completar")
        expect(finish).to_be_visible(timeout=60000)
        field = lambda name: dialog.locator(f'.o_field_widget[name="{name}"]')
        rating = field("patient_rating").locator(".o_priority_star").nth(3)
        rating.click()
        field("patient_rating_comment").locator("textarea").fill(comment)
        draw_signature(page, field("patient_signature"))
        draw_signature(page, field("doctor_signature"), reverse=True)
        finish.click()
        error = page.get_by_role("dialog").filter(has_text="Operación no válida")
        outcome = tab.or_(error).first
        expect(outcome).to_be_visible(timeout=180000)
        if error.is_visible():
            return "IN_PROGRESS", "Odoo rechazó completar la atención: " + error.inner_text()[:500]
    open_admission(page)
    expect(tab).to_be_visible(timeout=60000)
    tab.click()
    for name in ("patient_signature", "doctor_responsible_signature"):
        expect(page.locator(f'.o_field_widget[name="{name}"] img').first).to_be_visible()
    expect(page.get_by_text(comment, exact=True)).to_be_visible()
    expect(page.locator('[name="patient_rating"] .o_priority_star.fa-star')).to_have_count(4)
    response = page.request.post(
        HOST + "/web/dataset/call_kw/ir.attachment/search_read",
        data={"jsonrpc": "2.0", "method": "call", "params": {
            "model": "ir.attachment", "method": "search_read",
            "args": [[["res_model", "=", "medical.admission"], ["res_id", "=", 1664819],
                      ["name", "ilike", "Resumen de atenci"]]],
            "kwargs": {"fields": ["id", "mimetype"], "limit": 2},
        }},
        timeout=60000,
    )
    payload = response.json()
    if "error" in payload:
        return "IN_PROGRESS", "Firmas y valoración persistieron; la consulta del PDF recibió un error RPC."
    files = payload.get("result", [])
    assert len(files) == 1 and files[0]["mimetype"] == "application/pdf", "PDF asociado no único o ausente"
    pdf = page.request.get(f'{HOST}/web/content/{int(files[0]["id"])}?download=true', timeout=60000)
    assert pdf.ok and pdf.body().startswith(b"%PDF-"), "El adjunto no devolvió un PDF válido"
    (ROOT / "evidence/FIR-03-resumen-atencion.pdf").write_bytes(pdf.body())
    return "PASS", "Firmas de coordinador, paciente y médico, decisión Aprobado, valoración de cuatro estrellas y PDF verificados después de reabrir 1664819."


def records(page, model, domain, fields):
    response = page.request.post(
        f"{HOST}/web/dataset/call_kw/{model}/search_read",
        data={"jsonrpc": "2.0", "method": "call", "params": {
            "model": model, "method": "search_read", "args": [domain],
            "kwargs": {"fields": fields.split(), "limit": 3},
        }}, timeout=90000)
    payload = response.json()
    if "error" in payload:
        raise RuntimeError("RPC de lectura " + model + ": " + payload["error"]["data"]["name"])
    return payload["result"]


def admission_record(page, fields, filters=()):
    domain = [["id", "=", 1664819], ["patient_id", "=", 658685], *filters]
    return records(page, "medical.admission", domain, fields)


def persisted_signatures(page):
    open_admission(page)
    tab = page.locator('[name="patient_doctor_signature_tab"]:visible')
    expect(tab).to_be_visible()
    status, _ = verify_coordinator(page)
    assert status == "PASS"
    text = subprocess.check_output(
        ["pdftotext", str(ROOT / "evidence/FIR-03-resumen-atencion.pdf"), "-"], text=True)
    assert "QA-RUN-20261216-P01" in text, "PDF sin paciente de prueba"
    data, = admission_record(page, "patient_signed_date doctor_responsible_signed_date coordinator_signed_date coordinator_sign_user_id patient_rating coordinator_approved")
    assert all(data.values()) and data["patient_rating"] == "4"
    return "PASS", "Admisión 1664819: tres firmas con fechas, aprobación con usuario, cuatro estrellas y comentario persistentes. PDF único asociado con paciente P01 verificado mediante extracción de texto."


def rating_filters(page):
    open_admission(page)
    page.get_by_role("tab", name="Firma del coordinador").click()
    expect(page.locator('[name="coordinator_approved"] input').first).to_be_checked()
    fields = "patient_rating coordinator_approved coordinator_sign_user_id coordinator_signed_date"
    source, = admission_record(page, fields)
    assert source["coordinator_sign_user_id"] and source["coordinator_signed_date"]
    assert source["patient_rating"] == "4" and source["coordinator_approved"]
    for rating, approved, expected in [("4", True, [source]), ("4", False, []), ("3", True, [])]:
        result = admission_record(page, fields, [["patient_rating", "=", rating], ["coordinator_approved", "=", approved]])
        assert result == expected
    return "IN_PROGRESS", "1664819: dominios de cuatro estrellas y aprobado incluyen la ficha. Rechazado y tres estrellas la excluyen. Pendiente comprobar filtros desde el menú de lista."


def corrected_request(page):
    page.goto(HOST + ADMISSION + "/medical.request/1199043")
    expect(page.get_by_text("SA1198039", exact=True).first).to_be_visible(timeout=60000)
    expect(page.locator(".o_statusbar_status .o_arrow_button_current").first).to_have_text("Cancelado")
    expect(page.get_by_text("PSMA-2312288", exact=True)).to_be_visible()
    page.goto(HOST + ADMISSION + "/sale.order/543018")
    expect(page.get_by_text("S542021", exact=True).first).to_be_visible(timeout=60000)
    for transition in ("1.0 -> 2.0", "2.0 -> 1.0"):
        expect(page.get_by_text("Cantidad ordenada: " + transition, exact=False).first).to_be_visible(timeout=30000)
    page.reload()
    order, = records(page, "sale.order", [["id", "=", 543018], ["name", "=", "S542021"]], "amount_total partner_id")
    assert order["partner_id"][0] == 658685 and order["amount_total"] == 0
    line, = records(page, "sale.order.line", [["order_id", "=", 543018], ["display_type", "=", False]], "product_uom_qty qty_invoiced price_total")
    assert line["product_uom_qty"] == line["qty_invoiced"] == 1 and line["price_total"] == 0
    return "IN_PROGRESS", "SA1198039 cancelada, cantidad 1→2→1 y total cero conciliados. Falta confirmar reversión del tratamiento en la admisión."


def closed_admission(page):
    open_admission(page)
    expect(page.locator(".o_statusbar_status .o_arrow_button_current").first).to_have_text("Terminado")
    expect(page.locator('button[name="action_terminated"]:visible')).to_have_count(0)
    data, = admission_record(page, "status sale_ids patient_id medical_center_id")
    assert data["status"] == "Terminado" and data["sale_ids"] == [543018]
    return "IN_PROGRESS", "Cierre y venta única persistentes. Falta comprobar tiempos y rechazo de dependencias incompletas."


from functools import partial

from campaign_suites import GROUPS, inventory_chain, isolated_pos, purchase_supplier_form, supplier_and_receipt, persisted_patient, staff_change_history

from catalog_cases import center_catalog, doctor_catalog, specialty_catalog, resource_schedule

from suites.inventory import measured_transfer
from suites.medical import medical_assignment

from suites.express import express_scenario
from suites.pos import pos_lifecycle
from suites.permissions import admission_editability, authorization_case

from suites.appointments import appointment_boundaries
from suites.attendance import attendance_roundtrip

HANDLERS = {
    **{key: partial(attendance_roundtrip, case=key) for key in ("ASI", "ASI-02")},
    **{key: partial(appointment_boundaries, case=key) for key in ("CIT-LIM", "CIT-04", "CIT-05", "CIT-08")},
    **{key: partial(authorization_case, case=key) for key in ("PER", "PER-02", "PER-03", "INV-06")},
    "CFG": partial(center_catalog, case="CFG"),
    "CTR": partial(center_catalog, case="CTR"),
    "CFG-02": partial(center_catalog, case="CFG-02"),
    "ESP": specialty_catalog, "ESP-02": specialty_catalog,
    "MED": partial(medical_assignment, case="MED"), "MED-02": partial(medical_assignment, case="MED-02"),
    "REC": resource_schedule, "RES-01": resource_schedule,
    "PAC": partial(persisted_patient, patient_id=658685, label="Paciente QA-RUN-20261216-P01 Sintetico"),
    "PAC-02": partial(persisted_patient, patient_id=658689, label="Paciente QA-RUN-20261216-P02 Sintetico"),
    "ADM": admission_editability, "ADM-02": admission_editability, "FIR-03": verify_coordinator, "FIR": persisted_signatures,
    "FIR-02": persisted_signatures, "APR-03": rating_filters, "FIN": closed_admission,
    "EXP-02": corrected_request, "COM": supplier_and_receipt, "COM-02": purchase_supplier_form,
    "ASG": partial(medical_assignment, case="ASG"), "ASG-02": partial(medical_assignment, case="ASG-02"),
    "CAJ": partial(pos_lifecycle, close=True), "CAJ-02": pos_lifecycle,
    **{key: partial(express_scenario, case=key) for key in ("EXP-03", "INS", "INV-02", "INV-03")}, "TRA": partial(measured_transfer, case="TRA"),
    "INV-04": partial(measured_transfer, case="INV-04"), "SAL": partial(measured_transfer, case="SAL"), "RUT": partial(measured_transfer, case="RUT"),
}
SUITES = {suite: {key: HANDLERS[key] for key in ids.split() if key in HANDLERS}
          for suite, ids in GROUPS.items()}


# These handlers read the final records. They do not execute the original movement.
REPLAY_ONLY = {"TRA", "SAL", "INV-04"}


def fully_measured(key, attempt):
    return attempt.get("status") == "PASS" and (
        key not in REPLAY_ONLY or "stock-measurements.json" in attempt.get("result", "")
    )


def record_metrics(progress, rows, registered):
    functional = Counter(row["estado"] for row in rows.values())
    attempts = progress["campaign_runner"]["results"]
    for key, attempt in attempts.items():
        status = attempt["status"]
        if key in rows and rows[key]["estado"] not in {"PASS", "FAIL"} and status != rows[key]["estado"]:
            functional[rows[key]["estado"]] -= 1
            functional[status] += 1
    validated = {key for key, attempt in attempts.items() if fully_measured(key, attempt)}
    progress["coverage_metrics"] = {
        "defined": len(rows),
        "automation_missing": len(rows.keys() - registered),
        "automation_partial": len(registered - validated),
        "automation_complete": len(registered & validated),
        "functional_complete": functional["PASS"] + functional["FAIL"],
        "functional_status": {key: functional[key] for key in
                              ("PASS", "FAIL", "BLOCKED", "ERROR", "NOT_RUN", "IN_PROGRESS")},
    }


def save_progress(progress):
    path = ROOT / "progress.json"
    temporary = path.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(progress, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def report(browser):
    subprocess.run([sys.executable, str(ROOT / "utils/generate_report.py")], check=True, cwd=ROOT)
    page = browser.new_page()
    try:
        page.goto((ROOT / "reports/results.html").as_uri())
        page.pdf(path=ROOT / "reports/reporte_qa.pdf", format="A4", print_background=True)
    finally:
        page.close()


def authenticate(browser, cfg):
    context = browser.new_context(no_viewport=True)
    try:
        page = context.new_page()
        page.set_default_timeout(30000)
        page.goto(f"{HOST}/web/login?db={cfg['QA_DB']}")
        page.get_by_label("Correo electrónico").fill(cfg["QA_USER"])
        page.get_by_label("Contraseña").fill(cfg["QA_PASSWORD"])
        page.get_by_role("button", name="Iniciar sesión").click()
        page.wait_for_url(f"{HOST}/odoo**", timeout=60000)
        return page
    except Exception:
        context.close()
        raise


def persist_case(progress, rows, key, state):
    case = next(item for item in progress["case_statuses"] if item["id"] == key)
    previous = rows[key]["estado"]
    if previous not in {"PASS", "FAIL"} or state["status"] in {"PASS", "FAIL"}:
        previous_evidence = rows[key]["evidencias"].split("; ")
        evidence = "; ".join(dict.fromkeys(filter(None, [*previous_evidence, state.get("evidence")])))
        rows[key].update(estado=state["status"], resultado_obtenido=state["result"], evidencias=evidence)
        case.update(status=state["status"], result=state["result"], evidence=evidence)
    record_metrics(progress, rows, set(HANDLERS))
    counts = progress["coverage_metrics"]["functional_status"]
    for status, key in {"PASS": "passed", "FAIL": "failed", "BLOCKED": "blocked",
                        "NOT_RUN": "not_run", "ERROR": "errors", "IN_PROGRESS": "in_progress"}.items():
        progress[key] = counts[status]
    progress["executed"] = counts["PASS"] + counts["FAIL"]
    progress["attempted"] = len(rows) - counts["NOT_RUN"] - counts["BLOCKED"]
    progress["updated_at"] = datetime.now(timezone.utc).isoformat()
    temporary = ROOT / "results/test_cases.csv.tmp"
    with temporary.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=next(iter(rows.values())).keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows.values())
    temporary.replace(ROOT / "results/test_cases.csv")
    save_progress(progress)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--pending", action="store_true", help="Excluir PASS y FAIL concluyentes")
    selection.add_argument("--all", action="store_true", help="Incluir casos ya ejecutados")
    selection.add_argument("--resume", action="store_true", help="Retomar la cola guardada")
    parser.add_argument("--suite", choices=GROUPS, action="append")
    parser.add_argument("--case", action="append")
    parser.add_argument("--list", action="store_true", help="Listar cobertura sin iniciar sesión")
    parser.add_argument("--headed", action="store_true", help="Chromium visible, modo predeterminado")
    parser.add_argument("--slow-mo", type=int, default=100)
    parser.add_argument("--continue-on-failure", action="store_true")
    parser.add_argument("--report", action="store_true", help="Generar informes al finalizar")
    args = parser.parse_args()
    if args.slow_mo < 0:
        parser.error("--slow-mo debe ser no negativo")
    with (ROOT / "results/test_cases.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = {row["id"]: row for row in csv.DictReader(stream)}
    ordered = [key for suite in GROUPS.values() for key in suite.split()]
    if len(ordered) != len(set(ordered)) or set(ordered) != set(rows) or set(HANDLERS) - set(rows):
        parser.error(f"Clasificación de suites inválida. Sin grupo: {sorted(set(rows)-set(ordered))}. Fuera de matriz: {sorted(set(ordered)-set(rows))}")
    if args.case and set(args.case) - rows.keys():
        parser.error("Hay identificadores de caso desconocidos")
    progress = json.loads((ROOT / "progress.json").read_text())
    runner = progress.setdefault("campaign_runner", {})
    results = runner.setdefault("results", {})
    selected = [key for suite, members in GROUPS.items() for key in members.split()
                if (not args.suite or suite in args.suite) and (not args.case or key in args.case)]
    if args.resume:
        selected = [key for key in runner.get("queue", []) if key in selected]
    elif args.pending:
        selected = [key for key in selected if rows[key]["estado"] not in {"PASS", "FAIL"}]
    missing = [key for key in selected if key not in HANDLERS]
    queue = [key for key in selected if key in HANDLERS]
    complete = {key for key in HANDLERS if fully_measured(key, results.get(key, {}))}
    print(f"Matriz: {len(rows)}. Registrados: {len(HANDLERS)}. Completos verificados: {len(complete)}. "
          f"Parciales o sin validar: {len(HANDLERS)-len(complete)}. Sin implementación: {len(rows)-len(HANDLERS)}.")
    print(f"Selección: {len(selected)}. Ejecutables: {len(queue)}. Sin implementación en selección: {len(missing)}.")
    if missing:
        print("Sin implementación:", " ".join(missing))
    if args.list:
        for name, ids in GROUPS.items():
            print(f"{name}: " + " ".join(key + ("*" if key in HANDLERS else "") for key in ids.split()))
        return 0
    runner["queue"] = queue.copy()
    runner["unimplemented_pending"] = [key for key in ordered if key not in HANDLERS
                                       and rows[key]["estado"] not in {"PASS", "FAIL"}]
    record_metrics(progress, rows, set(HANDLERS))
    save_progress(progress)
    if not queue:
        return 2 if missing else 0
    cfg = credentials()
    run_counts = Counter()
    started_run = monotonic()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=False, slow_mo=args.slow_mo, args=["--start-maximized"])
        page = authenticate(browser, cfg)
        for index, key in enumerate(queue, 1):
            print(f"[{index}/{len(queue)}] {key} | {rows[key]['requisito']}", flush=True)
            started = monotonic()
            state = {"id": key, "status": "IN_PROGRESS", "started_at": datetime.now(timezone.utc).isoformat()}
            results[key] = state
            save_progress(progress)
            try:
                if page.is_closed() or "/web/login" in page.url:
                    page = authenticate(browser, cfg)
                status, outcome = HANDLERS[key](page)
            except Exception as exc:
                detail = str(exc).splitlines()
                status, outcome = "ERROR", f"{type(exc).__name__}: {detail[0][:180] if detail else 'validación incompleta'}"
            screenshot = ROOT / "evidence/screenshots" / f"{key}-runner-{datetime.now(timezone.utc):%Y%m%dT%H%M%S%fZ}.png"
            try:
                if page.url.startswith(HOST + "/odoo"):
                    page.screenshot(path=screenshot, timeout=10000,
                                    mask=[page.locator(".o_field_many2one"), page.locator(".o-mail-Chatter"),
                                          page.locator("input"), page.locator(".modal img")])
                    state["evidence"] = str(screenshot.relative_to(ROOT))
            except Exception:
                print(f"{key} | captura no disponible", flush=True)
            state.update(status=status, result=outcome, seconds=round(monotonic() - started, 2))
            runner["queue"].remove(key)
            run_counts[status] += 1
            persist_case(progress, rows, key, state)
            print(f"{key} | {status} | {state['seconds']} s | {outcome}", flush=True)
            if status in {"ERROR", "FAIL"} and not args.continue_on_failure:
                break
        if args.report:
            report(browser)
        browser.close()
    runner["last_execution"] = {"counts": dict(run_counts), "seconds": round(monotonic()-started_run, 2)}
    save_progress(progress)
    print(f"Ejecutados: {sum(run_counts.values())}. Resultados: {dict(run_counts)}. Sin implementación: {len(missing)}.", flush=True)
    return 1 if run_counts["ERROR"] or run_counts["FAIL"] else 2 if missing else 0


if __name__ == "__main__":
    raise SystemExit(main())
