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


@pytest.fixture(autouse=True)
def fast_offline_tests(monkeypatch):
    # Run background tasks immediately during tests
    huey.immediate = True

    # Do not sleep in dummy/real task code
    monkeypatch.setattr(time, "sleep", lambda x: None)

    # Never call real LM Studio during pytest / CI
    monkeypatch.setattr(
        "app.extractors.chat",
        lambda *args, **kwargs: MOCK_LLM_JSON,
    )

    yield

    huey.immediate = False