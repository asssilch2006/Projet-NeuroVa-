from app import create_app
from app.config import TestingConfig


def test_index_route():
    app = create_app(TestingConfig)
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200


def test_login_page_available():
    app = create_app(TestingConfig)
    client = app.test_client()
    response = client.get("/auth/login")
    assert response.status_code == 200

