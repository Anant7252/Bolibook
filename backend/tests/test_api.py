import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app

@pytest.mark.asyncio
async def test_health_check():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "BoliBook API"

@pytest.mark.asyncio
async def test_assistant_process_endpoint():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        payload = {
            "text": "Ramesh ko 500 rupaye udhaar diye",
            "demo_mode": True
        }
        response = await ac.post("/api/assistant/process", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["intent"] == "create_transaction"
    assert len(data["transactions"]) == 1
    assert data["transactions"][0]["customer_name"] == "Ramesh"
    assert float(data["transactions"][0]["total_amount"]) == 500.0

@pytest.mark.asyncio
async def test_transactions_calculate_endpoint():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        payload = {
            "transactions": [
                {
                    "id": "1",
                    "customer_name": "Ramesh",
                    "transaction_type": "udhaar",
                    "total_amount": 500,
                    "payment_status": "unpaid",
                    "items": []
                },
                {
                    "id": "2",
                    "customer_name": "Ramesh",
                    "transaction_type": "jama",
                    "total_amount": 200,
                    "payment_status": "paid",
                    "items": []
                },
                {
                    "id": "3",
                    "customer_name": None,
                    "transaction_type": "sale",
                    "total_amount": 1000,
                    "payment_status": "paid",
                    "items": []
                }
            ],
            "customer_query": "Ramesh"
        }
        response = await ac.post("/api/transactions/calculate", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert float(data["today_sales"]) == 1000.0
    assert float(data["total_outstanding_udhaar"]) == 300.0
    assert data["queried_customer"]["customer_name"] == "Ramesh"
    assert float(data["queried_customer"]["outstanding_balance"]) == 300.0
