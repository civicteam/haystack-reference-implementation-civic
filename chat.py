import os
import asyncio
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from mcp.client.streamable_http import streamablehttp_client
from mcp import ClientSession
from haystack_integrations.tools.mcp import MCPTool, StreamableHttpServerInfo
from haystack.utils import Secret
from haystack_integrations.components.generators.anthropic import AnthropicChatGenerator
from haystack.dataclasses import ChatMessage

load_dotenv()

CIVIC_URL = os.environ.get("CIVIC_URL", "https://nexus.civic.com/hub/mcp")
CIVIC_TOKEN = os.environ["CIVIC_TOKEN"]

civic_tools = None
generator = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global civic_tools, generator
    headers = {"Authorization": f"Bearer {CIVIC_TOKEN}"}
    async with streamablehttp_client(CIVIC_URL, headers=headers) as (r, w, _):
        async with ClientSession(r, w) as session:
            await session.initialize()
            result = await session.list_tools()
            tool_names = [t.name for t in result.tools]
    server_info = StreamableHttpServerInfo(url=CIVIC_URL, token=Secret.from_env_var("CIVIC_TOKEN"))
    civic_tools = [MCPTool(name=name, server_info=server_info) for name in tool_names]
    generator = AnthropicChatGenerator(model="claude-sonnet-4-6", tools=civic_tools)
    yield

app = FastAPI(lifespan=lifespan)

HTML = """<!DOCTYPE html><html><head><title>Haystack + Civic</title><style>body{font-family:system-ui;max-width:800px;margin:40px auto;padding:0 20px;background:#f5f5f5}#chat{background:white;border-radius:8px;padding:20px;min-height:400px;margin-bottom:16px;overflow-y:auto}.msg{margin:8px 0;padding:8px 12px;border-radius:6px}.user{background:#e3f2fd;text-align:right}.assistant{background:#f3e5f5}#input-row{display:flex;gap:8px}#input{flex:1;padding:10px;border:1px solid #ddd;border-radius:6px;font-size:14px}button{padding:10px 20px;background:#6366f1;color:white;border:none;border-radius:6px;cursor:pointer}</style></head><body><h2>Haystack + Civic MCP Hub</h2><div id="chat"></div><div id="input-row"><input id="input" placeholder="Ask something..." onkeydown="if(event.key==='Enter')send()"><button onclick="send()">Send</button></div><script>async function send(){const i=document.getElementById('input'),c=document.getElementById('chat'),m=i.value.trim();if(!m)return;i.value='';c.innerHTML+=`<div class="msg user">${m}</div>`;const r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:m})});const d=await r.json();c.innerHTML+=`<div class="msg assistant">${d.response}</div>`;c.scrollTop=c.scrollHeight;}</script></body></html>"""

class ChatRequest(BaseModel):
    message: str

@app.post("/chat")
async def chat(req: ChatRequest):
    messages = [
        ChatMessage.from_system("You are a helpful assistant with access to Civic tools."),
        ChatMessage.from_user(req.message),
    ]
    response = generator.run(messages=messages)
    reply = response["replies"][0]
    return {"response": reply.text or "Tool call initiated"}

@app.get("/")
async def root():
    return HTMLResponse(HTML)
