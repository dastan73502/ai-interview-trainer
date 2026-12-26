import pytest
from fastapi.testclient import TestClient

from app.interviewer import DemoInterviewer
from app.main import app, get_interviewer


@pytest.fixture
def client():
    """The API in demo mode, so tests never call the network."""
    app.dependency_overrides[get_interviewer] = DemoInterviewer
    yield TestClient(app)
    app.dependency_overrides.clear()
