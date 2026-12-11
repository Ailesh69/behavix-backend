import os, tempfile
os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/test.db"
os.environ["SECRET_KEY"] = "t" * 64
os.environ["GROQ_API_KEY"] = "test"

import jwt
from fastapi.testclient import TestClient
from app.db import Base, engine
from app.main import app
from app.limiter import limiter

Base.metadata.create_all(engine)
client = TestClient(app)
PW = "Passw0rd!"


def setup_function():
    limiter.reset()


def company(email="a@example.com"):
    r = client.post("/auth/register", json={"name": "A", "email": email, "password": PW})
    key = r.json().get("api_key") or None
    tok = client.post("/auth/login", json={"email": email, "password": PW}).json()["access_token"]
    return key, tok


def test_login_is_rate_limited():
    codes = [client.post("/auth/login", json={"email": "x@example.com", "password": "nope"}).status_code for _ in range(12)]
    assert codes[:10] == [401] * 10 and codes[-1] == 429


def test_forged_tokens_rejected():
    company("f@example.com")
    none_alg = jwt.encode({"company_id": 1}, None, algorithm="none")
    wrong_key = jwt.encode({"company_id": 1}, "x" * 64, algorithm="HS256")
    for t in (none_alg, wrong_key):
        assert client.get("/company/me", headers={"Authorization": f"Bearer {t}"}).status_code == 401


def test_event_size_limits():
    key, _ = company("e@example.com")
    h = {"X-API-Key": key}
    assert client.post("/events", headers=h, json={"event_type": "page_visit", "metadata": "A" * 5000}).status_code == 422
    assert client.post("/events", headers=h, json={"event_type": "page_visit", "page_url": "/" + "a" * 3000}).status_code == 422
    big = client.post("/events", headers={**h, "Content-Type": "application/json"}, content=b"{" + b" " * 70_000 + b"}")
    assert big.status_code == 413


def test_event_ip_falls_back_to_caller():
    key, _ = company("i@example.com")
    r = client.post("/events", headers={"X-API-Key": key}, json={"event_type": "signup"})
    assert r.status_code == 200 and r.json()["ip_address"]


def test_events_listing_is_bounded():
    _, tok = company("l@example.com")
    h = {"Authorization": f"Bearer {tok}"}
    assert client.get("/events?limit=100000", headers=h).status_code == 422
    assert client.get("/events?skip=-1", headers=h).status_code == 422


def test_password_over_72_bytes_rejected():
    r = client.post("/auth/register", json={"name": "A", "email": "p@example.com", "password": "1!" + "a" * 80})
    assert r.status_code == 422


def test_demo_workspace():
    import app.config, app.routes.demo, app.routes.company
    assert client.get("/demo/key").status_code == 404  # not configured
    key, _ = company("demo@example.com")
    for m in (app.config, app.routes.demo, app.routes.company):
        m.DEMO_EMAIL = "demo@example.com"
    try:
        assert client.get("/demo/key").json()["api_key"] == key
        tok = client.post("/demo/session").json()["access_token"]
        h = {"Authorization": f"Bearer {tok}"}
        assert client.get("/company/me", headers=h).json()["email"] == "demo@example.com"
        assert client.post("/company/regenerate-key", headers=h).status_code == 403
    finally:
        for m in (app.config, app.routes.demo, app.routes.company):
            m.DEMO_EMAIL = None
