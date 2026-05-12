from fastapi.testclient import TestClient

from src.api.main import app


client = TestClient(app)


def auth(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_admin_can_read_raw_patients():
    response = client.get("/api/patients/raw", headers=auth("token-alice"))

    assert response.status_code == 200
    assert len(response.json()["records"]) == 10


def test_ml_engineer_cannot_read_raw_patients():
    response = client.get("/api/patients/raw", headers=auth("token-bob"))

    assert response.status_code == 403


def test_ml_engineer_can_read_anonymized_patients():
    response = client.get("/api/patients/anonymized", headers=auth("token-bob"))

    assert response.status_code == 200
    record = response.json()["records"][0]
    assert "benh" in record
    assert "ket_qua_xet_nghiem" in record


def test_data_analyst_can_read_aggregated_metrics():
    response = client.get("/api/metrics/aggregated", headers=auth("token-carol"))

    assert response.status_code == 200
    assert "patients_by_condition" in response.json()


def test_non_admin_cannot_delete_patient():
    response = client.delete("/api/patients/not-real", headers=auth("token-bob"))

    assert response.status_code == 403
