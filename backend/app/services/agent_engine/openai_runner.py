from typing import Any, Dict

from app.services.agent_engine.base import AgentExecutionError, AgentRunner


class OpenAIRunner(AgentRunner):
    async def run(self, payload: Dict[str, Any] | None = None) -> Dict[str, Any]:
        try:
            from openai import AsyncOpenAI
        except Exception:  # pragma: no cover
            return {
                "framework": "openai",
                "output": "OpenAI client not installed. Returning simulated response.",
                "metadata": payload or {},
            }

        try:
            client = AsyncOpenAI(api_key=self.config.get("api_key"))
            model = self.config.get("model", "gpt-4o-mini")
            messages = payload.get("messages") if payload else None
            if not messages:
                messages = [
                    {"role": "system", "content": self.config.get("system_prompt", "You are PerplexiPlay test agent.")},
                    {"role": "user", "content": payload.get("input", "Hello") if payload else "Hello"},
                ]
            response = await client.chat.completions.create(model=model, messages=messages)
        except Exception as exc:
            raise AgentExecutionError(str(exc)) from exc

        return {
            "framework": "openai",
            "output": response.choices[0].message.content if response.choices else None,
            "metadata": {"id": response.id, "model": model},
        }
