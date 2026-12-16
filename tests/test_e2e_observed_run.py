import os

import pytest

from pages.campaign_patient_page import CampaignPatientPage
from pages.login_page import LoginPage


def campaign_ids():
    keys = ("QA_PATIENT_ID", "QA_SALE_ORDER_ID", "QA_ADMISSION_ID")
    values = {key: os.getenv(key) for key in keys}
    missing = [key for key, value in values.items() if not value]
    if missing:
        pytest.skip("BLOCKED: configure IDs del run en .env: " + ", ".join(missing))
    return values


def test_current_campaign_patient_sale_and_admission_are_linked(page, qa_config):
    """Verify the current synthetic records without creating or changing data."""
    ids = campaign_ids()
    # Select the authorized QA database directly, avoiding the disabled DB manager.
    base_url = qa_config["QA_URL"].split("/web/login", 1)[0]
    login_url = f"{base_url}/web/login?db={qa_config['QA_DB']}"
    LoginPage(page).login(login_url, qa_config["QA_USER"], qa_config["QA_PASSWORD"])
    LoginPage(page).assert_authenticated()

    patient = CampaignPatientPage(page)
    patient.open(qa_config["QA_URL"].split("/web/login", 1)[0], ids["QA_PATIENT_ID"])
    patient.assert_related_record_counts()

    # The linked sale order is intentionally asserted as a quote at MXN 0.00:
    # a zero-price line is a stop condition, so this automation never pays it.
    page.goto(
        f"{qa_config['QA_URL'].split('/web/login', 1)[0]}/odoo/action-772/"
        f"{ids['QA_PATIENT_ID']}/action-437/{ids['QA_SALE_ORDER_ID']}",
        wait_until="domcontentloaded",
    )
    page.get_by_role("heading", name="S542021").wait_for()
    sale_text = page.locator("main").inner_text()
    assert "Paciente QA-RUN-20261216-P01 Sintetico" in sale_text
    assert "Diagnostico Ortodoncia" in sale_text
    assert "$ 0.00" in sale_text or "$ 0.00" in sale_text
    assert "Cotización" in sale_text

    page.goto(
        f"{qa_config['QA_URL'].split('/web/login', 1)[0]}/odoo/action-796/"
        f"{ids['QA_ADMISSION_ID']}",
        wait_until="domcontentloaded",
    )
    admission_text = page.locator("main").inner_text()
    assert "Paciente QA-RUN-20261216-P01 Sintetico" in admission_text
    assert "Diagnóstico Ortodoncia" in admission_text
    assert "Registrado" in admission_text
    assert "No Pagada" in admission_text
