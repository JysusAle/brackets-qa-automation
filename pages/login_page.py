from playwright.sync_api import Page

class LoginPage:
    def __init__(self, page: Page):
        self.page = page

    def login(self, url: str, user: str, password: str):
        self.page.goto(url, wait_until="domcontentloaded")
        # El login desplegado presenta correo electrónico aunque el usuario de QA
        # haya sido indicado como "admin"; confirmar si admite ese identificador.
        self.page.get_by_label("Correo electrónico").fill(user)
        self.page.get_by_label("Contraseña").fill(password)
        self.page.get_by_role("button", name="Iniciar sesión").click()

    def assert_authenticated(self):
        assert "/web/login" not in self.page.url, "No se completó el inicio de sesión"
