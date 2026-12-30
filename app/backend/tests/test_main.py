import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.db.database import Base, get_db


@pytest.fixture
def client():
    # Create an isolated in-memory SQLite database
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine,
    )

    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    # Do not use the TestClient context manager here:
    # it would trigger the production database lifespan.
    with_client = TestClient(app)

    yield with_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


def test_root_endpoint(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_readiness_endpoint(client, monkeypatch):
    from unittest.mock import MagicMock
    import app.main as main

    mock_context = MagicMock()
    monkeypatch.setattr(main.engine, "connect", lambda: mock_context)

    response = client.get("/ready")

    assert response.status_code == 200
    assert response.json()["status"] == "ready"
    assert response.json()["database"] == "connected"


def test_readiness_database_failure(client, monkeypatch):
    import app.main as main

    def mock_connection_error():
        raise Exception("Database connection failed")

    monkeypatch.setattr(
        main.engine,
        "connect",
        mock_connection_error,
    )

    response = client.get("/ready")

    assert response.status_code == 503
    assert response.json()["detail"]["status"] == "not_ready"
    assert response.json()["detail"]["database"] == "disconnected"


def test_create_product(client):
    response = client.post(
        "/products/",
        json={
            "name": "DevOps Laptop",
            "description": "Test product",
            "price": 55000.00,
            "stock": 10,
        },
    )

    assert response.status_code == 201
    assert response.json()["name"] == "DevOps Laptop"
    assert response.json()["stock"] == 10


def test_list_products(client):
    client.post(
        "/products/",
        json={
            "name": "Cloud Server",
            "price": 25000.00,
            "stock": 5,
        },
    )

    response = client.get("/products/")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["name"] == "Cloud Server"


def test_get_product(client):
    created = client.post(
        "/products/",
        json={
            "name": "Test Monitor",
            "price": 12000.00,
            "stock": 4,
        },
    )

    product_id = created.json()["id"]
    response = client.get(f"/products/{product_id}")

    assert response.status_code == 200
    assert response.json()["name"] == "Test Monitor"


def test_update_product(client):
    created = client.post(
        "/products/",
        json={
            "name": "Old Laptop",
            "price": 40000.00,
            "stock": 5,
        },
    )

    product_id = created.json()["id"]

    response = client.put(
        f"/products/{product_id}",
        json={
            "name": "Updated Laptop",
            "price": 45000.00,
            "stock": 8,
        },
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated Laptop"
    assert response.json()["stock"] == 8


def test_delete_product(client):
    created = client.post(
        "/products/",
        json={
            "name": "Delete Me",
            "price": 1000.00,
            "stock": 1,
        },
    )

    product_id = created.json()["id"]
    response = client.delete(f"/products/{product_id}")

    assert response.status_code == 204
    assert client.get(f"/products/{product_id}").status_code == 404


def test_get_missing_product(client):
    response = client.get("/products/9999")
    assert response.status_code == 404


def test_invalid_product_input(client):
    response = client.post(
        "/products/",
        json={
            "name": "A",
            "price": -100,
            "stock": -1,
        },
    )

    assert response.status_code == 422


def test_empty_product_update_rejected(client):
    created = client.post(
        "/products/",
        json={"name": "Test Product", "price": 100, "stock": 5},
    )

    product_id = created.json()["id"]
    response = client.put(f"/products/{product_id}", json={})

    assert response.status_code == 422


def test_null_required_product_fields_rejected(client):
    created = client.post(
        "/products/",
        json={"name": "Test Product", "price": 100, "stock": 5},
    )

    product_id = created.json()["id"]
    response = client.put(
        f"/products/{product_id}",
        json={"name": None},
    )

    assert response.status_code == 422


def test_product_pagination_limit(client):
    for i in range(3):
        client.post(
            "/products/",
            json={"name": f"Product {i}", "price": 100, "stock": 5},
        )

    response = client.get("/products/?skip=0&limit=2")

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_negative_pagination_skip_rejected(client):
    response = client.get("/products/?skip=-1")
    assert response.status_code == 422


def test_pagination_limit_over_100_rejected(client):
    response = client.get("/products/?limit=101")
    assert response.status_code == 422


def test_create_product_rolls_back_on_failure():
    from unittest.mock import MagicMock
    from app.api.crud import create_product
    from app.api.schemas import ProductCreate

    db = MagicMock()
    db.commit.side_effect = Exception("Database write failed")

    product = ProductCreate(name="Test Product", price=100, stock=5)

    with pytest.raises(Exception, match="Database write failed"):
        create_product(db, product)

    db.rollback.assert_called_once()


def test_update_product_rolls_back_on_failure():
    from unittest.mock import MagicMock
    from app.api.crud import update_product
    from app.api.schemas import ProductUpdate

    db = MagicMock()
    db.commit.side_effect = Exception("Database update failed")

    product = MagicMock()
    updates = ProductUpdate(name="Updated Product")

    with pytest.raises(Exception, match="Database update failed"):
        update_product(db, product, updates)

    db.rollback.assert_called_once()


def test_delete_product_rolls_back_on_failure():
    from unittest.mock import MagicMock
    from app.api.crud import delete_product

    db = MagicMock()
    db.commit.side_effect = Exception("Database delete failed")

    product = MagicMock()

    with pytest.raises(Exception, match="Database delete failed"):
        delete_product(db, product)

    db.rollback.assert_called_once()
