import pytest
from web_ui import app

@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client

def test_index_route(client):
    """Test the root (/) index route returns the expected HTML."""
    response = client.get("/")
    assert response.status_code == 200
    assert b"<title>Chatty-My-Agent</title>" in response.data
    assert b"<!DOCTYPE html>" in response.data
