import os

import pytest


@pytest.fixture(autouse=True)
def windsor_api_key(monkeypatch):
    monkeypatch.setenv("WINDSOR_API_KEY", "test-key")
