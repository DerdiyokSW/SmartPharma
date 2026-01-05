import pytest
from fastapi.testclient import TestClient
from app.db.models import Alert, Product


def test_list_alerts(authenticated_client: TestClient, db):
    """Test listing alerts."""
    response = authenticated_client.get("/alerts")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_list_alerts_with_filters(authenticated_client: TestClient, test_product: Product, db):
    """Test listing alerts with filters."""
    # Create a test alert
    alert = Alert(
        product_id=test_product.id,
        pharmacy_id=1,
        alert_type="low_stock",
        severity="high",
        payload={"current": 5, "threshold": 10},
        is_active=True,
        acknowledged=False
    )
    db.add(alert)
    db.commit()
    
    # Test filter by active
    response = authenticated_client.get("/alerts?active_only=true")
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0
    assert all(alert["is_active"] for alert in data)
    
    # Test filter by severity
    response = authenticated_client.get("/alerts?severity=high")
    assert response.status_code == 200
    data = response.json()
    if len(data) > 0:
        assert any(alert["severity"] == "high" for alert in data)


def test_get_alert_by_id(authenticated_client: TestClient, test_product: Product, db):
    """Test getting a specific alert."""
    # Create a test alert
    alert = Alert(
        product_id=test_product.id,
        pharmacy_id=1,
        alert_type="low_stock",
        severity="high",
        payload={"current": 5, "threshold": 10},
        is_active=True,
        acknowledged=False
    )
    db.add(alert)
    db.commit()
    
    response = authenticated_client.get(f"/alerts/{alert.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == alert.id
    assert data["alert_type"] == "low_stock"
    assert data["severity"] == "high"


def test_get_alert_not_found(authenticated_client: TestClient):
    """Test getting nonexistent alert."""
    response = authenticated_client.get("/alerts/99999")
    assert response.status_code == 404


def test_acknowledge_alert(authenticated_client: TestClient, test_product: Product, db):
    """Test acknowledging an alert."""
    # Create a test alert
    alert = Alert(
        product_id=test_product.id,
        pharmacy_id=1,
        alert_type="low_stock",
        severity="high",
        payload={"current": 5, "threshold": 10},
        is_active=True,
        acknowledged=False
    )
    db.add(alert)
    db.commit()
    
    response = authenticated_client.post(f"/alerts/{alert.id}/ack")
    assert response.status_code == 200
    data = response.json()
    assert data["acknowledged"] is True


def test_acknowledge_nonexistent_alert(authenticated_client: TestClient):
    """Test acknowledging nonexistent alert."""
    response = authenticated_client.post("/alerts/99999/ack")
    assert response.status_code == 404


def test_acknowledge_already_acknowledged_alert(authenticated_client: TestClient, test_product: Product, db):
    """Test acknowledging an already acknowledged alert."""
    # Create an acknowledged alert
    alert = Alert(
        product_id=test_product.id,
        pharmacy_id=1,
        alert_type="low_stock",
        severity="high",
        payload={"current": 5, "threshold": 10},
        is_active=True,
        acknowledged=True
    )
    db.add(alert)
    db.commit()
    
    response = authenticated_client.post(f"/alerts/{alert.id}/ack")
    assert response.status_code == 200
    data = response.json()
    assert data["acknowledged"] is True


def test_list_alerts_unauthenticated(client):
    """Test listing alerts without authentication."""
    response = client.get("/alerts")
    assert response.status_code == 403


def test_acknowledge_alert_unauthenticated(client):
    """Test acknowledging alert without authentication."""
    response = client.post("/alerts/1/ack")
    assert response.status_code == 403


def test_alert_payload_structure(authenticated_client: TestClient, test_product: Product, db):
    """Test that alert payload is correctly stored and retrieved."""
    test_payload = {
        "current": 5,
        "threshold": 10,
        "product_name": "Test Product",
        "priority": "urgent"
    }
    
    alert = Alert(
        product_id=test_product.id,
        pharmacy_id=1,
        alert_type="low_stock",
        severity="critical",
        payload=test_payload,
        is_active=True,
        acknowledged=False
    )
    db.add(alert)
    db.commit()
    
    response = authenticated_client.get(f"/alerts/{alert.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["payload"] == test_payload


def test_multiple_alerts_for_same_product(authenticated_client: TestClient, test_product: Product, db):
    """Test creating multiple alerts for the same product."""
    alert1 = Alert(
        product_id=test_product.id,
        pharmacy_id=1,
        alert_type="low_stock",
        severity="high",
        payload={"current": 5},
        is_active=True,
        acknowledged=False
    )
    alert2 = Alert(
        product_id=test_product.id,
        pharmacy_id=2,
        alert_type="expiry_soon",
        severity="medium",
        payload={"expiry": "2024-01-01"},
        is_active=True,
        acknowledged=False
    )
    db.add_all([alert1, alert2])
    db.commit()
    
    response = authenticated_client.get("/alerts")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 2
