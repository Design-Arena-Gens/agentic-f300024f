from typing import Any, Dict

from app.services.agent_engine.base import AgentRunner, UnsupportedFrameworkError
from app.services.agent_engine.crewai_runner import CrewAIRunner
from app.services.agent_engine.langchain_runner import LangChainRunner
from app.services.agent_engine.openai_runner import OpenAIRunner


def get_agent_runner(framework: str, config: Dict[str, Any]) -> AgentRunner:
    framework = framework.lower()
    if framework == "crewai":
        return CrewAIRunner(config)
    if framework == "langchain":
        return LangChainRunner(config)
    if framework == "openai":
        return OpenAIRunner(config)
    raise UnsupportedFrameworkError(f"Unsupported framework: {framework}")
