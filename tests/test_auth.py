from app.config import SIGNUP_CODE


def test_register_success(client):
    response = client.post("/register", json={"username": "newUser", "password": "pass12345", "signup_code": SIGNUP_CODE})
    data = response.json()
    assert response.status_code == 201
    assert data["username"] == "newUser"
    assert "password" not in data
    assert "hashed_password" not in data


def test_register_duplicate(client):
    response = client.post("/register", json={"username": "newUser", "password": "pass12345", "signup_code": SIGNUP_CODE})
    response2 = client.post("/register", json={"username": "newUser", "password": "pass12345", "signup_code": SIGNUP_CODE})
    assert response.status_code == 201
    assert response2.status_code == 400


def test_register_wrong_code(client):
    response = client.post("/register", json={"username": "newUser", "password": "pass12345", "signup_code": "wrong"})
    assert response.status_code == 403


def test_login_success(client):
    response = client.post("/register", json={"username": "newUser", "password": "pass12345", "signup_code": SIGNUP_CODE})
    assert response.status_code == 201
    login = client.post("/login", data={"username": "newUser", "password": "pass12345"})
    assert login.status_code == 200
    data = login.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password(client):
    response = client.post("/register", json={"username": "newUser", "password": "pass12345", "signup_code": SIGNUP_CODE})
    assert response.status_code == 201
    login = client.post("/login", data={"username": "newUser", "password": "pass123"})
    assert login.status_code == 401


def test_me_requires_login(client):
    response = client.get("/me")
    assert response.status_code == 401


def test_me_with_token(client, auth_headers):
    response = client.get("/me", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["username"] == "testuser"