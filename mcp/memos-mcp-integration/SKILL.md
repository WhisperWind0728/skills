---
name: memos-mcp-integration
description: Integrate MemTensor MemOS with Hermes as a Phase-1 MCP memory adapter, using a minimal local SQLite backend first and optional MemOS Server API proxy later.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [mcp, memos, memory, hermes, integration]
    related_skills: [native-mcp, hermes-agent]
---

# MemOS MCP Integration for Hermes

Use this when a user wants to integrate [MemTensor/MemOS](https://github.com/MemTensor/MemOS) into Hermes. The proven first step is **Phase 1: MCP external memory tools**, not replacing Hermes' built-in memory provider immediately.

## Strategy

1. Clone/inspect MemOS so the official repo is available for follow-up work.
2. Install MCP runtime dependencies in the environment that runs Hermes/WebUI.
3. Create a small FastMCP stdio adapter exposing MemOS-shaped tools.
4. Configure it under `~/.hermes/config.yaml -> mcp_servers.memos`.
5. Verify discovery through Hermes' native MCP client and tool registry.
6. Restart/reset Hermes so the new `mcp_memos_*` tools appear in live conversations.

Why this route: full MemOS can require API keys, LLM/embedder configuration, and optional services such as Neo4j/Redis. A minimal adapter lets Hermes use the integration shape immediately while keeping a clean upgrade path to a real MemOS Server API backend.

## Environment discovery

```bash
printf 'USER=%s HOME=%s PWD=%s\n' "$(whoami)" "$HOME" "$PWD"
for c in python3 pip git hermes node npm npx; do printf '%-8s ' "$c"; command -v "$c" || true; done
python3 - <<'PY'
for mod in ['mcp','fastmcp','yaml','requests']:
    try:
        m = __import__(mod)
        print(mod, 'OK', getattr(m, '__version__', ''))
    except Exception as e:
        print(mod, 'MISSING', e)
PY
```

In Hermes WebUI Docker, the Hermes runtime may be `/app/venv/bin/python` while shell `python3` is `/usr/local/bin/python3`; verify both if tool discovery fails.

## Clone MemOS

```bash
mkdir -p /workspace/integrations
if [ ! -d /workspace/integrations/MemOS/.git ]; then
  git clone --depth 1 https://github.com/MemTensor/MemOS.git /workspace/integrations/MemOS
else
  git -C /workspace/integrations/MemOS pull --ff-only || true
fi
```

Useful files found in MemOS:

- `src/memos/api/mcp_serve.py` — official FastMCP server using `MOS`
- `examples/mem_mcp/simple_fastmcp_serve.py` — API proxy style MCP server
- `pyproject.toml` — package and optional dependencies

## Install dependencies

Install in the Hermes/WebUI environment that will launch the MCP subprocess:

```bash
python3 -m pip install --user --upgrade 'mcp>=1.0.0' 'fastmcp>=2.10.5' 'pyyaml>=6'
```

If Hermes itself runs from a venv and cannot import MCP, install there too:

```bash
/app/venv/bin/python -m pip install --upgrade 'mcp>=1.0.0' 'pyyaml>=6'
```

`fastmcp` must be importable by the Python used in the `mcp_servers.memos.command` subprocess.

## Minimal Phase-1 adapter

Create `~/.hermes/memos-mcp/memos_mcp_server.py` with a FastMCP server. The successful implementation used:

- `backend_status`
- `add_memory`
- `search_memories`
- `list_memories`
- `update_memory`
- `delete_memory`

Backend modes:

- `MEMOS_BACKEND=local` — SQLite + FTS5, no keys required
- `MEMOS_BACKEND=api` — proxy to a running MemOS Server API at `MEMOS_API_BASE_URL`, e.g. `http://localhost:8001/product`

Implementation notes:

- Store local DB at `~/.hermes/memos-mcp/memos_memory.sqlite3`.
- Use `FastMCP(...).run(transport='stdio')`.
- For local search, combine SQLite FTS5 with a substring fallback; this helps Chinese/CJK and awkward tokenization.
- Return JSON-serializable dicts from tools.
- Disable MCP sampling for this simple memory server unless explicitly needed.

## Hermes config

Patch `~/.hermes/config.yaml`:

```yaml
mcp_servers:
  memos:
    command: python3
    args:
      - /home/hermeswebui/.hermes/memos-mcp/memos_mcp_server.py
    env:
      MEMOS_BACKEND: local
      MEMOS_SQLITE_PATH: /home/hermeswebui/.hermes/memos-mcp/memos_memory.sqlite3
      MEMOS_DEFAULT_USER_ID: hermes
      MEMOS_DEFAULT_CUBE_ID: hermes-default
    timeout: 60
    connect_timeout: 30
    sampling:
      enabled: false
```

Adjust absolute paths outside the WebUI container.

When switching to a full MemOS API backend:

```yaml
env:
  MEMOS_BACKEND: api
  MEMOS_API_BASE_URL: http://localhost:8001/product
  MEMOS_DEFAULT_USER_ID: hermes
  MEMOS_DEFAULT_CUBE_ID: hermes-default
```

## Verification

Direct FastMCP test:

```bash
python3 - <<'PY'
import asyncio
from fastmcp import Client

async def main():
    client = Client('/home/hermeswebui/.hermes/memos-mcp/memos_mcp_server.py')
    async with client:
        print([t.name for t in await client.list_tools()])
        print(await client.call_tool('backend_status', {}))
        add = await client.call_tool('add_memory', {
            'memory_content': 'Hermes MemOS Phase 1 integration sentinel.',
            'metadata': {'source': 'verification'},
        })
        print(add)
        print(await client.call_tool('search_memories', {'query': 'integration sentinel', 'limit': 3}))
asyncio.run(main())
PY
```

Hermes native MCP discovery test:

```bash
HERMES_HOME=/home/hermeswebui/.hermes /app/venv/bin/python - <<'PY'
from tools.mcp_tool import probe_mcp_server_tools, discover_mcp_tools, get_mcp_status, shutdown_mcp_servers
print('PROBE', probe_mcp_server_tools())
print('DISCOVER', discover_mcp_tools())
print('STATUS', get_mcp_status())
shutdown_mcp_servers()
PY
```

Expected discovered tool names:

```text
mcp_memos_backend_status
mcp_memos_add_memory
mcp_memos_search_memories
mcp_memos_list_memories
mcp_memos_delete_memory
mcp_memos_update_memory
```

Optional registry-level call test:

```bash
HERMES_HOME=/home/hermeswebui/.hermes /app/venv/bin/python - <<'PY'
from tools.mcp_tool import discover_mcp_tools, shutdown_mcp_servers
from tools.registry import registry
print(discover_mcp_tools())
print(registry.dispatch('mcp_memos_backend_status', {}))
print(registry.dispatch('mcp_memos_search_memories', {'query': 'sentinel', 'limit': 3}))
shutdown_mcp_servers()
PY
```

## Pitfalls

- New MCP tools do not appear in the current already-started conversation. Restart/reset Hermes/WebUI after editing `mcp_servers`.
- Hermes MCP subprocesses receive a filtered environment. Put all required env vars explicitly under the server's `env:` config.
- If `hermes` command is unavailable inside WebUI, inspect via `/app/venv/bin/python` and `tools.mcp_tool` directly.
- The Python used to run the MCP server must have `fastmcp`; the Python used by Hermes must have `mcp`.
- Clean up verification memories after tests if you do not want sentinel junk in the memory DB.

## Upgrade path

After Phase 1 works, either:

1. Replace local backend with MemOS Server API (`MEMOS_BACKEND=api`), or
2. Implement a formal Hermes memory provider backed by MemOS, once retrieval/write behavior is proven and garbage-memory policy is clear.
