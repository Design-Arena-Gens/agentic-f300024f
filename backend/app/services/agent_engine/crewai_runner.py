from typing import Any, Dict

from app.services.agent_engine.base import AgentExecutionError, AgentRunner


class CrewAIRunner(AgentRunner):
    async def run(self, payload: Dict[str, Any] | None = None) -> Dict[str, Any]:
        try:
            from crewai import Agent
        except Exception:  # pragma: no cover - optional dependency
            simulated = {
                "framework": "crewai",
                "output": {"message": "CrewAI not installed. Returning simulated response.", "payload": payload},
            }
            return simulated

        try:
            agent = Agent(**self.config)
            result = agent.run(payload or {})
        except Exception as exc:  # pragma: no cover - runtime errors
            raise AgentExecutionError(str(exc)) from exc

        return {"framework": "crewai", "output": result}
