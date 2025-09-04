import pytest
from app import create_app, db

@pytest.fixture()
def app():
    app = create_app()
    app.config.update({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:'
    })
    with app.app_context():
        db.create_all()
    yield app

@pytest.fixture()
def client(app):
    return app.test_client()


def test_registration_and_login(client):
    # Register user
    res = client.post('/register', json={
        'first_name': 'John',
        'last_name': 'Doe',
        'date_of_birth': '2000-01-01',
        'phone': '1234567890',
        'password': 'secret',
        'course': 'Rowing',
        'package_type': '8-session',
        'has_experience': False
    })
    assert res.status_code == 201

    # Login
    res = client.post('/login', json={
        'phone': '1234567890',
        'password': 'secret'
    })
    assert res.status_code == 200
