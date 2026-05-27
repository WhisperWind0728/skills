---
name: python-cli-venv-alias-install
description: Install a Python CLI tool in an isolated user virtual environment on Ubuntu/WSL, add a shell alias, and handle missing python3-venv/ensurepip by falling back to virtualenv.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [python, cli, virtualenv, venv, wsl, ubuntu, alias]
---

# Python CLI venv + alias install

Use this when a user wants a Python CLI tool installed on Ubuntu/WSL without polluting system Python, especially when they also want a convenient shell alias.

## Workflow

1. Check prerequisites and shell context:

```bash
printf 'SHELL=%s\n' "$SHELL"
python3 --version
python3 -m pip --version || true
python3 -m venv --help >/dev/null && echo 'venv: ok' || echo 'venv: unavailable'
printf 'HOME=%s\n' "$HOME"
test -f ~/.bashrc && echo '~/.bashrc exists' || echo '~/.bashrc missing'
```

2. Try creating the venv with stdlib `venv`:

```bash
mkdir -p ~/.venvs
python3 -m venv ~/.venvs/TOOLNAME
```

3. If Ubuntu reports `ensurepip is not available` / recommends `apt install python3.X-venv`, do not assume sudo works. Try user-space `virtualenv` instead:

```bash
python3 -m pip install --user virtualenv --break-system-packages
python3 -m virtualenv ~/.venvs/TOOLNAME
```

If `uv` is already installed, it is also acceptable to use:

```bash
uv venv --python=python3 ~/.venvs/TOOLNAME
```

4. Install the package inside the venv:

```bash
~/.venvs/TOOLNAME/bin/python -m pip install --upgrade pip
~/.venvs/TOOLNAME/bin/python -m pip install 'PACKAGE_SPEC'
~/.venvs/TOOLNAME/bin/COMMAND --version
```

For extras, quote the package spec, e.g. `'markitdown[all]'`.

5. Add or update the alias in `~/.bashrc`. Remove old aliases for the same command first to avoid conflicts/duplicates:

```python
from pathlib import Path
bashrc = Path.home() / '.bashrc'
text = bashrc.read_text() if bashrc.exists() else ''
cmd = 'COMMAND'
venv = 'TOOLNAME'
alias_line = f'alias {cmd}="$HOME/.venvs/{venv}/bin/{cmd}"'
lines = [ln for ln in text.splitlines() if not ln.strip().startswith(f'alias {cmd}=')]
if lines and lines[-1].strip():
    lines.append('')
lines.append(f'# {cmd} CLI installed in isolated Python virtual environment')
lines.append(alias_line)
bashrc.write_text('\n'.join(lines) + '\n')
print(alias_line)
```

6. Verify alias using an interactive bash shell. Do not use plain `source ~/.bashrc` in a non-interactive shell for verification because default Ubuntu `.bashrc` returns early when `$-` does not include `i`:

```bash
bash -i -c 'type COMMAND; COMMAND --version'
```

Warnings such as `cannot set terminal process group` may appear in non-PTY tool sessions but do not invalidate alias verification.

7. Verify actual functionality with a small safe conversion/action using the full venv path or interactive alias, not just `--version`.

## Pitfalls

- Ubuntu/WSL often has Python installed but lacks `python3-venv`/`ensurepip`; `python3 -m venv --help` can succeed even though venv creation later fails.
- `sudo apt install python3.X-venv` may require a password and fail in non-interactive agent sessions. Prefer user-space fallback unless the user explicitly wants system packages installed.
- In non-interactive shells, `.bashrc` often exits before alias definitions; use `bash -i -c` to test aliases.
- Aliases are not reliable inside scripts, cron, or services. Use the full venv binary path there.
- If the CLI processes audio/video, missing `ffmpeg` may only affect those features; mention it separately rather than treating the install as failed.

## Example: MarkItDown on WSL

```bash
python3 -m pip install --user virtualenv --break-system-packages
python3 -m virtualenv ~/.venvs/markitdown
~/.venvs/markitdown/bin/python -m pip install 'markitdown[all]'
~/.venvs/markitdown/bin/markitdown --version
```

Alias:

```bash
alias markitdown="$HOME/.venvs/markitdown/bin/markitdown"
```

Usage with Windows files from WSL:

```bash
markitdown "/mnt/f/path/input.pdf" -o "/mnt/f/path/output.md"
```
