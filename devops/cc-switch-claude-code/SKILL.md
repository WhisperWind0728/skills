---
name: cc-switch-claude-code
description: Install, inspect, and use CC Switch with Claude Code/Codex/Gemini CLI, including choosing GUI vs CLI vs web variants, adding/switching providers, environment-conflict checks, and Windows/WSL path pitfalls.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [cc-switch, claude-code, codex, gemini-cli, provider-switching, cli-config]
    related_skills: [github-repo-management]
---

# CC Switch with Claude Code

Use this skill when the user asks what CC Switch is, how to install it, or how to use it with Claude Code / Codex / Gemini CLI.

## What CC Switch does

CC Switch is a configuration/provider manager for AI coding CLIs. It does **not** provide free model access by itself. It manages and switches local configuration for tools such as:

- Claude Code (`--app claude`, default in the CLI fork)
- Codex (`--app codex`)
- Gemini CLI (`--app gemini`)
- OpenCode / OpenClaw
- Hermes Agent (`--app hermes` in the CLI fork)

Main uses:

1. Add and switch API providers / official login presets / relay services.
2. Manage API key, base URL, model, and app-specific live config.
3. Manage MCP servers, prompts, skills, backups, and WebDAV sync.
4. Optionally use local proxy/format-routing features for Claude/Codex/Gemini.

## Which project to recommend

There are multiple related repos:

| Repo | Use case |
|---|---|
| `farion1231/cc-switch` | Official desktop GUI app. Official site: `https://ccswitch.io`. Good for Windows/macOS/Linux desktop users. |
| `SaladDay/cc-switch-cli` | CLI/TUI fork. Best for WSL, SSH, Docker, servers, and headless use. |
| `Laliet/cc-switch-web` | Web/server fork. Good for remote/headless environments where a browser UI is desired. |

If the user runs Claude Code in WSL/Linux/headless, recommend `SaladDay/cc-switch-cli`. If they run Claude Code on Windows/macOS desktop, recommend the official GUI.

## Installation discovery commands

Use tools to verify current system and whether the binary exists:

```bash
uname -a
uname -m
. /etc/os-release 2>/dev/null && echo "$PRETTY_NAME" || true
export PATH="$HOME/.local/bin:$PATH"
command -v cc-switch && cc-switch --version || echo 'cc-switch not installed'
command -v claude && claude --version || true
```

Use GitHub API/raw README if package managers do not know the package. `cc-switch` is not an npm package.

```bash
python3 - <<'PY'
import urllib.request, json
for repo in ['farion1231/cc-switch','SaladDay/cc-switch-cli','Laliet/cc-switch-web']:
    data=json.load(urllib.request.urlopen(urllib.request.Request(f'https://api.github.com/repos/{repo}/releases/latest',headers={'User-Agent':'Hermes'}),timeout=20))
    print(repo, data.get('tag_name'))
    for a in data.get('assets',[]):
        print(' -', a['name'], a['browser_download_url'])
PY
```

## Install CLI version on macOS/Linux

Quick install:

```bash
curl -fsSL https://github.com/SaladDay/cc-switch-cli/releases/latest/download/install.sh | bash
```

Defaults to `~/.local/bin/cc-switch`. Make sure PATH includes it:

```bash
export PATH="$HOME/.local/bin:$PATH"
cc-switch --version
```

Persist PATH for bash:

```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
```

Manual Linux x64 install if needed:

```bash
curl -LO https://github.com/SaladDay/cc-switch-cli/releases/latest/download/cc-switch-cli-linux-x64-musl.tar.gz
tar -xzf cc-switch-cli-linux-x64-musl.tar.gz
chmod +x cc-switch
mkdir -p ~/.local/bin
mv cc-switch ~/.local/bin/
```

If musl build has issues, use glibc build:

```bash
CC_SWITCH_LINUX_LIBC=glibc curl -fsSL https://github.com/SaladDay/cc-switch-cli/releases/latest/download/install.sh | bash
```

