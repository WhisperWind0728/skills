# Install Strategies

Use these detailed commands after selecting a strategy in `SKILL.md`.

## Backup-first replacement helper

Use before any file-level install when `~/.hermes/skills/<name>` may already exist:

```bash
if [ -d "$HOME/.hermes/skills/<name>" ]; then
  backup="$HOME/.hermes/skills/<name>.bak.$(date +%Y%m%d-%H%M%S)"
  mv "$HOME/.hermes/skills/<name>" "$backup"
  printf 'backup=%s\n' "$backup"
fi
```

Only use `rm -rf` for a partial directory created by the current failed attempt, or after explicit user approval for destructive replacement.

## Strategy 1 — Skills Hub / tap install

Use when the Hermes CLI works and the skill is discoverable.

```bash
hermes --version
hermes skills tap add owner/repo
hermes skills tap list
hermes skills search <keyword>
hermes skills inspect <identifier-from-search>
hermes skills install <identifier-from-search> --yes
hermes skills list
```

Rules:

- A successful tap only adds a source; it does **not** install skills.
- Prefer the identifier returned by `hermes skills search`.
- Inspect before installing and check name/description/security warnings.
- Verify with `skill_view('<installed-name>')` after CLI install.

## Strategy 2 — Copy `skills/<name>/` directory

Use when the repo has `skills/<name>/SKILL.md` and CLI install is unavailable or unnecessary.

```bash
git clone --depth 1 https://github.com/owner/repo /tmp/repo-name
mkdir -p "$HOME/.hermes/skills"
if [ -d "$HOME/.hermes/skills/<name>" ]; then
  backup="$HOME/.hermes/skills/<name>.bak.$(date +%Y%m%d-%H%M%S)"
  mv "$HOME/.hermes/skills/<name>" "$backup"
  printf 'backup=%s\n' "$backup"
fi
cp -a /tmp/repo-name/skills/<name> "$HOME/.hermes/skills/<name>"
test -f "$HOME/.hermes/skills/<name>/SKILL.md"
```

Then call `skill_view('<name>')`.

## Strategy 3 — Root `SKILL.md` repo

Use when the skill lives at repo root, often with `assets/`, `references/`, or `scripts/` beside it.

```bash
mkdir -p "$HOME/.hermes/skills"
if [ -d "$HOME/.hermes/skills/<name>" ]; then
  backup="$HOME/.hermes/skills/<name>.bak.$(date +%Y%m%d-%H%M%S)"
  mv "$HOME/.hermes/skills/<name>" "$backup"
  printf 'backup=%s\n' "$backup"
fi
git clone --depth 1 https://github.com/owner/repo "$HOME/.hermes/skills/<name>"
test -f "$HOME/.hermes/skills/<name>/SKILL.md"
```

If official instructions first install to Claude Code, install there only if needed, then move/copy the actual skill directory into `~/.hermes/skills/<name>/`.

## Strategy 4 — Multiple root skill directories

Use when the repo root contains several directories like `<skill>/SKILL.md`.

```bash
git clone --depth 1 https://github.com/owner/repo /tmp/repo-name
mkdir -p "$HOME/.hermes/skills"
for skill in skill-one skill-two; do
  if [ -d "$HOME/.hermes/skills/$skill" ]; then
    backup="$HOME/.hermes/skills/$skill.bak.$(date +%Y%m%d-%H%M%S)"
    mv "$HOME/.hermes/skills/$skill" "$backup"
    printf '%s backup=%s\n' "$skill" "$backup"
  fi
  cp -a "/tmp/repo-name/$skill" "$HOME/.hermes/skills/$skill"
  test -f "$HOME/.hermes/skills/$skill/SKILL.md"
done
```

Install only the requested skills unless the user explicitly asks for all.

## Strategy 5 — Raw `SKILL.md` fallback

Use when clone times out or is overkill **and** the skill has no required linked files/assets.

```bash
if [ -d "$HOME/.hermes/skills/<skill-name>" ]; then
  backup="$HOME/.hermes/skills/<skill-name>.bak.$(date +%Y%m%d-%H%M%S)"
  mv "$HOME/.hermes/skills/<skill-name>" "$backup"
  printf 'backup=%s\n' "$backup"
fi
mkdir -p "$HOME/.hermes/skills/<skill-name>"
python3 - <<'PY'
import urllib.request
from pathlib import Path
url = 'https://raw.githubusercontent.com/<owner>/<repo>/main/skills/<skill-name>/SKILL.md'
text = urllib.request.urlopen(url, timeout=30).read().decode('utf-8')
p = Path.home() / '.hermes' / 'skills' / '<skill-name>' / 'SKILL.md'
p.write_text(text, encoding='utf-8')
print(p)
PY
```

Then call `skill_view('<skill-name>')` immediately.

Do not use raw-only install if the `SKILL.md` depends on linked files unless you also fetch those files.

## Updating an existing file-level skill

```bash
# 1) Verify current state when possible outside the shell with skill_view('<skill-name>').
# 2) Back up current local directory.
if [ -d "$HOME/.hermes/skills/<skill-name>" ]; then
  backup="$HOME/.hermes/skills/<skill-name>.bak.$(date +%Y%m%d-%H%M%S)"
  mv "$HOME/.hermes/skills/<skill-name>" "$backup"
  printf 'backup=%s\n' "$backup"
fi
# 3) Reinstall using the appropriate strategy above.
# 4) Verify with test -f and skill_view('<skill-name>').
```

Report the backup path if one was created.

## Verification checklist

- `test -f ~/.hermes/skills/<name>/SKILL.md`
- `skill_view('<name>')` succeeds
- linked files appear if expected
- optional: `hermes skills list` shows the skill when CLI is available
