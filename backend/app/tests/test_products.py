import pytest
from fastapi.testclient import TestClient
from app.db.models import Product


def test_create_product(authenticated_client: TestClient):
    """Test creating a product."""
    response = authenticated_client.post(
        "/products",
        json={
            "barcode": "1234567890",
            "name": "Test Product",
            "category": "Test Category",
            "unit_price": 100.0,
            "alert_threshold": 10
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["barcode"] == "1234567890"
    assert data["name"] == "Test Product"
    assert data["unit_price"] == 100.0


def test_create_product_duplicate_barcode(authenticated_client: TestClient, test_product: Product):
    """Test creating product with duplicate barcode."""
    response = authenticated_client.post(
        "/products",
        json={
            "barcode": test_product.barcode,
            "name": "Another Product",
            "category": "Test",
            "unit_price": 50.0,
            "alert_threshold": 5
        }
    )
    assert response.status_code == 400
    assert "already exists" in response.json()["detail"].lower()


def test_list_products(authenticated_client: TestClient, test_product: Product):
    """Test listing products."""
    response = authenticated_client.get("/products")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    assert any(p["barcode"] == test_product.barcode for p in data)


def test_get_product_by_barcode(authenticated_client: TestClient, test_product: Product):
    """Test getting product by barcode."""
    response = authenticated_client.get(f"/products/{test_product.barcode}")
    assert response.status_code == 200
    data = response.json()
    assert data["barcode"] == test_product.barcode
    assert data["name"] == test_product.name


def test_get_product_by_barcode_not_found(authenticated_client: TestClient):
    """Test getting nonexistent product."""
    response = authenticated_client.get("/products/nonexistent")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_update_product(authenticated_client: TestClient, test_product: Product):
    """Test updating a product."""
    response = authenticated_client.put(
        f"/products/{test_product.barcode}",
        json={
            "name": "Updated Product",
            "category": "Updated Category",
            "unit_price": 150.0,
            "alert_threshold": 20
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Product"
    assert data["unit_price"] == 150.0


def test_delete_product(authenticated_client: TestClient, test_product: Product):
    """Test deleting a product."""
    response = authenticated_client.delete(f"/products/{test_product.barcode}")
    assert response.status_code == 200
    
    # Verify product is deleted
    response = authenticated_client.get(f"/products/{test_product.barcode}")
    assert response.status_code == 404


def test_create_product_unauthenticated(client: TestClient):
    """Test creating product without authentication."""
    response = client.post(
        "/products",
        json={
            "barcode": "1234567890",
            "name": "Test Product",
            "category": "Test",
            "unit_price": 100.0,
            "alert_threshold": 10
        }
    )
    assert response.status_code == 403
