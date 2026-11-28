"""
Pytest fixtures and configuration.
"""
import pytest
from app.main import init_app_state

@pytest.fixture(autouse=True, scope="session")
def setup_test_db():
    init_app_state()
