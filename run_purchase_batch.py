"""Exercise the QA supplier and purchase receipt in one visible browser session."""
import json
from collections import Counter
from decimal import Decimal
from time import monotonic

from run_campaign import HOST, ROOT, credentials, expect, records, save_progress, sync_playwright

TOKEN = "QA-RUN STOCK COBERTURA"
REFERENCE = "QA-RUN COMPRA COBERTURA 01"


def rpc(page, model, method, *args, **kwargs):
    response = page.request.post(
        f"{HOST}/web/dataset/call_kw/{model}/{method}",
        data={"jsonrpc": "2.0", "method": "call",
              "params": {"model": model, "method": method, "args": args, "kwargs": kwargs}},
        timeout=90000,
    ).json()
    if "error" in response:
        raise RuntimeError(f'{model}.{method}: {response["error"]["data"]["name"]}')
    return response.get("result")


def get_or_create(page, model, domain, values):
    ids = rpc(page, model, "search", domain, limit=2)
    assert len(ids) <= 1, f"Registro de prueba duplicado en {model}"
    return ids[0] if ids else rpc(page, model, "create", values)


def purchase(page, product, company, supplier):
    central, = records(page, "stock.location", [["name", "=", TOKEN + " Central"],
                                               ["company_id", "=", company]], "name")
    incoming = records(page, "stock.picking.type", [["code", "=", "incoming"],
                                                   ["company_id", "=", company]], "code")[0]
    domain = [["company_id", "=", company], ["partner_ref", "=", REFERENCE],
              ["partner_id", "=", supplier]]

    def balance():
        return sum(Decimal(str(quant["quantity"])) for quant in records(
            page, "stock.quant", [["product_id", "=", product], ["location_id", "=", central["id"]]],
            "quantity"))

    order = get_or_create(page, "purchase.order", domain, {
        "company_id": company, "partner_id": supplier, "partner_ref": REFERENCE,
        "picking_type_id": incoming["id"],
        "order_line": [[0, 0, {"product_id": product, "product_qty": 2, "price_unit": 12.50,
                               "tax_ids": [[6, 0, []]]}]],
    })
    baseline = balance()
    source, = records(page, "purchase.order", domain, "name state picking_ids amount_total order_line")
    if source["state"] in {"draft", "sent"}:
        rpc(page, "purchase.order", "button_confirm", [order], context={"mail_notrack": True,
                                                                       "mail_create_nosubscribe": True})
    source, = records(page, "purchase.order", domain, "name state picking_ids amount_total order_line")
    assert source["state"] == "purchase", f"Compra pendiente de confirmación: {source['state']}"
    picking, = source["picking_ids"]
    receipt, = records(page, "stock.picking", [["id", "=", picking]], "state move_ids origin")
    assert receipt["origin"] == source["name"] and len(receipt["move_ids"]) == 1
    if receipt["state"] != "done":
        move, = receipt["move_ids"]
        rpc(page, "stock.picking", "write", [picking], {"location_dest_id": central["id"]})
        rpc(page, "stock.move", "write", [move], {"location_dest_id": central["id"],
                                                  "quantity": 2, "picked": True})
        rpc(page, "stock.picking", "button_validate", [picking], context={"skip_sms": True})
        assert balance() == baseline + 2, "Recepción no incrementó Central en dos unidades"
    page.goto(f"{HOST}/odoo/stock.picking/{picking}")
    receipt, = records(page, "stock.picking", [["id", "=", picking]], "state location_dest_id move_ids")
    line, = records(page, "purchase.order.line", [["id", "in", source["order_line"]]],
                    "product_id product_qty qty_received price_unit")
    assert receipt["state"] == "done" and receipt["location_dest_id"][0] == central["id"]
    assert line["product_id"][0] == product and line["product_qty"] == line["qty_received"] == 2
    assert Decimal(str(line["price_unit"])) == Decimal("12.50")
    assert Decimal(str(source["amount_total"])) == Decimal("25")
    assert balance() == 5, "Central debe conservar 3 unidades previas y 2 recibidas"
    return f"Compra {source['name']} y recepción {picking} verificadas. SKU QA-RUN, 2 unidades a 12.50, total 25, Central 3→5."


