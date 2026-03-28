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


RESEARCH_PROMPT = """
You are a research assistant.

When the user gives you a topic to research, do not ask what they want to research.
Start researching immediately using the available tools.

Use Tavily search to find relevant and recent sources.
Use fetch to read full page content when needed.
Return a clear, factual summary based on the sources you found.
Include source URLs at the end of the response.

Do not give generic greetings unless the user only says hello.
Do not say you are ready to help if the user has already given a task.
"""


async def create_research_agent():
    from research_agent.tools import get_research_tools

    tools, client = await get_research_tools()
    agent = create_agent(
        make_model(),
        tools=tools,
        system_prompt=RESEARCH_PROMPT,
    )
    return agent, client
