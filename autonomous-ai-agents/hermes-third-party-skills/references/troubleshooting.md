# Troubleshooting

## Tap added but no skill installed

Expected behavior. A tap only adds a source. Continue with:

```bash
hermes skills search <keyword>
hermes skills inspect <identifier>
hermes skills install <identifier> --yes
```

## `github.com/owner/repo/...` inspect behaves oddly

Do not guess GitHub-style identifiers. Prefer the identifier returned by `hermes skills search`, commonly `skills-sh/<owner>/<repo>/<skill>`.

## User asks to install “the whole repo”

Hermes installs skills individually. Inspect the repo, list available skills, then install only requested skills. If the user truly wants every skill, state how many will be installed before copying/installing.

## Hermes CLI unavailable or not in PATH

Common in WebUI/container sessions. Use file-level install into `~/.hermes/skills/<name>/` and verify with the agent tool `skill_view('<name>')`.

## Large combined command times out

Avoid retrying the same large command. Split into phases:

1. inspect whether anything was partially created;
2. retry only the failed phase;
3. use raw URL fallback if clone is the problem and linked files are not needed.

Partial-state checklist:

```bash
target="$HOME/.hermes/skills/<name>"
test -d "$target" && find "$target" -maxdepth 2 -type f | sort
test -f "$target/SKILL.md" && printf 'SKILL.md exists\n'
```

Then try `skill_view('<name>')`; a timed-out shell command may still have completed enough for Hermes to load the skill.

## `git clone --depth 1` times out

If the skill consists only of one `SKILL.md`, use raw URL fallback. If linked files/assets are required, retry clone later or fetch required files individually.

## Raw install loads but linked files are missing

Raw-only install is incomplete for skills that reference `assets/`, `references/`, `scripts/`, or `templates/`. Fetch those files or switch to directory copy.

## Skill installed but not visible in CLI list

Check file path and call `skill_view('<name>')`. Some local/WebUI environments may load local skills even when CLI list/search is unavailable or stale.

## User asks what an uninstalled skill does

Use `skill_view('<name>')` first. If it is not installed and the Hermes CLI is unavailable, inspect public skill directories before guessing:

1. Query SkillsMP's public API for candidates:

```bash
python3 - <<'PY'
import json, urllib.parse, urllib.request
term = '<skill-name>'
url = 'https://skillsmp.com/api/skills?' + urllib.parse.urlencode({
    'page': 1,
    'limit': 50,
    'sortBy': 'stars',
    'search': term,
})
req = urllib.request.Request(url, headers={'User-Agent': 'HermesAgent', 'Accept': 'application/json'})
data = json.load(urllib.request.urlopen(req, timeout=30))
exact = [s for s in data.get('skills', []) if s.get('name', '').lower() == term.lower()]
for s in (exact or data.get('skills', [])[:10]):
    print(s['name'], '|', s['author'], '|', s['githubUrl'], '|', s['description'].replace('\n', ' ')[:240])
PY
```

2. Prefer exact `name` matches over search-result similarity. If there is no exact match, say so; do not present a similarly named test/sample skill as the requested skill.
3. For a GitHub-backed result, fetch raw `SKILL.md` from the `githubUrl` path (root repo or `tree/<branch>/<path>` as applicable) and summarize the frontmatter plus main instructions.
4. If a browser tool fails because Chrome is missing, use `urllib`/terminal HTTP requests rather than stopping.

Useful finding: SkillsMP may return many fuzzy results for a hyphenated query such as `agent-rich`; absence of exact matches is meaningful. `humanizer-zh` has many mirrors, with `op7418/Humanizer-zh` as a high-star canonical source.

## Existing skill replacement or update

Do not default to destructive replacement. Preferred flow:

1. Load current skill with `skill_view('<name>')` if possible.
2. Move the old directory to `~/.hermes/skills/<name>.bak.<timestamp>/`.
3. Install the new copy.
4. Verify with `skill_view('<name>')`.
5. Report the backup path.

Use `rm -rf ~/.hermes/skills/<name>` only after explicit user approval or for a partial directory created by the current failed attempt.
