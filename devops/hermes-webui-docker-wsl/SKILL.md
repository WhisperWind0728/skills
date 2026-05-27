---
name: hermes-webui-docker-wsl
description: Deploy Hermes WebUI in Docker Desktop from WSL2, including WSL integration checks, docker socket permission workaround, Windows docker.exe fallback, and health verification.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [hermes, webui, docker, wsl2, docker-desktop, deployment]
    related_skills: [hermes-agent]
---

# Hermes WebUI Docker deployment on WSL2 with Docker Desktop

Use this when a user wants to run `https://github.com/nesquena/hermes-webui` via Docker on Windows + WSL2, especially when Docker Desktop is installed on Windows and integration with a WSL distro may be incomplete.

## Key lesson

Hermes WebUI's native bootstrap does not support native Windows yet; use Linux/macOS/WSL2. On Windows machines, run it from WSL2 or Docker Desktop, then access it from the Windows browser at `http://127.0.0.1:8787`.

Docker Desktop WSL integration can partially work while WSL's `/usr/bin/docker` still fails with socket permissions. If `/usr/bin/docker` returns `permission denied while trying to connect to the docker API at unix:///var/run/docker.sock`, use the Windows Docker Desktop CLI from WSL as a reliable workaround:

```bash
DOCKER_EXE='/mnt/c/Program Files/Docker/Docker/resources/bin/docker.exe'
"$DOCKER_EXE" version
```

## Discovery / prerequisite checks

Run these from WSL:

```bash
printf 'WSL_DISTRO_NAME=%s\n' "$WSL_DISTRO_NAME"
/mnt/c/Windows/System32/wsl.exe -l -v 2>&1 || true
command -v docker || true
docker version 2>&1 || true
docker compose version 2>&1 || true
ls -l /var/run/docker.sock 2>&1 || true
id
```

Interpretation:

- `docker-desktop Running 2` in `wsl.exe -l -v` means Docker Desktop's WSL backend is up.
- `/usr/bin/docker` plus `permission denied` means CLI exists but current user lacks access to `/var/run/docker.sock`.
- `/mnt/c/Program Files/Docker/Docker/resources/bin/docker.exe` can still work because it talks to Docker Desktop through the Windows context.

If Docker Desktop integration is not enabled, tell the user:

Docker Desktop → Settings → Resources → WSL Integration → enable integration with the default distro and the specific Ubuntu distro → Apply & Restart.

Do not recommend enabling `Expose daemon on tcp://localhost:2375 without TLS`; it is unnecessary and unsafe.

## Deployment using Docker Desktop CLI from WSL

This approach works even when WSL's native `docker` command has socket permissions problems.

```bash
set -e
DOCKER_EXE='/mnt/c/Program Files/Docker/Docker/resources/bin/docker.exe'

mkdir -p "$HOME/.hermes/webui-mvp" "$HOME/workspace"

HERMES_WIN=$(wslpath -w "$HOME/.hermes")
WORKSPACE_WIN=$(wslpath -w "$HOME/workspace")

"$DOCKER_EXE" pull ghcr.io/nesquena/hermes-webui:latest

# Remove old container with same name if present.
"$DOCKER_EXE" rm -f hermes-webui >/dev/null 2>&1 || true

"$DOCKER_EXE" run -d \
  --name hermes-webui \
  --restart unless-stopped \
  -e WANTED_UID=$(id -u) \
  -e WANTED_GID=$(id -g) \
  -e HERMES_WEBUI_STATE_DIR=/home/hermeswebui/.hermes/webui-mvp \
  -v "$HERMES_WIN:/home/hermeswebui/.hermes" \
  -v "$WORKSPACE_WIN:/workspace" \
  -p 127.0.0.1:8787:8787 \
  ghcr.io/nesquena/hermes-webui:latest
```

Notes:

- Bind to `127.0.0.1:8787` by default so the WebUI is local-only.
- Mount WSL `~/.hermes` to the container's `/home/hermeswebui/.hermes` so it uses the existing Hermes Agent config, sessions, memory, and skills.
- Mount `~/workspace` to `/workspace` for the WebUI file browser.
- Use `wslpath -w` for volume paths when invoking `docker.exe` from WSL; Windows Docker accepts UNC-style WSL paths like `\\wsl.localhost\\Ubuntu\\home\\user\\.hermes`.

