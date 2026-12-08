from src.app import app


def test_metrics():
    client = app.test_client()
    health = client.get("/health")
    assert health.status_code == 200

    response = client.get("/metrics")
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert "http_requests_total" in body
    assert "http_request_duration_seconds" in body
