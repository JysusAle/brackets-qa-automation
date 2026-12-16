from playwright.sync_api import Page


class CampaignPatientPage:
    """Read-only checks for the synthetic patient created in this QA run."""

    def __init__(self, page: Page):
        self.page = page

    def open(self, base_url: str, patient_id: str):
        self.page.goto(
            f"{base_url.rstrip('/')}/odoo/action-772/{patient_id}",
            wait_until="domcontentloaded",
        )
        self.page.get_by_role("heading", name="Paciente QA-RUN-20261216-P01 Sintetico").wait_for()

    def assert_related_record_counts(self):
        self.page.get_by_role("button", name=" 1 Ventas").wait_for()
        self.page.get_by_role("button", name=" 1 Reuniones").wait_for()
