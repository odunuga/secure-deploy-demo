import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_version_reports_commit(monkeypatch):
    monkeypatch.setenv("GIT_SHA", "abc123")
    assert client.get("/api/v1/version").json() == {"commit": "abc123"}


def test_ipv4_subnet_is_normalised():
    response = client.get("/api/v1/subnet", params={"cidr": "10.0.0.7/24"})
    assert response.status_code == 200
    assert response.json() == {
        "network": "10.0.0.0/24",
        "netmask": "255.255.255.0",
        "ip_version": 4,
        "total_addresses": "256",
        "is_private": True,
    }


def test_ipv6_subnet():
    body = client.get("/api/v1/subnet", params={"cidr": "2606:4700::/32"}).json()
    assert body["ip_version"] == 6
    assert body["total_addresses"] == str(2**96)
    assert body["is_private"] is False


@pytest.mark.parametrize("cidr", ["", "hello", "10.0.0.0/33", "999.1.1.1/24"])
def test_invalid_cidr_is_rejected(cidr):
    assert client.get("/api/v1/subnet", params={"cidr": cidr}).status_code == 400


def test_overlong_input_is_rejected():
    assert client.get("/api/v1/subnet", params={"cidr": "1" * 51}).status_code == 422
