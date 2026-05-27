---
name: getnote-cli
description: Install, authenticate, inspect, and use iswalle/getnote-cli for Get笔记 notes/knowledge bases, including Git-less environments, binary architecture pitfalls, OAuth device flow, and OpenAPI membership errors.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [getnote, notes, knowledge-base, cli, oauth, openapi]
---

# Get笔记 CLI (`getnote-cli`)

Use this when the user asks to download/install/use `https://github.com/iswalle/getnote-cli`, log in to Get笔记, inspect knowledge bases/notes, or determine whether the CLI supports read/write operations.

## Key facts

- Repo: `https://github.com/iswalle/getnote-cli`
- npm package: `@getnote/cli`
- CLI command: `getnote`
- Config is saved under `~/.getnote/config.json` after login.
- The CLI supports both reading and writing via OpenAPI; it is **not** a full local-folder ↔ cloud bidirectional sync tool.
- OpenAPI calls may fail even after successful login if the account is not a member: `403`, `code=10201`, `reason=not_member`, message `OpenAPI 仅对会员开放`.

## Install / download workflow

### Preferred install when Node/npm works

```bash
npm install -g @getnote/cli
getnote version
```

### Git-less or constrained environment fallback

If `git` is missing, download the repository zip instead of cloning:

```bash
cd /workspace
rm -rf getnote-cli getnote-cli-main /tmp/getnote-cli-main.zip
curl -sL --retry 2 --max-time 120 \
  -o /tmp/getnote-cli-main.zip \
  https://github.com/iswalle/getnote-cli/archive/refs/heads/main.zip
python3 - <<'PY'
import zipfile, pathlib
out = pathlib.Path('/workspace')
with zipfile.ZipFile('/tmp/getnote-cli-main.zip') as z:
    z.extractall(out)
src = out / 'getnote-cli-main'
dst = out / 'getnote-cli'
if dst.exists():
    raise SystemExit(f'{dst} already exists')
src.rename(dst)
print(dst)
PY
```

### Binary architecture pitfall

The repo may contain a `bin/getnote` binary that is not executable on the current platform/architecture (`Exec format error`). If so, download the proper release asset. For Linux x86_64 / amd64:

```bash
VERSION=1.1.4
mkdir -p /workspace/getnote-cli/bin/linux-amd64
curl -fsSL --retry 2 --max-time 120 \
  -o /tmp/getnote-cli_${VERSION}_linux_amd64.tar.gz \
  https://github.com/iswalle/getnote-cli/releases/download/v${VERSION}/getnote-cli_${VERSION}_linux_amd64.tar.gz
tar -xzf /tmp/getnote-cli_${VERSION}_linux_amd64.tar.gz -C /workspace/getnote-cli/bin/linux-amd64
chmod +x /workspace/getnote-cli/bin/linux-amd64/getnote
ln -sfn /workspace/getnote-cli/bin/linux-amd64/getnote /workspace/getnote
/workspace/getnote version
```

Expected output example:

```text
getnote version v1.1.4
```

## Authentication workflow

Check help first:

```bash
/workspace/getnote auth --help
/workspace/getnote auth login --help
```

### OAuth device flow

Run with a PTY if available; without a PTY/background capture may buffer output and hide the URL/code until timeout.

```bash
/workspace/getnote auth login
```

The CLI prints:

- authorization URL: `https://biji.com/openapi/oauth/authorize?code=...`
- confirmation code like `RND2-5SXC`

Have the user open the URL, confirm the code, and authorize. Then verify:

```bash
/workspace/getnote auth status
```

Successful status looks like:

```text
Authenticated. API key: *********************************************************************3132
```

### Direct API key login

```bash
/workspace/getnote auth login --api-key gk_live_xxx --client-id cli_xxx
```

## Determine read/write capabilities

Read/list/export/search examples:

```bash
/workspace/getnote notes
/workspace/getnote notes --all -o json
/workspace/getnote note <id>
/workspace/getnote note <id> --field content
/workspace/getnote search "关键词"
/workspace/getnote kbs -o json
/workspace/getnote kb <topic_id> --all -o json
```

Write/update/delete/manage examples:

```bash
/workspace/getnote save "一条文字笔记" --tag 待办
/workspace/getnote save https://example.com/article --tag 阅读
/workspace/getnote save ./image.png --title "图片笔记"
/workspace/getnote note update <id> --title "新标题"
/workspace/getnote note update <id> --content "新内容"
/workspace/getnote note update <id> --tag "标签1,标签2"
/workspace/getnote note delete <id>
/workspace/getnote tag add <note_id> <标签>
/workspace/getnote tag remove <note_id> <tag_id>
/workspace/getnote kb create "知识库名"
/workspace/getnote kb add <topic_id> <note_id>
/workspace/getnote kb remove <topic_id> <note_id>
```

Useful source files to inspect:

- `README.md` for command reference.
- `cmd/root.go` for command registration.
- `cmd/save/save.go` for save/link/text/image note flow.
- `cmd/note/note.go` for detail/update/delete.
- `cmd/kb/kb.go` for knowledge-base list/create/add/remove.
- `cmd/tag/tag.go` for tag add/list/remove.
- `internal/client/client.go` for exact OpenAPI endpoints.

## Listing knowledge bases and notes

After successful authentication:

```bash
/workspace/getnote kbs -o json
```

For each `topic_id` returned:

```bash
/workspace/getnote kb <topic_id> --all -o json
```

If the user asks for names only, parse/print titles from JSON rather than dumping full note content.

## Pitfalls and diagnostics

- Successful login does not imply usable OpenAPI access. If commands return:

```text
API error 403: ... "message":"OpenAPI 仅对会员开放","reason":"not_member"
```

Report clearly: login succeeded, but the account lacks Get笔记 OpenAPI/member permission; listing knowledge bases or notes is blocked until membership/OpenAPI access is enabled.

- Avoid exposing full API keys in final reports. `auth status` masks keys; do not read or print `~/.getnote/config.json` unless necessary.
- Device-flow code expires, typically after about 10 minutes. Restart `auth login` if expired.
- For browser authorization from a remote/container environment, copy the printed URL and code to the user; don't assume `xdg-open` will work.
