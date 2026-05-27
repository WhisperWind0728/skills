# Version/source audit for installed third-party skills

Use this when the user asks which installed skills came from GitHub/community sources, what versions they are, or whether they match upstream.

## Evidence hierarchy

Collect multiple evidence types; do not rely on a single signal.

1. **Runtime registry**: `skills_list()` and `skill_view('<name>')` show active names, paths, frontmatter version, description, and linked files.
2. **Hub metadata** when present under `~/.hermes/skills/.hub/`:
   - `lock.json`: installed Hub skills, identifiers, trust level, content hash, files, install/update times.
   - `taps.json`: repositories added as taps. A tap is not proof that a skill is installed.
   - `audit.log`: install events and content hashes.
3. **Local Git metadata**: cloned skills may contain `.git/config`, `.git/HEAD`, refs, `FETCH_HEAD`, and logs. This can recover origin URL and local commit even if `git` is unavailable in the container.
4. **Skill content**: frontmatter `version:`, `author:`, `license:`, README install instructions, GitHub URLs, and `_meta.json` can help, but references to GitHub projects inside a skill are not proof that the skill itself came from that repo.
5. **Conversation/session history**: use `session_search` for prior install/update conversations when local metadata is incomplete or raw-file fallback was used.
6. **Upstream GitHub check**: use the GitHub API or raw URLs to fetch the exact remote `SKILL.md` path, default branch head, blob sha, and content sha256.

## Practical audit workflow

1. Enumerate installed skill files under `~/.hermes/skills/**/SKILL.md` or use `skills_list()` for the active registry.
2. Parse each local `SKILL.md` frontmatter for `name`, `version`, `author`, `license`, and obvious source hints.
3. Inspect `.hub/lock.json`, `.hub/taps.json`, and `.hub/audit.log` for Hub-installed skills. If direct file tools block internal cache reads, use a small `execute_code` Python script to read/parse and print a summarized view.
4. Find local cloned skill repos by walking for `.git` directories under `~/.hermes/skills`. If `git` is unavailable, parse `.git/config`, `.git/HEAD`, branch refs, `packed-refs`, and `FETCH_HEAD` manually.
5. For raw-file fallback installs, recover source from memory/session history, prior install hashes, or known case studies.
6. For each known GitHub-backed skill, fetch the remote `SKILL.md` from its actual repo path and compare sha256 against the local `SKILL.md`.
7. Report mismatches carefully:
   - `matches upstream` when sha256 is identical.
   - `mismatch — upstream changed or local modified` when sha256 differs.
   - `unknown` when there is no reliable source path or upstream access failed.

## GitHub API pattern

Use Python stdlib when `git` or GitHub CLI is unavailable:

```python
import base64, hashlib, json, urllib.request

owner, repo, path = 'owner', 'repo', 'skills/name/SKILL.md'
headers = {'User-Agent': 'Hermes-Agent-skill-version-check'}

def fetch_json(url):
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode('utf-8'))

repo_info = fetch_json(f'https://api.github.com/repos/{owner}/{repo}')
branch = repo_info.get('default_branch', 'main')
branch_info = fetch_json(f'https://api.github.com/repos/{owner}/{repo}/branches/{branch}')
remote_head = branch_info['commit']['sha']
content = fetch_json(f'https://api.github.com/repos/{owner}/{repo}/contents/{path}?ref={branch}')
remote_bytes = base64.b64decode(content['content'])
remote_sha256 = hashlib.sha256(remote_bytes).hexdigest()
```

## Reporting template

For each audited skill, include:

| Skill | Source | Local version/hash | Upstream checked | Status |
|---|---|---|---|---|
| `<skill>` | `<owner/repo>` or Hub identifier | `version`, local commit, or sha256 | branch head/blob/hash | match / mismatch / unknown |

Keep caveats explicit:

- Many community skills do not include a `version:` field.
- A GitHub URL inside a locally-authored skill may reference a tool dependency, not the source of the skill.
- Hub taps are sources only; they do not prove installation.
- A mismatch is not automatically bad: it may mean local customization, upstream update, or an intentional fork.