## Mounting an Obsidian vault or other user workspace

When the user wants Hermes WebUI/agent tools to access a Windows folder such as `F:\ObsidianFiles\Work`, mount it as a separate container path (for example `/vault`) and tell the user to use the container path in the WebUI, not the WSL path:

```yaml
volumes:
  - "F:/ObsidianFiles/Work:/vault"
  - "${USERPROFILE}/.hermes:/home/hermeswebui/.hermes"
```

In the WebUI workspace selector, use:

```text
/vault
```

Do **not** use `/mnt/f/ObsidianFiles/Work` inside the container unless the container explicitly has that mount; Docker Desktop containers do not automatically inherit WSL `/mnt/c` or `/mnt/f`.

Before telling the user a Windows vault is inaccessible, check the container mount path directly. It is common for `/mnt/f` to be missing while `/vault` is correctly mounted and writable:

```bash
ls -ld /vault 2>&1 || true
python3 - <<'PY'
from pathlib import Path
import os
for p in [Path('/vault'), Path('/vault/6 - Main Notes')]:
    print(p, 'exists=', p.exists(), 'is_dir=', p.is_dir(), 'writable=', os.access(p, os.W_OK))
    if p.exists() and p.is_dir():
        print('sample=', [x.name for x in list(p.iterdir())[:10]])
PY
mount | grep ' /vault ' || true
```

For write verification, create/read/delete a small temporary file in the target directory rather than assuming from path translation:

```bash
TARGET='/vault/path/to/target'
TEST="$TARGET/.hermes_write_test_$(date +%s).tmp"
printf 'Hermes write test\n' > "$TEST" && cat "$TEST" && rm "$TEST"
```

Keep WebUI state separate from user content:

```yaml
environment:
  - HERMES_WEBUI_STATE_DIR=/home/hermeswebui/.hermes/webui-mvp
```

If WebUI state was accidentally written into the vault root, symptoms include top-level files/directories like:

```text
/vault/sessions
/vault/settings.json
/vault/models_cache.json
```

Before cleaning, inspect them and confirm they are WebUI state rather than user notes:

```bash
python3 - <<'PY'
from pathlib import Path
vault = Path('/vault')
for p in [vault/'sessions', vault/'settings.json', vault/'models_cache.json']:
    print('\n', p, 'exists=', p.exists(), 'is_dir=', p.is_dir())
    if p.exists() and p.is_dir():
        print('entries=', sum(1 for _ in p.rglob('*')))
    elif p.exists():
        print('bytes=', p.stat().st_size)
PY
```

Safe cleanup pattern: move suspected leaked state into the vault trash/backup folder, not permanent deletion:

```bash
python3 - <<'PY'
from pathlib import Path
import shutil, time
vault = Path('/vault')
trash = vault / '.trash' / 'hermes-webui-state-leak-YYYYMMDD'
trash.mkdir(parents=True, exist_ok=True)
for src in [vault/'sessions', vault/'settings.json', vault/'models_cache.json']:
    if not src.exists():
        continue
    dest = trash / src.name
    if dest.exists():
        dest = trash / f'{src.name}.{time.strftime("%H%M%S")}.bak'
    shutil.move(str(src), str(dest))
    print('moved', src, '->', dest)
PY
```

## Installing extra CLIs inside the WebUI container, e.g. Gemini CLI

A CLI installed on Windows or WSL is not automatically available inside the Docker container. To let the agent call `gemini`, the container itself must have `node`/`npm` and `gemini` on `PATH`, plus auth/API credentials.

Avoid `apt-get install nodejs npm` in the running WebUI container when possible: on Debian 13 it can pull 600+ packages and ~1GB of dependencies, taking long enough to hit terminal timeouts. Prefer one of these approaches:

1. **Persistent custom image** (best): extend the WebUI image and install Node/Gemini during build.

```dockerfile
FROM ghcr.io/nesquena/hermes-webui:latest
USER root
RUN apt-get update && apt-get install -y nodejs npm && \
    npm install -g @google/gemini-cli && \
    apt-get clean && rm -rf /var/lib/apt/lists/*
USER hermeswebui
```

