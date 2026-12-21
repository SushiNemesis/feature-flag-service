import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import get_db, Base

TEST_DATABASE_URL = "sqlite:///./test.db"

test_engine = create_engine(TEST_DATABASE_URL,connect_args={"check_same_thread":False})
TestingSessionLocal = sessionmaker(autocommit = False,autoflush=False, bind=test_engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

@pytest.fixture
def client():
    Base.metadata.create_all(bind=test_engine)
    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    Base.metadata.drop_all(bind=test_engine)
    app.dependency_overrides.clear()

@pytest.fixture
def auth_headers(client):
    client.post("/register",json={"username":"testuser","password":"testpass123"})
    response = client.post("/login",data = {"username":"testuser","password":"testpass123"})
    token = response.json()["access_token"]
    return {"Authorization":"Bearer "+token}