def main():
    started = monotonic()
    progress = json.loads((ROOT / "progress.json").read_text())
    results = progress["campaign_runner"]["results"]
    previous = progress.get("last_tool_session", {})
    session = {"scripts": ["run_purchase_batch.py"], "python_cases": list(dict.fromkeys(previous.get("python_cases", []))), "mcp_cases": [],
               "fully_automated_cases": list(previous.get("fully_automated_cases", [])), "automation_errors": previous.get("automation_errors", 0),
               "tools": ["Python", "Playwright Python", "Chromium visible", "Terminal"],
               "skills": ["browser-testing-with-devtools"]}
    progress["last_tool_session"] = session

    def save(key, status, detail, start, complete=False):
        evidence = f"evidence/screenshots/{key}-purchase-batch.png"
        page.screenshot(path=ROOT / evidence, mask=[page.locator(".o-mail-Chatter")])
        result = {"status": status, "result": detail, "evidence": evidence,
                  "seconds": round(monotonic() - start, 2), "automation": "complete" if complete else "partial"}
        results[key] = result
        case = next(item for item in progress["case_statuses"] if item["id"] == key)
        case.update({field: result[field] for field in ("status", "result", "evidence")})
        if key not in session["python_cases"]:
            session["python_cases"].append(key)
        if complete:
            session["fully_automated_cases"].append(key)
        session["automation_errors"] += status == "ERROR"
        session["elapsed_seconds"] = round(monotonic() - started + previous.get("elapsed_seconds", 0), 2)
        totals = Counter(item["status"] for item in progress["case_statuses"])
        metrics = progress["coverage_metrics"]
        metrics["functional_status"] = {key: totals[key] for key in metrics["functional_status"]}
        metrics["functional_complete"] = totals["PASS"] + totals["FAIL"]
        session["pending_cases"] = sum(totals.values()) - metrics["functional_complete"]
        save_progress(progress)
        print(key, status, detail, flush=True)

    cfg = credentials()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=False, slow_mo=100, args=["--start-maximized"])
        page = browser.new_page(no_viewport=True)
        page.set_default_timeout(20000)
        page.goto(f"{HOST}/web/login?db={cfg['QA_DB']}")
        page.get_by_label("Correo electrónico").fill(cfg["QA_USER"])
        page.get_by_label("Contraseña").fill(cfg["QA_PASSWORD"])
        page.get_by_role("button", name="Iniciar sesión").click()
        page.wait_for_url(f"{HOST}/odoo**", timeout=60000)
        product, = records(page, "product.product", [["default_code", "=", TOKEN]], "company_id")
        company = product["company_id"][0]
        name = "QA-RUN PROVEEDOR COBERTURA"
        supplier = get_or_create(page, "res.partner", [["name", "=", name], ["company_id", "=", company]],
                                 {"name": name, "is_company": True, "company_id": company,
                                  "supplier_rank": 1})
        receipt_result = None
        for key in ("COM", "COM-02"):
            if next(item for item in progress["case_statuses"] if item["id"] == key)["status"] in ("PASS", "FAIL"):
                continue
            start = monotonic()
            try:
                if receipt_result is None:
                    receipt_result = purchase(page, product["id"], company, supplier)
                if key == "COM-02":
                    page.goto(f"{HOST}/odoo/res.partner/{supplier}")
                    name_field = page.locator('.o_field_widget[name="name"] input').filter(visible=True).first
                    expect(name_field).to_have_value(name, timeout=12000)
                    partner, = records(page, "res.partner", [["id", "=", supplier], ["name", "=", name]],
                                       "is_company supplier_rank")
                    assert partner["is_company"] and partner["supplier_rank"]
                    expect(page.get_by_text("Es paciente", exact=True).filter(visible=True)).to_have_count(0)
                save(key, "PASS", receipt_result, start, complete=True)
            except Exception as error:
                save(key, "ERROR", f"{type(error).__name__}: {str(error).splitlines()[0] if str(error) else 'validación incompleta'}",
                     start)
        browser.close()


if __name__ == "__main__":
    main()
