---
name: officecli-install-hermes
description: Install and verify iOfficeAI OfficeCLI in Hermes/WebUI Linux or WSL environments, including minimal-container libicu/.NET workaround, checksum verification, PATH setup, and smoke test with DOCX comments.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [officecli, docx, office, cli, installation, hermes-webui, wsl]
---

# OfficeCLI Install for Hermes/WebUI

Use this when the user asks to install or troubleshoot [iOfficeAI/OfficeCLI](https://github.com/iOfficeAI/OfficeCLI), especially in Hermes WebUI Docker/container, WSL, or other minimal Linux environments.

OfficeCLI is useful for AI-agent-friendly `.docx`, `.xlsx`, `.pptx` automation with JSON output, Word comments, structured paths, validation, and preview modes.

## Key lessons

- In minimal containers, the self-contained .NET binary may fail with:
  `Couldn't find a valid ICU package installed on the system`.
- Avoid requiring system package installation if unnecessary. A wrapper that sets `DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1` is enough for basic OfficeCLI operation in Hermes WebUI.
- Also set `OFFICECLI_SKIP_UPDATE=1` by default to avoid background update checks in agent sessions.
- Verify downloaded release assets with GitHub `SHA256SUMS` before installing.
- Install to `~/.local/bin` when `/usr/local/bin` is not writable.
- Add `~/.local/bin` to both `~/.bash_profile` and `~/.bashrc` so `bash -lc` and interactive shells can find it.

## Install steps

### 1. Check platform and prerequisites

```bash
uname -a
uname -m
whoami
printf 'home: %s\n' "$HOME"
for c in curl python3 sha256sum chmod mkdir install; do command -v "$c" || echo "missing: $c"; done
```

For x86_64 Linux, use asset `officecli-linux-x64`. For ARM64 Linux, use `officecli-linux-arm64`.

### 2. Discover latest release

```bash
python3 - <<'PY'
import urllib.request, json
url='https://api.github.com/repos/iOfficeAI/OfficeCLI/releases/latest'
with urllib.request.urlopen(url, timeout=30) as r:
    data=json.load(r)
print('tag', data.get('tag_name'))
for a in data.get('assets',[]):
    print(a.get('name'), a.get('browser_download_url'), a.get('size'))
PY
```

### 3. Download and verify

Replace `TAG` and asset name as needed:

```bash
set -euo pipefail
TAG='v1.0.87'
ASSET='officecli-linux-x64'
mkdir -p "$HOME/.local/bin" /tmp/officecli-install
cd /tmp/officecli-install
curl -fL --retry 3 --connect-timeout 20 \
  -o "$ASSET" "https://github.com/iOfficeAI/OfficeCLI/releases/download/$TAG/$ASSET"
curl -fL --retry 3 --connect-timeout 20 \
  -o SHA256SUMS "https://github.com/iOfficeAI/OfficeCLI/releases/download/$TAG/SHA256SUMS"
grep "  $ASSET$" SHA256SUMS
sha256sum -c --ignore-missing SHA256SUMS
install -m 0755 "$ASSET" "$HOME/.local/bin/officecli-real"
```

### 4. Create wrapper for minimal containers

```bash
cat > "$HOME/.local/bin/officecli" <<'SH'
#!/usr/bin/env bash
# Wrapper for OfficeCLI self-contained .NET binary in minimal containers.
export DOTNET_SYSTEM_GLOBALIZATION_INVARIANT="${DOTNET_SYSTEM_GLOBALIZATION_INVARIANT:-1}"
export OFFICECLI_SKIP_UPDATE="${OFFICECLI_SKIP_UPDATE:-1}"
exec "$HOME/.local/bin/officecli-real" "$@"
SH
chmod +x "$HOME/.local/bin/officecli"
```

### 5. Persist PATH

```bash
for f in "$HOME/.bash_profile" "$HOME/.bashrc"; do
  touch "$f"
  if ! grep -q 'HOME/.local/bin' "$f"; then
    {
      echo ''
      echo '# Added for user-local CLI tools such as officecli'
      echo 'export PATH="$HOME/.local/bin:$PATH"'
    } >> "$f"
  fi
done
export PATH="$HOME/.local/bin:$PATH"
```

## Verification

```bash
command -v officecli
officecli --version
officecli help docx | sed -n '1,60p'
bash -lc 'command -v officecli && officecli --version'
```

Expected: `officecli --version` prints a version number and `help docx` lists DOCX elements such as `paragraph`, `comment`, `trackedchange`, `table`.

## DOCX comment smoke test

Run commands separately or with generous timeout; if a combined command times out, do not blindly retry the same combined command.

```bash
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH"
rm -rf /workspace/officecli-smoke
mkdir -p /workspace/officecli-smoke
cd /workspace/officecli-smoke

officecli create test.docx --json
officecli add test.docx /body --type paragraph --prop text='OfficeCLI smoke test paragraph.' --json
officecli add test.docx '/body/p[1]' --type comment --prop text='Smoke test comment' --json
officecli view test.docx text
officecli query test.docx comment --json
officecli validate test.docx
officecli close test.docx --json
cd /workspace
rm -rf /workspace/officecli-smoke
```

Successful validation should report:

```text
Validation passed: no errors found.
```

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `.NET missing libicu` / `Couldn't find a valid ICU package` | Minimal container lacks ICU libraries | Use wrapper with `DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1`, or install `libicu` if system package access is desired |
| `officecli: command not found` in `bash -lc` | PATH not persisted for login shells | Add `export PATH="$HOME/.local/bin:$PATH"` to `~/.bash_profile` and verify with `bash -lc 'command -v officecli'` |
| `/usr/local/bin` not writable | Non-root container user | Install to `~/.local/bin` |
| Long combined install/smoke command times out | Network/resident process/combined stdout stalls obscure state | Split into short steps: version, create, add paragraph, add comment, query, validate, close |
| Need exact OfficeCLI syntax | Guessing commands causes retries | Run `officecli help`, `officecli help docx`, or `officecli help docx <element>` first |

## Notes for review/comment workflows

OfficeCLI can read and write Word comments and query `trackedchange` elements. It can accept/reject all tracked changes via document-level properties in recent builds, but Microsoft Word/COM remains the safest route when the user requires exact Word Track Changes behavior, authoring semantics, comment-thread state, or final legal/professional review fidelity.
