import pytest


@pytest.fixture(autouse=True)
def base_isolee(tmp_path, monkeypatch):
    monkeypatch.setenv("BILLING_DB_URL", f"sqlite:///{tmp_path / 'billing.db'}")
