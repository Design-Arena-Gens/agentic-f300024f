from datetime import datetime
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.agent import AgentConfig
from app.models.experiment import Experiment, ExperimentStatus
from app.services.agent_engine.base import AgentExecutionError
from app.services.agent_engine.factory import get_agent_runner


class ExperimentService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def run_experiment(self, experiment: Experiment, payload: dict[str, Any] | None = None) -> Experiment:
        agent: AgentConfig = await self.session.get(AgentConfig, experiment.agent_id)
        if not agent:
            raise ValueError("Agent not found")

        experiment.status = ExperimentStatus.RUNNING
        await self.session.flush()

        runner = get_agent_runner(agent.framework, agent.config)

        try:
            result = await runner.run(payload)
        except AgentExecutionError as exc:
            experiment.status = ExperimentStatus.FAILED
            experiment.error = str(exc)
            experiment.updated_at = datetime.utcnow()
            await self.session.flush()
            await self.session.commit()
            return experiment

        experiment.status = ExperimentStatus.COMPLETED
        experiment.result = result
        experiment.error = None
        experiment.updated_at = datetime.utcnow()
        await self.session.flush()
        await self.session.commit()
        return experiment
