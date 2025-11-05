import pytest
from httpx import AsyncClient


async def register_and_login(client: AsyncClient, username: str, email: str, password: str) -> dict:
    await client.post("/api/v1/auth/register", json={"username": username, "email": email, "password": password})
    resp = await client.post("/api/v1/auth/login", json={"email": email, "password": password})
    return resp.json()


@pytest.mark.asyncio
async def test_agent_crud(client: AsyncClient):
    creds = await register_and_login(client, "agentuser", "agent@example.com", "strongpass123")
    headers = {"Authorization": f"Bearer {creds['access_token']}"}

    create_payload = {
        "name": "Demo Agent",
        "framework": "openai",
        "config": {"model": "gpt-4o-mini", "system_prompt": "You are a demo agent."},
    }
    create_resp = await client.post("/api/v1/agents/", json=create_payload, headers=headers)
    assert create_resp.status_code == 201
    agent = create_resp.json()
    assert agent["name"] == create_payload["name"]

    list_resp = await client.get("/api/v1/agents/", headers=headers)
    assert list_resp.status_code == 200
    agents = list_resp.json()
    assert len(agents) == 1

    update_payload = {"name": "Updated Agent"}
    update_resp = await client.put(f"/api/v1/agents/{agent['id']}", json=update_payload, headers=headers)
    assert update_resp.status_code == 200
    updated = update_resp.json()
    assert updated["name"] == "Updated Agent"

    delete_resp = await client.delete(f"/api/v1/agents/{agent['id']}", headers=headers)
    assert delete_resp.status_code == 204

    list_resp_final = await client.get("/api/v1/agents/", headers=headers)
    assert list_resp_final.status_code == 200
    assert list_resp_final.json() == []
