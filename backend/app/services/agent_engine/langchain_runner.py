from typing import Any, Dict

from app.services.agent_engine.base import AgentExecutionError, AgentRunner


class LangChainRunner(AgentRunner):
    async def run(self, payload: Dict[str, Any] | None = None) -> Dict[str, Any]:
        try:
            from langchain.chains import LLMChain
            from langchain.chat_models import ChatOpenAI
            from langchain.prompts import PromptTemplate
        except Exception:  # pragma: no cover
            return {
                "framework": "langchain",
                "output": {
                    "message": "LangChain dependencies missing. Returning simulated output.",
                    "payload": payload,
                },
            }

        try:
            llm_cfg = self.config.get("llm", {})
            prompt_cfg = self.config.get("prompt", {})
            prompt = PromptTemplate(input_variables=prompt_cfg.get("input_variables", ["input"]), template=prompt_cfg.get("template", "{{input}}"))
            llm = ChatOpenAI(**llm_cfg)
            chain = LLMChain(llm=llm, prompt=prompt)
            response = await chain.arun(payload or {})
        except Exception as exc:
            raise AgentExecutionError(str(exc)) from exc

        return {"framework": "langchain", "output": response}
