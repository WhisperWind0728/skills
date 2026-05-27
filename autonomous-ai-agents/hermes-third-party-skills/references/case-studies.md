# Case Studies

Concrete examples preserved from prior installs. Use as pattern matches, not as mandatory workflows.

| Repo | Layout | Strategy | Key pitfall |
|---|---|---|---|
| `obra/superpowers` | `skills/<name>/SKILL.md` | Skills Hub tap/search/install | tap does not install skills |
| `hugohe3/ppt-master` | `skills/<name>/SKILL.md` | infer `skills-sh/...` after layout confirmation | search table can truncate identifiers |
| `op7418/guizang-ppt-skill` | Claude Code skill dir with assets | copy actual skill directory | copying only `SKILL.md` misses assets |
| `KKKKhazix/khazix-skills` | multiple root dirs | copy each requested root skill dir | Hermes CLI may be unavailable |
| `forrestchang/andrej-karpathy-skills` | `skills/karpathy-guidelines/SKILL.md` | raw `SKILL.md` fallback worked | clone/copy command timed out |

## `obra/superpowers`

Findings:

- Repo contains multiple skills under `skills/`.
- Adding the tap does not install anything by itself.
- `using-superpowers` is a useful entry-point skill.

Reliable path discovered:

```bash
hermes skills tap add obra/superpowers
hermes skills search superpowers
hermes skills inspect skills-sh/obra/superpowers/using-superpowers
hermes skills install skills-sh/obra/superpowers/using-superpowers --yes
```

## `hugohe3/ppt-master`

Finding: when `hermes skills search` truncates table output, infer the full identifier from `skills/<name>` only after confirming repo layout.

Example identifier:

```bash
skills-sh/hugohe3/ppt-master/ppt-master
```

Verification should include both CLI inspection and `skill_view()` when possible.

## `op7418/guizang-ppt-skill`

Finding: official Claude Code install target was `~/.claude/skills/magazine-web-ppt`. Moving/copying that actual skill directory into Hermes made it loadable:

```text
~/.hermes/skills/magazine-web-ppt/SKILL.md
```

The skill included assets such as `motion.min.js`; copying only `SKILL.md` would have been incomplete.

## `KKKKhazix/khazix-skills`

Finding: repo used multiple root-level skill directories:

```text
neat-freak/SKILL.md
hv-analysis/SKILL.md
khazix-writer/SKILL.md
```

Reliable path: clone once, copy each requested directory into `~/.hermes/skills/`, then verify each with `skill_view()`.

## `forrestchang/andrej-karpathy-skills`

Finding: repo exposes:

```text
skills/karpathy-guidelines/SKILL.md
```

A clone/copy command timed out in the WebUI environment. Because the target skill was a single `SKILL.md` with no required linked files, raw URL fallback worked:

```text
https://raw.githubusercontent.com/forrestchang/andrej-karpathy-skills/main/skills/karpathy-guidelines/SKILL.md
```

Installed path:

```text
~/.hermes/skills/karpathy-guidelines/SKILL.md
```

Verification: `skill_view('karpathy-guidelines')` loaded successfully.
