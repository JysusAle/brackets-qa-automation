import os
import pytest
from pages.login_page import LoginPage

def test_qa_login(page, qa_config):
    LoginPage(page).login(qa_config["QA_URL"], qa_config["QA_USER"], qa_config["QA_PASSWORD"])
    assert "/web/login" not in page.url, "No se autenticó: revisar credencial y formato de usuario"
