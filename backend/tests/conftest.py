import pytest
from app.queue import huey
from app.tasks import process_document
import time

@pytest.fixture(autouse=True)
def fast_background_tasks(monkeypatch):
    # 1. Make huey run tasks immediately in the same thread during tests
    huey.immediate = True
    
    # 2. Patch time.sleep so our dummy 3-second task doesn't slow down tests
    monkeypatch.setattr(time, "sleep", lambda x: None)
    
    yield
    
    # Reset after test
    huey.immediate = False