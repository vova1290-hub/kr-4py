import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app
from faker import Faker

fake = Faker()

@pytest.fixture
async def async_client():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        yield client

@pytest.fixture
def clean_db():
    from app.database import SessionLocal
    db = SessionLocal()
    db.execute("DELETE FROM products")
    db.commit()
    db.close()

@pytest.mark.asyncio
async def test_create_product_success(async_client, clean_db):
    product_data = {
        "title": fake.word(),
        "price": fake.random_int(min=1, max=1000),
        "count": fake.random_int(min=1, max=100)
    }
    response = await async_client.post("/products/", json=product_data)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == product_data["title"]
    assert data["price"] == product_data["price"]
    assert data["count"] == product_data["count"]
    assert "id" in data

@pytest.mark.asyncio
async def test_create_product_invalid_price(async_client, clean_db):
    product_data = {
        "title": fake.word(),
        "price": -10,
        "count": 5
    }
    response = await async_client.post("/products/", json=product_data)
    assert response.status_code == 400
    data = response.json()
    assert data["error_type"] == "CustomExceptionA"

@pytest.mark.asyncio
async def test_get_product_success(async_client, clean_db):
    create_response = await async_client.post("/products/", json={
        "title": fake.word(),
        "price": 100,
        "count": 10
    })
    product_id = create_response.json()["id"]
    
    response = await async_client.get(f"/products/{product_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == product_id

@pytest.mark.asyncio
async def test_get_product_not_found(async_client, clean_db):
    response = await async_client.get("/products/999")
    assert response.status_code == 404
    data = response.json()
    assert data["error_type"] == "CustomExceptionB"

@pytest.mark.asyncio
async def test_update_product_description(async_client, clean_db):
    create_response = await async_client.post("/products/", json={
        "title": fake.word(),
        "price": 150,
        "count": 20
    })
    product_id = create_response.json()["id"]
    
    response = await async_client.put(f"/products/{product_id}/description", json={
        "description": fake.text(max_nb_chars=100)
    })
    assert response.status_code == 200
    data = response.json()
    assert data["description"] != ""

@pytest.mark.asyncio
async def test_get_all_products(async_client, clean_db):
    for _ in range(3):
        await async_client.post("/products/", json={
            "title": fake.word(),
            "price": fake.random_int(min=1, max=1000),
            "count": fake.random_int(min=1, max=100)
        })
    
    response = await async_client.get("/products/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3