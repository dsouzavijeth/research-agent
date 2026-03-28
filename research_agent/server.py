import uvicorn
from dotenv import load_dotenv
from a2a.server.apps import A2AStarletteApplication
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import (
    AgentCard,
    AgentCapabilities,
    AgentSkill,
    Message,
    TextPart,
)
from research_agent.agent import create_research_agent

load_dotenv()


class ResearchAgentExecutor(AgentExecutor):
    def __init__(self):
        self.agent = None
        self.client = None

    async def initialize(self):
        self.agent, self.client = await create_research_agent()

    def _extract_user_text(self, context: RequestContext) -> str:
        user_text_parts = []

        for part in context.message.parts:
            if hasattr(part, "root") and hasattr(part.root, "text") and part.root.text:
                user_text_parts.append(part.root.text)
            elif hasattr(part, "text") and part.text:
                user_text_parts.append(part.text)
            elif isinstance(part, dict):
                if part.get("kind") == "text" and part.get("text"):
                    user_text_parts.append(part["text"])
                elif part.get("type") == "text" and part.get("text"):
                    user_text_parts.append(part["text"])

        return "\n".join(user_text_parts).strip()

    def _extract_response_text(self, result: dict) -> str:
        messages = result.get("messages", [])
        response_text = "Research completed with no response."

        for msg in reversed(messages):
            content = getattr(msg, "content", None)
            if not content:
                continue

            if isinstance(content, str):
                return content.strip()

            if isinstance(content, list):
                text_parts = []

                for item in content:
                    if isinstance(item, dict) and item.get("text"):
                        text_parts.append(item["text"])
                    elif hasattr(item, "text") and item.text:
                        text_parts.append(item.text)

                if text_parts:
                    return "\n".join(text_parts).strip()

        return response_text

    async def execute(self, context: RequestContext, event_queue: EventQueue):
        if not self.agent:
            await self.initialize()

        user_text = self._extract_user_text(context)
        print(f"Extracted user_text: {user_text!r}")

        if not user_text:
            response_text = "No user text was provided."
        else:
            result = await self.agent.ainvoke(
                {"messages": [{"role": "user", "content": user_text}]}
            )
            response_text = self._extract_response_text(result)

        await event_queue.enqueue_event(
            Message(
                role="agent",
                parts=[TextPart(text=response_text)],
                messageId="response",
            )
        )

    async def cancel(self, context: RequestContext, event_queue: EventQueue):
        raise Exception("cancel not supported")


AGENT_CARD = AgentCard(
    name="Research Agent",
    description="Searches the web and fetches full page content to produce detailed research summaries.",
    url="http://localhost:8001",
    version="1.0.0",
    capabilities=AgentCapabilities(streaming=True),
    defaultInputModes=["text"],
    defaultOutputModes=["text"],
    skills=[
        AgentSkill(
            id="web_research",
            name="Web Research",
            description="Search the web and summarize findings with sources.",
            tags=[],
        )
    ],
)


def main():
    executor = ResearchAgentExecutor()
    request_handler = DefaultRequestHandler(
        agent_executor=executor,
        task_store=InMemoryTaskStore(),
    )

    app = A2AStarletteApplication(
        agent_card=AGENT_CARD,
        http_handler=request_handler,
    ).build()

    uvicorn.run(app, host="0.0.0.0", port=8001)


if __name__ == "__main__":
    main()