## Install official desktop version

Official site: `https://ccswitch.io`

Latest releases: `https://github.com/farion1231/cc-switch/releases/latest`

Windows: download `CC-Switch-v*-Windows.msi` or `CC-Switch-v*-Windows-Portable.zip`.

macOS Homebrew:

```bash
brew install --cask cc-switch
brew upgrade --cask cc-switch
```

Linux desktop: download `.deb`, `.rpm`, or `.AppImage` for the correct architecture.

## Pairing with Claude Code

Critical rule: **CC Switch and Claude Code must run in the same OS/user environment**.

- Claude Code in WSL → use `cc-switch-cli` inside WSL.
- Claude Code in Windows PowerShell → use Windows CC Switch.
- Claude Code on macOS terminal → use macOS CC Switch.

Otherwise they write/read different config directories, e.g. Windows `C:\Users\USER\.claude` vs WSL `/home/USER/.claude`.

Initialize Claude Code at least once before switching providers:

```bash
claude --help
# or
claude
```

Then add and switch provider with CLI:

```bash
cc-switch --app claude provider add
cc-switch --app claude provider list
cc-switch --app claude provider current
cc-switch --app claude provider switch <id>
claude
```

`--app claude` is usually the default, but include it for clarity.

Useful provider diagnostics:

```bash
cc-switch --app claude provider speedtest <id>
cc-switch --app claude provider stream-check <id>
cc-switch --app claude provider fetch-models <id>
```

## Project-local Claude config

For a per-project Claude Code provider/config, run in the project directory:

```bash
cd /path/to/project
cc-switch --app claude provider export <id>
```

This exports to:

```text
./.claude/settings.local.json
```

Then run Claude Code from that project:

```bash
claude
```

## Environment variable conflict checks

Provider switch may appear ineffective if existing environment variables override live config. Always check:

```bash
cc-switch --app claude env check
cc-switch --app claude env list
```

Common conflicts:

```bash
ANTHROPIC_API_KEY
ANTHROPIC_BASE_URL
OPENAI_API_KEY
OPENAI_BASE_URL
```

Temporary cleanup example:

```bash
unset ANTHROPIC_API_KEY
unset ANTHROPIC_BASE_URL
```

If variables are set in `.bashrc`, `.zshrc`, Windows system environment, Docker env, or a launcher script, remove/update them and restart the shell.

## Proxy / OpenAI-compatible relay note

If a provider is not native Anthropic-compatible and requires CC Switch's proxy/routing layer, inspect and enable it:

```bash
cc-switch --app claude proxy show
cc-switch --app claude proxy enable
cc-switch --app claude provider switch <id>
```

Then restart or rerun Claude Code as needed.

## MCP, prompts, and skills commands

```bash
cc-switch --app claude mcp list
cc-switch --app claude mcp add
cc-switch --app claude mcp sync

cc-switch --app claude prompts list
cc-switch --app claude prompts activate <id>

cc-switch --app claude skills list
cc-switch --app claude skills install <name>
cc-switch --app claude skills sync
```

## Troubleshooting checklist

1. Verify both tools exist in the same shell/user: `command -v claude cc-switch`.
2. Initialize Claude once: `claude --help`.
3. Check CC Switch current provider: `cc-switch --app claude provider current`.
4. Check env conflicts: `cc-switch --app claude env check`.
5. Confirm Windows vs WSL mismatch is not happening.
6. If using a relay/format conversion, check proxy status: `cc-switch --app claude proxy show`.
7. Restart the terminal/Claude Code after switching unless docs explicitly say hot switching works for the installed version.

## Communication preference

When explaining to the user, keep it practical:

- Explain that CC Switch writes configuration; Claude Code is still launched with `claude`.
- Emphasize same-environment requirement (Windows vs WSL is the common pitfall).
- Give the minimal command sequence first, then troubleshooting commands.
