from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import deps
from app.models.agent import AgentConfig
from app.models.experiment import Experiment, ExperimentStatus
from app.schemas.agent import AgentRead
from app.schemas.auth import AuthenticatedUser
from app.schemas.experiment import ExperimentCreate, ExperimentRead
from app.services.experiments import ExperimentService

router = APIRouter(prefix="/experiments", tags=["experiments"])


@router.get("/", response_model=list[ExperimentRead])
async def list_experiments(
    session: AsyncSession = Depends(deps.get_db),
    current_user: AuthenticatedUser = Depends(deps.get_auth_user),
) -> list[ExperimentRead]:
    result = await session.execute(
        select(Experiment).where(Experiment.owner_id == current_user.id).order_by(Experiment.created_at.desc())
    )
    experiments = result.scalars().all()
    return [ExperimentRead.model_validate(exp) for exp in experiments]


@router.post("/", response_model=ExperimentRead, status_code=status.HTTP_201_CREATED)
async def create_experiment(
    experiment_in: ExperimentCreate,
    session: AsyncSession = Depends(deps.get_db),
    current_user: AuthenticatedUser = Depends(deps.get_auth_user),
) -> ExperimentRead:
    agent = await session.get(AgentConfig, experiment_in.agent_id)
    if not agent or agent.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agent not found")

    experiment = Experiment(
        name=experiment_in.name,
        owner_id=current_user.id,
        agent_id=experiment_in.agent_id,
        input_payload=experiment_in.input_payload,
        status=ExperimentStatus.PENDING,
    )
    session.add(experiment)
    await session.commit()
    await session.refresh(experiment)

    service = ExperimentService(session)
    experiment = await service.run_experiment(experiment, experiment_in.input_payload)
    return ExperimentRead.model_validate(experiment)


@router.get("/{experiment_id}", response_model=ExperimentRead)
async def get_experiment(
    experiment_id: int,
    session: AsyncSession = Depends(deps.get_db),
    current_user: AuthenticatedUser = Depends(deps.get_auth_user),
) -> ExperimentRead:
    experiment = await session.get(Experiment, experiment_id)
    if not experiment or experiment.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Experiment not found")
    return ExperimentRead.model_validate(experiment)
