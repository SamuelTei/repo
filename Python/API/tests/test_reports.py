import sys
import os
# Garantir que o diretório do projeto (`Python/API`) esteja no PYTHONPATH durante os testes
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
import pytest

from app.main import app
from app.database import Base, get_db

# Create an in-memory SQLite for tests (shared across connections)
TEST_SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(TEST_SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}, poolclass=StaticPool)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# override dependency
def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


# create tables
Base.metadata.create_all(bind=engine)
client = TestClient(app)


def test_full_flow_and_report():
    # register
    r = client.post("/auth/register", json={"username": "testuser", "email": "t@test.com", "password": "secret"})
    assert r.status_code == 200
    user = r.json()
    assert user["username"] == "testuser"

    # login
    r = client.post("/auth/login", data={"username": "testuser", "password": "secret"})
    assert r.status_code == 200
    token = r.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # create account
    r = client.post("/accounts/", json={"name": "Conta Corrente", "type": "bank", "initial_balance": "1000.00"}, headers=headers)
    assert r.status_code == 200
    account = r.json()
    account_id = account["id"]

    # create categories
    r = client.post("/categories/", json={"name": "Salary", "type": "income"}, headers=headers)
    assert r.status_code == 200
    cat_income = r.json()

    r = client.post("/categories/", json={"name": "Food", "type": "expense"}, headers=headers)
    assert r.status_code == 200
    cat_expense = r.json()

    # create transactions in January
    r = client.post(
        "/transactions/",
        json={
            "amount": "2000.00",
            "date": "2026-01-05T00:00:00",
            "description": "Salary",
            "account_id": account_id,
            "category_id": cat_income["id"],
        },
        headers=headers,
    )
    assert r.status_code == 200

    r = client.post(
        "/transactions/",
        json={
            "amount": "100.00",
            "date": "2026-01-10T00:00:00",
            "description": "Lunch",
            "account_id": account_id,
            "category_id": cat_expense["id"],
        },
        headers=headers,
    )
    assert r.status_code == 200

    # request report for January
    r = client.get("/reports/balance?start=2026-01-01&end=2026-01-31", headers=headers)
    assert r.status_code == 200
    data = r.json()

    assert data["currency"] == "BRL"
    assert data["totals"]["income"] == "2000.00"
    assert data["totals"]["expense"] == "100.00"
    assert data["totals"]["net"] == "1900.00"

    # closing balance: initial 1000 + net 1900 = 2900
    assert data["accounts"][0]["closing_balance"] == "2900.00"

    # by category totals
    by_cat = {c["name"]: c for c in data["by_category"]}
    assert by_cat["Salary"]["total"] == "2000.00"
    assert by_cat["Food"]["total"] == "100.00"


def test_invalid_date_format():
    # register a new user to get token
    r = client.post("/auth/register", json={"username": "t2", "password": "s2"})
    assert r.status_code == 200
    r = client.post("/auth/login", data={"username": "t2", "password": "s2"})
    token = r.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    r = client.get("/reports/balance?start=invalid-date", headers=headers)
    assert r.status_code == 400


def test_long_password_registration():
    # password longer than 72 bytes should be accepted (we use pbkdf2_sha256)
    long_pw = "p" * 300
    r = client.post("/auth/register", json={"username": "longpw", "password": long_pw})
    assert r.status_code == 200
    # ensure we can login with the long password
    r = client.post("/auth/login", data={"username": "longpw", "password": long_pw})
    assert r.status_code == 200
    assert "access_token" in r.json()
