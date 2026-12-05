import pytest

from finops.session import spark as creer


@pytest.fixture(scope="session")
def spark():
    s = creer("tests")
    yield s
    s.stop()