Then use `docker compose up -d --build` and verify:

```bash
docker exec -it hermes-webui gemini --version
```

2. **Reuse Hermes-bundled Node if present** (fastest in this environment). Some Hermes WebUI containers already have Node under `/home/hermeswebui/.hermes/node` even though `node`, `npm`, and `npx` are not on `PATH`. Check this before downloading/installing anything:

```bash
for c in node npm npx gemini; do command -v "$c" || true; done
ls -l "$HOME/.hermes/node/bin" 2>/dev/null || true
```

If present, expose it and install Gemini CLI user-locally:

```bash
export PATH="$HOME/.local/bin:$HOME/.hermes/node/bin:$PATH"
mkdir -p "$HOME/.local/bin"
ln -sfn "$HOME/.hermes/node/bin/node" "$HOME/.local/bin/node"
ln -sfn "$HOME/.hermes/node/bin/npm" "$HOME/.local/bin/npm"
ln -sfn "$HOME/.hermes/node/bin/npx" "$HOME/.local/bin/npx"
npm config set prefix "$HOME/.local"
# If the default npm registry is slow/unreliable, use a mirror.
npm config set registry https://registry.npmmirror.com
npm view @google/gemini-cli version --silent
npm install -g @google/gemini-cli
gemini --version
```

Useful observed versions: Hermes-bundled Node `v22.22.2`, npm/npx `10.9.7`; Gemini CLI installed successfully at `0.39.1`. `npm install` may log optional dependency failures for non-matching `node-pty` platforms or `node-pty` rebuild; if npm exits 0 and `gemini --version` works, those are harmless.

3. **User-local Node binary** (fallback): if no bundled Node exists, install official Node binaries under `/home/hermeswebui/.local/node` and install Gemini with that npm, avoiding system apt. Add the Node `bin` directory to `PATH` for the WebUI process/container. Node downloads from `nodejs.org` can be slow or hit TLS EOF; use retry and a mirror if needed.

4. **API key auth** is usually easier to automate than OAuth. Pass `GEMINI_API_KEY`/`GOOGLE_API_KEY` as environment variables if the CLI supports it. If the user specifically wants OAuth, run `gemini --skip-trust` in an interactive `docker exec -it hermes-webui bash` or PTY session. Select `1. Sign in with Google`; the CLI prints a Google OAuth URL and waits for `Enter the authorization code:`. Copy/open the URL, complete browser auth as the user, paste the authorization code into the PTY, then verify with a small prompt such as `gemini -p "Say OK"`. OAuth tokens may be stored under a user config dir such as `~/.gemini`; keep that directory on a persistent mount if the container may be recreated.

## Installing Git inside a non-root WebUI container

Use this when the Hermes WebUI container lacks `git` and the current user is `hermeswebui` with no `sudo`/root. Do **not** assume `apt-get install git` will work. A proven fallback is to use a user-owned apt state/cache, download Debian packages, extract them under `~/.local/git-debian`, and expose a wrapper at `~/.local/bin/git`.

First confirm the environment:

```bash
whoami
id
cat /etc/os-release
command -v git || true
command -v apt-get || true
command -v sudo || true
dpkg-query -W -f='${Status} ${Version}\n' git 2>/dev/null || true
```

If apt package lists are absent, load them into a user-owned state directory:

```bash
set -e
APT_ROOT="$HOME/.cache/apt-user"
mkdir -p "$APT_ROOT/state/lists/partial" "$APT_ROOT/cache/archives/partial"
apt-get \
  -o Dir::State="$APT_ROOT/state" \
  -o Dir::State::lists="$APT_ROOT/state/lists" \
  -o Dir::Cache="$APT_ROOT/cache" \
  -o Dir::Cache::archives="$APT_ROOT/cache/archives" \
  -o Debug::NoLocking=1 \
  -o APT::Sandbox::User="" \
  update
```

A cleanup warning like `rm: cannot remove '/var/cache/apt/archives/partial/*.deb': Permission denied` can be non-fatal if apt exits 0 and package lists are readable.

Download and extract Git packages without installing system-wide:

