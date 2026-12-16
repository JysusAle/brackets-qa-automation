import os
import re
from datetime import datetime
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def qa_config():
    required = ("QA_URL", "QA_DB", "QA_USER", "QA_PASSWORD")
    missing = [key for key in required if not os.getenv(key)]
    if missing:
        pytest.skip("BLOCKED: faltan variables QA: " + ", ".join(missing))
    return {key: os.environ[key] for key in required}


@pytest.fixture(scope="session")
def browser():
    """Keep one headed browser visible for the full pytest suite."""
    with sync_playwright() as p:
        instance = p.chromium.launch(headless=False, slow_mo=300)
        yield instance
        instance.close()


@pytest.fixture
def page(request, qa_config, browser):
    """Isolated context per test; browser stays open across the suite."""
    case_id = re.sub(r"[^A-Za-z0-9_.-]+", "_", request.node.name)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    screenshot_dir = ROOT / "evidence" / "screenshots"
    trace_dir = ROOT / "evidence" / "traces"
    console_dir = ROOT / "evidence" / "console"
    network_dir = ROOT / "evidence" / "network"
    for directory in (screenshot_dir, trace_dir, console_dir, network_dir):
        directory.mkdir(parents=True, exist_ok=True)

    context = browser.new_context()
    context.tracing.start(screenshots=True, snapshots=True, sources=False)
    current_page = context.new_page()
    console_errors = []
    network_errors = []

    def record_console(message):
        if message.type == "error":
            # Capturar error de consola, nunca cookies, cabeceras ni cuerpos.
            console_errors.append(message.text[:1000])

    def record_failed_request(request_info):
        safe_url = request_info.url.split("?", 1)[0]
        network_errors.append(
            f"{request_info.method} {safe_url} :: {request_info.failure or 'failed'}"
        )

    def record_bad_response(response):
        if response.status >= 400:
            safe_url = response.url.split("?", 1)[0]
            network_errors.append(f"HTTP {response.status} {safe_url}")

    current_page.on("console", record_console)
    current_page.on("requestfailed", record_failed_request)
    current_page.on("response", record_bad_response)
    try:
        yield current_page
    except Exception:
        current_page.screenshot(
            path=str(screenshot_dir / f"{case_id}-failure-{stamp}.png"), full_page=True
        )
        context.tracing.stop(path=str(trace_dir / f"{case_id}-failure-{stamp}.zip"))
        (console_dir / f"{case_id}-{stamp}.log").write_text(
            "\n".join(console_errors), encoding="utf-8"
        )
        (network_dir / f"{case_id}-{stamp}.log").write_text(
            "\n".join(network_errors), encoding="utf-8"
        )
        raise
    else:
        context.tracing.stop()
    finally:
        context.close()
