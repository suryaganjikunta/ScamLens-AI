import pytest, security

@pytest.fixture(autouse=True)
def reset_limits():
    security.hits.clear()
