# Repo Layout Patterns

Use this to choose an installation strategy before touching local skills.

## Pattern A — Skills Hub indexed repo

Signals:

- `hermes skills search <keyword>` returns a usable identifier.
- Identifier often looks like `skills-sh/<owner>/<repo>/<skill-name>`.

Strategy: use tap/search/inspect/install. Do not guess identifiers if search returns one.

## Pattern B — `skills/<name>/SKILL.md`

Signals:

```text
repo/
  skills/
    some-skill/
      SKILL.md
```

Strategy: install `skills/<name>/` as `~/.hermes/skills/<name>/`, or infer the Skills Hub identifier only after inspection.

## Pattern C — Root `SKILL.md`

Signals:

```text
repo/
  SKILL.md
  assets/
  references/
  scripts/
```

Strategy: copy/clone the repo root as one skill directory under `~/.hermes/skills/<chosen-name>/`.

## Pattern D — Multiple root-level skill directories

Signals:

```text
repo/
  skill-one/SKILL.md
  skill-two/SKILL.md
  skill-three/SKILL.md
```

Strategy: copy each requested root directory into `~/.hermes/skills/<skill-name>/`.

## Pattern E — Claude Code plugin or marketplace repo

Signals:

- Official docs mention `/plugin marketplace add` or `/plugin install`.
- Skill files may live under a plugin-managed directory.

Strategy: identify the actual directory containing `SKILL.md`, then copy that directory into Hermes. Do not copy unrelated plugin metadata unless needed.

## Pattern F — Single raw `SKILL.md` only

Signals:

- GitHub API or web inspection shows a single `SKILL.md` and no linked files are required.
- Clone is timing out or unnecessary.

Strategy: download raw `SKILL.md` to `~/.hermes/skills/<skill-name>/SKILL.md` and verify with `skill_view()`.

## Quick GitHub API inspection snippet

Use when a browser is unnecessary and cloning may be slow:

```bash
python3 - <<'PY'
import json, urllib.request
url = 'https://api.github.com/repos/<owner>/<repo>/contents/'
for item in json.load(urllib.request.urlopen(url, timeout=20)):
    print(item['type'], item['name'], item.get('html_url') or item.get('download_url'))
PY
```

For subdirectories, append the path to `/contents/<path>`.