```bash
set -e
APT_ROOT="$HOME/.cache/apt-user"
DEB_DIR="$HOME/.cache/apt-user/debs"
PREFIX="$HOME/.local/git-debian"
mkdir -p "$DEB_DIR" "$PREFIX"
cd "$DEB_DIR"
apt-get \
  -o Dir::State="$APT_ROOT/state" \
  -o Dir::State::lists="$APT_ROOT/state/lists" \
  -o Dir::Cache="$APT_ROOT/cache" \
  -o Dir::Cache::archives="$APT_ROOT/cache/archives" \
  -o Debug::NoLocking=1 \
  -o APT::Sandbox::User="" \
  download git git-man liberror-perl
for deb in git_*.deb git-man_*.deb liberror-perl_*.deb; do
  [ -e "$deb" ] && dpkg-deb -x "$deb" "$PREFIX"
done
"$PREFIX/usr/bin/git" --version
```

The extracted `git` binary may work locally but HTTPS operations can fail because `git-remote-http` needs `libcurl-gnutls.so.4`. Check and, if needed, download/extract the missing runtime libs:

```bash
set -e
PREFIX="$HOME/.local/git-debian"
LD_LIBRARY_PATH="$PREFIX/usr/lib/x86_64-linux-gnu:${LD_LIBRARY_PATH:-}" \
  ldd "$PREFIX/usr/lib/git-core/git-remote-http" | grep 'not found' || true

APT_ROOT="$HOME/.cache/apt-user"
DEB_DIR="$HOME/.cache/apt-user/debs"
cd "$DEB_DIR"
apt-get \
  -o Dir::State="$APT_ROOT/state" \
  -o Dir::State::lists="$APT_ROOT/state/lists" \
  -o Dir::Cache="$APT_ROOT/cache" \
  -o Dir::Cache::archives="$APT_ROOT/cache/archives" \
  -o Debug::NoLocking=1 \
  -o APT::Sandbox::User="" \
  download libcurl3t64-gnutls ca-certificates libngtcp2-16 libngtcp2-crypto-gnutls8
for deb in libcurl3t64-gnutls_*.deb ca-certificates_*.deb libngtcp2-16_*.deb libngtcp2-crypto-gnutls8_*.deb; do
  [ -e "$deb" ] && dpkg-deb -x "$deb" "$PREFIX"
done
```

Expose Git via a wrapper. This is safer than a bare symlink because Debian Git's compiled default exec path is `/usr/lib/git-core`, not the extracted prefix:

```bash
mkdir -p "$HOME/.local/bin"
cat > "$HOME/.local/bin/git" <<'EOF'
#!/usr/bin/env sh
# User-local Debian git wrapper installed by Hermes.
PREFIX="${HOME}/.local/git-debian"
export GIT_EXEC_PATH="$PREFIX/usr/lib/git-core"
export GIT_TEMPLATE_DIR="$PREFIX/usr/share/git-core/templates"
export GITPERLLIB="$PREFIX/usr/share/perl5"
export PERL5LIB="$PREFIX/usr/share/perl5${PERL5LIB:+:$PERL5LIB}"
export LD_LIBRARY_PATH="$PREFIX/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
if [ -f "$PREFIX/etc/ssl/certs/ca-certificates.crt" ]; then
  export SSL_CERT_FILE="$PREFIX/etc/ssl/certs/ca-certificates.crt"
  export GIT_SSL_CAINFO="$PREFIX/etc/ssl/certs/ca-certificates.crt"
fi
export PATH="$PREFIX/usr/lib/git-core:$PREFIX/usr/bin:$PATH"
exec "$PREFIX/usr/bin/git" "$@"
EOF
chmod +x "$HOME/.local/bin/git"
export PATH="$HOME/.local/bin:$PATH"
```

Verify both local and HTTPS behavior:

```bash
set -e
command -v git
git --version
git --exec-path
LD_LIBRARY_PATH="$HOME/.local/git-debian/usr/lib/x86_64-linux-gnu:${LD_LIBRARY_PATH:-}" \
  ldd "$HOME/.local/git-debian/usr/lib/git-core/git-remote-http" | grep 'not found' || echo 'no missing libs'
TMPDIR="$(mktemp -d)"
trap 'rm -rf "$TMPDIR"' EXIT
cd "$TMPDIR"
git init -q
git config user.email hermes@example.local
git config user.name Hermes
printf 'ok\n' > smoke.txt
git add smoke.txt
git commit -q -m 'smoke test'
test -z "$(git status --short)"
git ls-remote https://github.com/git/git.git HEAD | sed -n '1p'
```

