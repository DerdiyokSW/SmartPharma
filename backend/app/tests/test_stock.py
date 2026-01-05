import pytest
from fastapi.testclient import TestClient
from uuid import uuid4
from app.db.models import Product, StockRecord


def test_update_stock_success(authenticated_client: TestClient, test_product: Product):
    """Test successful stock update."""
    response = authenticated_client.post(
        "/stock/update",
        json={
            "product_barcode": test_product.barcode,
            "quantity": 50,
            "source": "purchase"
        },
        headers={"Idempotency-Key": str(uuid4())}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["product_barcode"] == test_product.barcode
    assert data["quantity"] == 50


def test_update_stock_with_idempotency(authenticated_client: TestClient, test_product: Product):
    """Test that idempotency prevents duplicate stock updates."""
    idempotency_key = str(uuid4())
    
    # First update
    response1 = authenticated_client.post(
        "/stock/update",
        json={
            "product_barcode": test_product.barcode,
            "quantity": 50,
            "source": "purchase"
        },
        headers={"Idempotency-Key": idempotency_key}
    )
    assert response1.status_code == 200
    data1 = response1.json()
    
    # Second update with same idempotency key
    response2 = authenticated_client.post(
        "/stock/update",
        json={
            "product_barcode": test_product.barcode,
            "quantity": 100,
            "source": "purchase"
        },
        headers={"Idempotency-Key": idempotency_key}
    )
    assert response2.status_code == 200
    data2 = response2.json()
    
    # Should return cached response (same quantity as first request)
    assert data1["id"] == data2["id"]


def test_update_stock_nonexistent_product(authenticated_client: TestClient):
    """Test stock update for nonexistent product."""
    response = authenticated_client.post(
        "/stock/update",
        json={
            "product_barcode": "nonexistent",
            "quantity": 50,
            "source": "purchase"
        },
        headers={"Idempotency-Key": str(uuid4())}
    )
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_update_stock_without_idempotency_key(authenticated_client: TestClient, test_product: Product):
    """Test stock update works without idempotency key."""
    response = authenticated_client.post(
        "/stock/update",
        json={
            "product_barcode": test_product.barcode,
            "quantity": 50,
            "source": "purchase"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["quantity"] == 50


def test_get_stock_status(authenticated_client: TestClient, test_product: Product, db):
    """Test getting stock status for a product."""
    # Create some stock records
    authenticated_client.post(
        "/stock/update",
        json={
            "product_barcode": test_product.barcode,
            "quantity": 50,
            "source": "purchase"
        },
        headers={"Idempotency-Key": str(uuid4())}
    )
    
    authenticated_client.post(
        "/stock/update",
        json={
            "product_barcode": test_product.barcode,
            "quantity": 30,
            "source": "sales"
        },
        headers={"Idempotency-Key": str(uuid4())}
    )
    
    # Get stock status
    response = authenticated_client.get(f"/stock/{test_product.barcode}")
    assert response.status_code == 200
    data = response.json()
    assert data["total_quantity"] == 80  # 50 + 30
    assert len(data["recent_records"]) >= 2


def test_get_stock_status_nonexistent_product(authenticated_client: TestClient):
    """Test getting stock status for nonexistent product."""
    response = authenticated_client.get("/stock/nonexistent")
    assert response.status_code == 404


def test_update_stock_unauthenticated(client: TestClient, test_product: Product):
    """Test stock update without authentication."""
    response = client.post(
        "/stock/update",
        json={
            "product_barcode": test_product.barcode,
            "quantity": 50,
            "source": "purchase"
        },
        headers={"Idempotency-Key": str(uuid4())}
    )
    assert response.status_code == 403


def test_update_stock_negative_quantity(authenticated_client: TestClient, test_product: Product):
    """Test stock update with negative quantity."""
    response = authenticated_client.post(
        "/stock/update",
        json={
            "product_barcode": test_product.barcode,
            "quantity": -50,
            "source": "sales"
        },
        headers={"Idempotency-Key": str(uuid4())}
    )
    # Negative quantity should still be accepted (represents sales)
    assert response.status_code == 200
    data = response.json()
    assert data["quantity"] == -50
