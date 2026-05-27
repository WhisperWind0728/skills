---
name: memos-memory-policy
description: Use the MemOS Phase-1 MCP adapter from Hermes without creating memory clutter. Load when using `mcp_memos_*` tools, continuing prior project work, deciding whether to store/search/delete MemOS memories, or maintaining the MemOS integration.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [memos, memory, mcp, hermes, policy]
    related_skills: [native-mcp, hermes-agent]
---

# MemOS Memory Policy for Hermes

Use this skill whenever `mcp_memos_*` tools are available or when the user asks about the Hermes × MemOS integration.

## Installed integration

In this Hermes WebUI environment:

- MCP adapter: `/home/hermeswebui/.hermes/memos-mcp/memos_mcp_server.py`
- Policy doc: `/home/hermeswebui/.hermes/memos-mcp/POLICY.md`
- Local DB: `/home/hermeswebui/.hermes/memos-mcp/memos_memory.sqlite3`
- Config: `/home/hermeswebui/.hermes/config.yaml` under `mcp_servers.memos`
- MemOS repo clone: `/workspace/integrations/MemOS`

After WebUI/session restart or reset, expected tools:

- `mcp_memos_backend_status`
- `mcp_memos_search_memories`
- `mcp_memos_add_memory`
- `mcp_memos_list_memories`
- `mcp_memos_update_memory`
- `mcp_memos_delete_memory`

## Role of MemOS vs built-in memory vs skills

- **Hermes built-in memory**: compact stable user preferences, environment facts, and conventions that should always be injected.
- **Hermes skills**: polished reusable procedures and workflows.
- **MemOS**: searchable medium-term project memory, integration state, raw/semi-structured debugging/research context, resumable task context, and candidate lessons that may later be promoted.

Do not use MemOS as a transcript dump.

## When to search MemOS

Call `mcp_memos_search_memories` before asking the user to repeat context when:

1. The user references past work: “之前”, “上次”, “继续”, “我们做过”, “那个项目”, “按之前的方式”.
2. The task references a project, repo, workflow, integration, dataset, note folder, or long-running plan.
3. The next action depends on setup details or conventions not present in current context or built-in memory.
4. A tool/install/integration failed and a previous workaround may exist.
5. You need to update/delete a memory and must find its exact `memory_id`.

Search strategy:

1. Query with 3–8 strong keywords: project/tool + concrete noun + workflow/error term.
2. If no result, retry once with broader synonyms.
3. If still no result and required information is missing, ask the user.

## When to add MemOS memory

Use `mcp_memos_add_memory` only when the information is likely to save future work.

Good candidates:

- Project context: paths, service URLs, deployment shape, important files.
- Integration state: what is installed/configured and how verified.
- Verified workaround: exact error + fix + environment.
- Resumable task context: current state, next steps, decisions.
- Research/debug notes that are useful but too verbose for built-in memory.
- Detailed user/project conventions that are too large for built-in memory.

Do **not** add:

- Secrets, API keys, auth tokens, passwords, private credentials.
- Raw logs or large files; summarize and include path.
- Trivial one-off facts.
- Every chat turn.
- Compact stable profile/environment facts better suited for built-in memory.
- Mature procedures better suited for a Hermes skill.

## Memory format

Use concise structured text:

```text
[category] Short title
Context: ...
Details: ...
Verified: ...
Next use: ...
```

Metadata should include:

```json
{
  "source": "hermes",
  "category": "integration|project|workaround|research|workflow|decision|resume",
  "confidence": "verified|observed|user-stated|draft"
}
```

## Cleanup and promotion

- Use `mcp_memos_update_memory` when a stored memory is stale but still useful with corrections.
- Use `mcp_memos_delete_memory` when a memory is wrong, duplicated, sensitive, or only a test record.
- Always search/list first to get the exact memory id before update/delete.
- Promote compact stable facts to built-in memory.
- Promote reusable multi-step workflows to Hermes skills.

## User-facing behavior

Do not announce every MemOS write. Mention it only when it helps the user understand persistent context, e.g. “我把这个集成状态记到 MemOS 里了，之后可以检索。” Keep completion reports concise.