If `~/.profile` already contains the standard `~/.local/bin` PATH block, no extra persistence is needed. Otherwise add it once:

```bash
grep -q 'HOME/.local/bin' ~/.profile 2>/dev/null || printf '\n# User-local binaries\nexport PATH="$HOME/.local/bin:$PATH"\n' >> ~/.profile
```

## Verification

The image may take several minutes on first launch because the container creates a virtual environment and installs dependencies. During this period `/health` can return HTTP 502. Keep polling instead of failing immediately.

```bash
DOCKER_EXE='/mnt/c/Program Files/Docker/Docker/resources/bin/docker.exe'

"$DOCKER_EXE" ps --filter name=hermes-webui \
  --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'

for i in $(seq 1 60); do
  if curl -fsS http://127.0.0.1:8787/health; then
    echo
    echo 'Hermes WebUI is ready: http://127.0.0.1:8787'
    exit 0
  fi
  sleep 5
done

"$DOCKER_EXE" logs --tail 200 hermes-webui 2>&1
exit 1
```

Successful health response looks like:

```json
{
  "status": "ok",
  "sessions": 0,
  "active_streams": 0,
  "uptime_seconds": 7.0
}
```

## Management commands

```bash
DOCKER_EXE='/mnt/c/Program Files/Docker/Docker/resources/bin/docker.exe'
"$DOCKER_EXE" ps
"$DOCKER_EXE" logs -f hermes-webui
"$DOCKER_EXE" restart hermes-webui
"$DOCKER_EXE" stop hermes-webui
"$DOCKER_EXE" rm -f hermes-webui
```

## Optional: fix native WSL docker permissions

If the user wants plain `docker` in WSL to work without the Windows `docker.exe` fallback:

```bash
sudo usermod -aG docker $USER
```

Then from PowerShell:

```powershell
wsl --shutdown
```

Reopen Ubuntu and verify:

```bash
docker ps
docker version
docker compose version
```

This permission fix is not required for Hermes WebUI to keep running if it was started through Docker Desktop.

## Pitfalls

- Browser automation may fail if Chrome is not installed in the agent browser environment; that does not block Docker deployment.
- Initial `docker pull` can time out after downloading layers; retry `docker pull` once before diagnosing deeper.
- First container startup can show many install logs and return 502 for several minutes. Poll `/health` for up to about 5 minutes.
- Avoid exposing port `8787` on all interfaces unless the user explicitly wants LAN access and has authentication/password protection configured.
- If the user edits/recreates the container in Docker Desktop and changes Volumes, the original `~/.hermes` bind mount can be replaced. Symptom: WebUI opens but settings/history look blank. Inspect mounts/env: `docker inspect hermes-webui` should show `~/.hermes => /home/hermeswebui/.hermes` and `HERMES_WEBUI_STATE_DIR=/home/hermeswebui/.hermes/webui-mvp`. Also verify from inside the container, because `docker inspect` can report a WSL UNC bind while the container actually sees an empty `tmpfs` at `/home/hermeswebui/.hermes` or `/workspace`:
  ```bash
  docker exec -i hermes-webui sh -lc 'mount | grep -E " /home/hermeswebui/.hermes | /workspace "; test -f /home/hermeswebui/.hermes/state.db && echo state_db_seen; ls /home/hermeswebui/.hermes/webui-mvp/sessions | head'
  ```
  If `/home/hermeswebui/.hermes` is `tmpfs`, `/api/sessions` returns empty, logs say `config.yaml (not found)` / agent dir not found, and host WSL still has `~/.hermes/state.db` or `~/.hermes/webui-mvp/sessions`, the history is not deleted — the container is looking at an empty mount. Prefer recreating the container from WSL with native Linux bind paths if `docker` works there:
  ```bash
  docker rm -f hermes-webui
  docker run -d --name hermes-webui --restart unless-stopped \
    -e WANTED_UID=$(id -u) -e WANTED_GID=$(id -g) \
    -e HERMES_HOME=/home/hermeswebui/.hermes \
    -e HERMES_WEBUI_STATE_DIR=/home/hermeswebui/.hermes/webui-mvp \
    -v "$HOME/.hermes:/home/hermeswebui/.hermes" \
    -v "$HOME/workspace:/workspace" \
    -v "F:/ObsidianFiles/Work:/vault" \
    -p 127.0.0.1:8787:8787 \
    ghcr.io/nesquena/hermes-webui:latest
  ```
  Recreate the container with the original `~/.hermes` mount, and mount extra folders such as Obsidian separately (for example `F:\\ObsidianFiles\\Work:/vault`) instead of making `/vault` the state dir.
