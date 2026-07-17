from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_returns_healthy() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert "X-Request-ID" in response.headers


def test_extract_returns_valid_contract() -> None:
    response = client.post(
        "/v1/extractions",
        json={
            "document_type": "bank_statement",
            "text": "Estado de cuenta Santander. Cuenta número: 1234567890. Periodo mensual.",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "success"
    assert body["prompt_version"] == "1.0.0"
    assert body["data"]["bank"] == "Santander"
    assert body["data"]["account_number"] == "1234567890"
    assert body["validation"]["valid_schema"] is True


def test_extract_rejects_short_text() -> None:
    response = client.post(
        "/v1/extractions",
        json={
            "document_type": "bank_statement",
            "text": "muy corto",
        },
    )

    assert response.status_code == 422


def test_extract_rejects_missing_field() -> None:
    response = client.post(
        "/v1/extractions",
        json={"document_type": "bank_statement"},
    )

    assert response.status_code == 422


def test_unknown_bank_returns_unknown() -> None:
    response = client.post(
        "/v1/extractions",
        json={
            "document_type": "bank_statement",
            "text": "Estado de cuenta de una institución no catalogada. Cuenta: 55555555.",
        },
    )

    assert response.status_code == 200
    assert response.json()["data"]["bank"] == "unknown"
