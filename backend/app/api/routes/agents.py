from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import deps
from app.models.agent import AgentConfig, AgentFramework
from app.schemas.agent import AgentCreate, AgentRead, AgentUpdate
from app.schemas.auth import AuthenticatedUser

router = APIRouter(prefix="/agents", tags=["agents"])


@router.get("/", response_model=list[AgentRead])
async def list_agents(
    session: AsyncSession = Depends(deps.get_db),
    current_user: AuthenticatedUser = Depends(deps.get_auth_user),
) -> list[AgentRead]:
    result = await session.execute(select(AgentConfig).where(AgentConfig.owner_id == current_user.id))
    agents = result.scalars().all()
    return [AgentRead.model_validate(agent) for agent in agents]


@router.post("/", response_model=AgentRead, status_code=status.HTTP_201_CREATED)
async def create_agent(
    agent_in: AgentCreate,
    session: AsyncSession = Depends(deps.get_db),
    current_user: AuthenticatedUser = Depends(deps.get_auth_user),
) -> AgentRead:
    if agent_in.framework.lower() not in AgentFramework.choices():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported framework")
    agent = AgentConfig(**agent_in.model_dump(), owner_id=current_user.id)
    session.add(agent)
    await session.commit()
    await session.refresh(agent)
    return AgentRead.model_validate(agent)


@router.put("/{agent_id}", response_model=AgentRead)
async def update_agent(
    agent_id: int,
    agent_in: AgentUpdate,
    session: AsyncSession = Depends(deps.get_db),
    current_user: AuthenticatedUser = Depends(deps.get_auth_user),
) -> AgentRead:
    agent = await session.get(AgentConfig, agent_id)
    if not agent or agent.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agent not found")

    update_data = agent_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(agent, field, value)
    await session.commit()
    await session.refresh(agent)
    return AgentRead.model_validate(agent)


@router.delete("/{agent_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_agent(
    agent_id: int,
    session: AsyncSession = Depends(deps.get_db),
    current_user: AuthenticatedUser = Depends(deps.get_auth_user),
) -> None:
    agent = await session.get(AgentConfig, agent_id)
    if not agent or agent.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agent not found")
    await session.delete(agent)
    await session.commit()
