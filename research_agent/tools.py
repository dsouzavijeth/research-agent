import os
from langchain_mcp_adapters.client import MultiServerMCPClient


async def get_research_tools():
    tavily_key = os.environ["TAVILY_API_KEY"]

    client = MultiServerMCPClient(
        {
            "tavily": {
                "url":  f"https://mcp.tavily.com/mcp/?tavilyApiKey={tavily_key}",
                "transport": "streamable_http",
            },
            "fetch": {
                "command": "uvx",
                "args": ["mcp-server-fetch"],
                "transport": "stdio",
            },
        }
    )
    tools = await client.get_tools()
    print("Research tools loaded:")
    for tool in tools:
        print(f"- {tool.name}")
    return tools, client
