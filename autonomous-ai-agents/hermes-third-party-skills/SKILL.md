---
name: hermes-third-party-skills
description: "Install, inspect, verify, audit versions, or troubleshoot third-party Hermes skills from GitHub/external repos using the safest available path: Skills Hub, repo-layout copy, root SKILL.md install, raw-file fallback, source/version audit, and skill_view verification."
version: 1.1.2
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [hermes, skills, taps, installation, github]
    related_skills: [hermes-agent, github-repo-management]
---

# Installing Third-Party Skills into Hermes

Use this when a user wants to install, inspect, verify, audit versions, update, or troubleshoot a third-party Hermes/Claude Code skill from GitHub or another external repository.

Goal: **install only the requested skill(s), preserve repo-specific lessons, avoid long fragile shell commands, verify sources/versions with local metadata plus upstream checks when needed, and verify with `skill_view()` before reporting success.**

## Operating modes

- `inspect-only`: discover repo layout, candidate skills, and recommended strategy; do not write files.
- `audit-installed`: inventory already-installed third-party skills, identify source repo/install method, record local version/hash/commit, and optionally compare against current upstream. Do not update unless asked.
- `install`: install only the requested skill(s), then verify file presence and Hermes loadability.
- `update`: back up the existing local skill, reinstall with the original/best strategy, then verify the new content loads.
- `troubleshoot`: inspect partial state after a failure and choose a fallback; do not blindly retry the same long command.

Default to `install` when the user asks to add a skill, `audit-installed` when they ask which installed skills came from GitHub or what versions they are, and `inspect-only` when they ask what a repo contains.

## Linked files

- `references/install-strategies.md` — detailed commands for Skills Hub, repo copy, root `SKILL.md`, multi-skill repos, and raw URL fallback.
- `references/repo-layout-patterns.md` — how to recognize common GitHub skill layouts and choose an install target.
- `references/case-studies.md` — preserved real examples: `obra/superpowers`, `hugohe3/ppt-master`, `op7418/guizang-ppt-skill`, `KKKKhazix/khazix-skills`, `forrestchang/andrej-karpathy-skills`.
- `references/troubleshooting.md` — tap/search pitfalls, odd identifiers, WebUI CLI issues, timeouts, and fallback rules.
- `references/version-audit.md` — inventory installed third-party skills, recover source repo/install method, and compare local files against upstream GitHub.
- `templates/final-report.md` — concise report templates.

## Decision tree

### A. Prefer Skills Hub when available

Use this when `hermes` CLI works and the repo/skill is discoverable.

1. `hermes --version`
2. `hermes skills tap add owner/repo`
3. `hermes skills search <keyword>`
4. `hermes skills inspect <identifier-from-search>`
5. `hermes skills install <identifier-from-search> --yes`
6. Verify with `hermes skills list` and `skill_view('<installed-name>')`.

Important: prefer identifiers returned by `hermes skills search` (often `skills-sh/<owner>/<repo>/<skill>`) instead of guessing `github.com/...` paths.

### B. If Skills Hub/CLI is unavailable, install by repo layout

Inspect the repo first. Use `references/repo-layout-patterns.md` for details.

| Repo layout | Install path |
|---|---|
| `skills/<name>/SKILL.md` | copy that directory to `~/.hermes/skills/<name>/` or use matching Skills Hub identifier |
| root `SKILL.md` plus assets/references | clone/copy repo root to `~/.hermes/skills/<name>/` |
| multiple root dirs like `<skill>/SKILL.md` | copy each requested skill dir to `~/.hermes/skills/<skill>/` |
| single remote `SKILL.md`, clone times out | download the raw `SKILL.md` into `~/.hermes/skills/<name>/SKILL.md` |
| Claude Code plugin layout | install/copy the actual skill directory containing `SKILL.md` |

### C. Keep commands short

Avoid a single large command that clones, deletes, copies, lists, and verifies in one step. Network stalls, approval prompts, or missing CLI paths can otherwise time out and hide partial state.

Recommended phases:

1. inspect/discover;
2. copy/download;
3. file-level check;
4. `skill_view()` load check.

### D. Auditing installed third-party skills and versions

Use `references/version-audit.md` when the user asks “which installed skills came from GitHub?”, “what version are they?”, or “are they up to date?”. Key rules:

1. Do not assume every GitHub-referencing skill was downloaded from GitHub; distinguish “skill source” from “tool/project referenced by the skill”.
2. Combine evidence from `skills_list` / `skill_view`, on-disk paths under `~/.hermes/skills`, `.hub/lock.json` / `.hub/taps.json` / `.hub/audit.log` when present, `.git/config` and `.git/HEAD` for cloned skills, and `session_search` for prior install history.
3. If a skill has no `version:` frontmatter, report commit/hash evidence instead: local git commit, hub content hash, `SKILL.md` sha256, and/or upstream GitHub branch/blob sha.
4. For upstream comparison, use the GitHub API or raw URLs to fetch the exact remote `SKILL.md` path and compare sha256; label mismatches as “possibly upstream changed or local modified” unless you also inspect diffs.
5. Report concise status: source repo, install method if known, local version/hash/commit, upstream head/blob if checked, and match/mismatch.

### E. Updating an existing skill

When the target skill already exists, do not overwrite it destructively by default.

1. Load current state with `skill_view('<skill-name>')` when possible.
2. Back up the existing directory to `~/.hermes/skills/<skill-name>.bak.<timestamp>/`.
3. Reinstall using the best strategy for the repo layout.
4. Verify `skill_view('<skill-name>')` loads the updated skill.
5. Report the backup path and verification result.

## Required verification

Minimum verification before saying “installed”:

```bash
test -f "$HOME/.hermes/skills/<skill-name>/SKILL.md"
```

Then call the agent tool:

```text
skill_view('<skill-name>')
```

Optional verification when the CLI is available:

```bash
hermes skills list
hermes skills inspect <installed-skill-name-or-identifier>
```

If linked files are expected, confirm `skill_view()` lists them or open a sample linked file.

## Safety and cleanup

- Install only the skill(s) the user requested; do not install an entire repo unless asked.
- Do not permanently delete existing local skills without explicit user approval.
- Default replacement behavior is backup-first: move an existing directory to `~/.hermes/skills/<name>.bak.<timestamp>/` before writing the new one.
- Use `rm -rf ~/.hermes/skills/<name>` only when the user explicitly requested destructive replacement or when you are deleting a partial directory that your current failed install just created.
- For repos with large assets or uncertain code, inspect before copying.
- If clone/download fails, check partial state before retrying with a different strategy.

## Reporting

Use `templates/final-report.md`. Always include:

- whether Skills Hub/tap was used or skipped;
- exact skill(s) installed;
- install location;
- verification method and result;
- any remaining repo skills left uninstalled.
