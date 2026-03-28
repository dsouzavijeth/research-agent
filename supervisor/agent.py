import os
import uuid
import httpx
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langchain.agents import create_agent
from langgraph.checkpoint.memory import MemorySaver
from dotenv import load_dotenv

load_dotenv()


def make_model():
    return ChatOpenAI(
        model="openai/gpt-oss-20b",
        temperature=0,
        api_key=os.environ.get("NEBIUS_API_KEY"),
        base_url="https://api.tokenfactory.nebius.com/v1/",
        streaming=True,
    )


async def send_a2a_message(port: int, text: str) -> str:
    url = f"http://localhost:{port}/"
    payload = {
        "jsonrpc": "2.0",
        "id": str(uuid.uuid4()),
        "method": "message/send",
        "params": {
            "message": {
                "role": "user",
                "parts": [{"kind": "text", "text": text}],
                "messageId": str(uuid.uuid4()),
            }
        },
    }

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(url, json=payload, timeout=120.0)
            response.raise_for_status()
            data = response.json()

            result = data.get("result", {})
            parts = result.get("parts", [])

            for part in parts:
                if isinstance(part, dict) and part.get("text"):
                    return part["text"]

            return "Task completed but no response text was found."
        except Exception as e:
            return f"Failed to reach agent on port {port}: {str(e)}"


@tool
async def research_topic(query: str) -> str:
    """Delegate a web research task to the Research Agent."""
    return await send_a2a_message(8001, query)


@tool
async def write_report(content_and_instructions: str) -> str:
    """Delegate a writing and file-saving task to the Writer Agent."""
    return await send_a2a_message(8002, content_and_instructions)


SUPERVISOR_PROMPT = """You are a Supervisor Agent orchestrating research and writing tasks.

You have two specialized agents:
1. research_topic: gathers facts and sources
2. write_report: writes a markdown report and saves it to disk

When a user asks for research:
1. First call research_topic.
2. Then call write_report with the research findings.
3. Tell the writer to save the report as a markdown file in the output directory.
4. Give a brief summary of the report to the user.
4. Finally tell the user a detailed report was created.

Do not ask for confirmation. Execute immediately.
"""

checkpointer = MemorySaver()

graph = create_agent(
    make_model(),
    tools=[research_topic, write_report],
    system_prompt=SUPERVISOR_PROMPT,
    checkpointer=checkpointer,
)
