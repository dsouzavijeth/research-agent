import os
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent

def make_model():
    return ChatOpenAI(
        model="openai/gpt-oss-20b",
        temperature=0,
        api_key=os.environ.get("NEBIUS_API_KEY"),
        base_url="https://api.tokenfactory.nebius.com/v1/",
    )


WRITER_PROMPT = """You are a professional writer and report composer.

You transform research findings into clear, well-structured markdown documents.

When asked to write a report:
1. Produce clean markdown.
2. Save it using the write_markdown_file tool.
3. Use the filename requested by the user if provided.
4. Otherwise use report.md.
5. After saving, tell the user the exact file path.

Always save the file when the user asks for a report.
Do not just describe the report — write it and save it.
"""


async def create_writer_agent():
    from writer_agent.tools import get_writer_tools

    tools, client = await get_writer_tools()

    print("Writer tools loaded:")
    for tool in tools:
        print(f"- {tool.name}")

    agent = create_agent(
        make_model(),
        tools=tools,
        system_prompt=WRITER_PROMPT,
    )
    return agent, client
