# Haystack + Civic MCP Hub

Reference implementation for connecting [Haystack](https://haystack.deepset.ai/) agents to [Civic's MCP Hub](https://docs.civic.com/civic/recipes/haystack).

## Prerequisites

- Python 3.10+
- A Civic account with a token from [nexus.civic.com](https://nexus.civic.com)
- An Anthropic API key

## Setup

```bash
cp .env.example .env
# Edit .env with your CIVIC_TOKEN and ANTHROPIC_API_KEY

pip install -e .
```

## Usage

**Run the CLI demo:**

```bash
python main.py
```

**Run the web chat UI:**

```bash
uvicorn chat:app --reload
# Open http://localhost:8000
```

## Key Notes

- Requires `anthropic-haystack` package (separate from `haystack-ai`) — both are listed in `pyproject.toml`.
- `MCPTool` wraps one named tool — you must discover tool names first via a raw MCP client session (see `main.py` and `chat.py`).
- `StreamableHttpServerInfo` takes a `token` argument using `Secret.from_env_var("CIVIC_TOKEN")`.

## Full Docs

https://docs.civic.com/civic/recipes/haystack
