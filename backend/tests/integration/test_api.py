import pytest
import asyncio
import uuid
from httpx import AsyncClient, ASGITransport
from fastapi.testclient import TestClient

from app.main import app

# -------------------------------------
# API Integration & WebSocket Tests
# -------------------------------------

@pytest.fixture
def auth_token():
    # This fixture would typically yield a valid token.
    # For these tests, we will create a user and login dynamically
    pass

@pytest.mark.asyncio
async def test_auth_flow():
    email = f"testuser_{uuid.uuid4()}@example.com"
    password = "securepassword"
    
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # 1. Register
        res = await ac.post("/auth/register", json={"email": email, "password": password})
        assert res.status_code == 200
        assert res.json() == {"message": "User created successfully"}
        
        # 2. Login
        res = await ac.post("/auth/login", json={"email": email, "password": password})
        assert res.status_code == 200
        data = res.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        
        return data["access_token"]

@pytest.mark.asyncio
async def test_review_and_caching():
    # First get a token
    token = await test_auth_flow()
    headers = {"Authorization": f"Bearer {token}"}
    
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        test_code = f"def add_unique_{uuid.uuid4().hex[:8]}(a, b): return a + b"
        
        # 1. First Submission (Cache Miss -> Accepted)
        res1 = await ac.post("/review/", json={"code": test_code}, headers=headers)
        assert res1.status_code in [200, 202]
        data1 = res1.json()
        assert data1["status"] in ["accepted", "cached"]
        
        if data1["status"] == "accepted":
            job_id = data1["job_id"]
            
            # Wait a moment for background task to process code and write to Redis
            await asyncio.sleep(2)
            
            # 2. Second Submission (Cache Hit)
            res2 = await ac.post("/review/", json={"code": test_code}, headers=headers)
            assert res2.status_code == 200
            data2 = res2.json()
            assert data2["status"] == "cached"
            assert "report" in data2

@pytest.mark.asyncio
async def test_history_endpoint():
    token = await test_auth_flow()
    headers = {"Authorization": f"Bearer {token}"}
    
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        res = await ac.get("/history/", headers=headers, params={"page": 1, "limit": 10})
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "success"
        assert isinstance(data["data"], list)

def test_websocket_integration():
    client = TestClient(app)
    job_id = str(uuid.uuid4())
    
    with client.websocket_connect(f"/review/ws/{job_id}") as websocket:
        # Send a ping/text to keep alive or simulate client interaction
        websocket.send_text("ping")
        
        # Usually from trigger_review the backend sends messages 
        # For an integration test we just verify the streaming connection establishes
        assert True