- After updating WebUI, the left Skills library may show `Error: Internal server error` while chat records and skill files are intact. Reproduce with `curl http://127.0.0.1:8787/api/skills`; if logs or an in-container reproduction show `ImportError: cannot import name '_sort_skills' from 'tools.skills_tool'`, it is a WebUI/Hermes-agent version mismatch. The updated WebUI route imports `_sort_skills`, but the bundled or mounted `hermes-agent` package may be old. Root-cause checks:
  ```bash
  curl -i http://127.0.0.1:8787/api/skills
  docker logs --tail 240 hermes-webui 2>&1 | sed -n '/api\/skills/,$p' | tail -120
  docker exec -i hermes-webui /app/venv/bin/python - <<'PY'
  import tools.skills_tool as st
  print(st.__file__, hasattr(st, '_sort_skills'))
  PY
  ```
  Minimal proven hotfix: add the compatibility helper to the mounted source `~/.hermes/hermes-agent/tools/skills_tool.py` **and** the installed copy `/app/venv/lib/python3.12/site-packages/tools/skills_tool.py`, because recreating the container installs from the mounted source and restarting imports from the venv:
  ```python
  def _sort_skills(skills: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
      """Return skills sorted by category, then name."""
      return sorted(skills, key=lambda s: (s.get("category") or "", s.get("name") or ""))
  ```
  Then verify before/after restart:
  ```bash
  docker exec -i hermes-webui /app/venv/bin/python - <<'PY'
  from pathlib import Path
  src = Path('/home/hermeswebui/.hermes/hermes-agent/tools/skills_tool.py')
  dst = Path('/app/venv/lib/python3.12/site-packages/tools/skills_tool.py')
  text = src.read_text(encoding='utf-8')
  assert 'def _sort_skills(' in text
  dst.write_text(text, encoding='utf-8')
  print('patched', dst)
  PY
  docker exec -i hermes-webui /app/venv/bin/python - <<'PY'
  import tools.skills_tool as st
  print(st.__file__, hasattr(st, '_sort_skills'))
  PY
  ```
  When invoking Windows `docker.exe` or `docker exec` from WSL with a heredoc, include `-i`; without `-i`, Python may receive empty stdin and exit 0 without applying the patch. Prefer patching `/app/venv/.../tools/skills_tool.py` as `-u hermeswebui` if permission errors occur; in some Docker Desktop/ECI-style environments UID 0 cannot truncate files owned by UID 1000. This hotfix does not touch `~/.hermes/skills` or session data, but it is container-local unless also applied to the mounted source, and may need repeating after recreating the container unless upstream image/package is fixed.
- If `docker restart hermes-webui` makes the WebUI look disconnected and Docker Desktop shows the container repeatedly restarting, check logs for `/hermeswebui_init.bash: line 138: /tmp/hermeswebui_root_env.txt: Permission denied`. Root cause: the image startup script writes `/tmp/hermeswebui_root_env.txt`, then chowns/chmods it to `WANTED_UID`; on the next restart, container UID 0 may be unable to truncate that UID-1000-owned file. Minimal container-local fix: stop the restart loop (`docker update --restart=no hermes-webui && docker stop hermes-webui`), `docker cp` `/hermeswebui_init.bash` out, patch `save_env()` to run `rm -f "$tosave" 2>/dev/null || true` immediately before `env | sort > "$tosave"`, copy it back, restore `--restart=unless-stopped`, start/restart, then verify `/health` and `/api/skills`.
