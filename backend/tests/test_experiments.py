import pytest
from httpx import AsyncClient


async def setup_user_and_agent(client: AsyncClient):
    await client.post(
        "/api/v1/auth/register",
        json={"username": "experimenter", "email": "experimenter@example.com", "password": "strongpass123"},
    )
    login = await client.post(
        "/api/v1/auth/login",
        json={"email": "experimenter@example.com", "password": "strongpass123"},
    )
    tokens = login.json()
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    agent_resp = await client.post(
        "/api/v1/agents/",
        json={
            "name": "Experiment Agent",
            "framework": "openai",
            "config": {"model": "gpt-4o-mini", "system_prompt": "Assist experiments."},
        },
        headers=headers,
    )
    agent = agent_resp.json()
    return headers, agent


@pytest.mark.asyncio
async def test_experiment_lifecycle(client: AsyncClient):
    headers, agent = await setup_user_and_agent(client)

    create_resp = await client.post(
        "/api/v1/experiments/",
        json={"name": "Hello World", "agent_id": agent["id"], "input_payload": {"input": "Hello"}},
        headers=headers,
    )
    assert create_resp.status_code == 201
    experiment = create_resp.json()
    assert experiment["status"] in {"running", "completed", "failed", "pending"}

    get_resp = await client.get(f"/api/v1/experiments/{experiment['id']}", headers=headers)
    assert get_resp.status_code == 200
    fetched = get_resp.json()
    assert fetched["id"] == experiment["id"]

    list_resp = await client.get("/api/v1/experiments/", headers=headers)
    assert list_resp.status_code == 200
    assert any(item["id"] == experiment["id"] for item in list_resp.json())
