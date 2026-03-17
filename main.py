import os
import asyncio
from dotenv import load_dotenv
from mcp.client.streamable_http import streamablehttp_client
from mcp import ClientSession
from haystack_integrations.tools.mcp import MCPTool, StreamableHttpServerInfo
from haystack.utils import Secret
from haystack_integrations.components.generators.anthropic import AnthropicChatGenerator
from haystack.dataclasses import ChatMessage

load_dotenv()

CIVIC_URL = os.environ.get("CIVIC_URL", "https://nexus.civic.com/hub/mcp")
CIVIC_TOKEN = os.environ["CIVIC_TOKEN"]

async def get_tool_names():
    """Discover available tools from Civic MCP Hub."""
    headers = {"Authorization": f"Bearer {CIVIC_TOKEN}"}
    async with streamablehttp_client(CIVIC_URL, headers=headers) as (r, w, _):
        async with ClientSession(r, w) as session:
            await session.initialize()
            result = await session.list_tools()
            return [t.name for t in result.tools]

def build_tools(tool_names):
    server_info = StreamableHttpServerInfo(url=CIVIC_URL, token=Secret.from_env_var("CIVIC_TOKEN"))
    return [MCPTool(name=name, server_info=server_info) for name in tool_names]

async def main():
    tool_names = await get_tool_names()
    print(f"Discovered {len(tool_names)} tools from Civic")

    civic_tools = build_tools(tool_names)
    generator = AnthropicChatGenerator(
        model="claude-sonnet-4-6",
        tools=civic_tools,
    )
    messages = [
        ChatMessage.from_system("You are a helpful assistant."),
        ChatMessage.from_user("What tool categories do you have? Be brief. Do not call tools."),
    ]
    response = generator.run(messages=messages)
    print(response["replies"][0].text)

if __name__ == "__main__":
    asyncio.run(main())
