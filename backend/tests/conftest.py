import os
import time

import pytest

from app.queue import huey

MOCK_LLM_JSON = (
    '{"invoice_number":"123",'
    '"invoice_date":null,'
    '"supplier_name":"Mock Supplier",'
    '"customer_name":"Mock Customer",'
    '"subtotal":"400.00",'
    '"tax":"100.00",'
    '"total":"500.00",'
    '"currency":"USD",'
    '"line_items":[]}'
)

# GitHub Actions automatically sets GITHUB_ACTIONS=true
IS_GITHUB_CI = os.getenv("GITHUB_ACTIONS") == "true"

# Optional local override:
# cmd:        set RUN_LLM_TESTS=0
# PowerShell: $env:RUN_LLM_TESTS="0"
USE_REAL_LLM_LOCALLY = (not IS_GITHUB_CI) and os.getenv("RUN_LLM_TESTS", "1") != "0"


@pytest.fixture(autouse=True)
def test_environment(monkeypatch):
    # Always run background tasks immediately in tests
    huey.immediate = True

    # Never sleep during tests
    monkeypatch.setattr(time, "sleep", lambda x: None)

    # Only mock LLM in GitHub CI, or if user disables local LLM tests
    if not USE_REAL_LLM_LOCALLY:
        monkeypatch.setattr(
            "app.extractors.chat",
            lambda *args, **kwargs: MOCK_LLM_JSON,
        )

    yield

    huey.immediate = False