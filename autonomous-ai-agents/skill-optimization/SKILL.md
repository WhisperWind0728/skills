---
name: skill-optimization
description: Systematically review or improve an existing Hermes skill by turning real-world lessons into a cleaner, more operational, lower-token, testable skill with linked scripts/references, versioning, validation, and smoke tests.
version: 1.4.1
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [skills, hermes, optimization, refactoring, workflow, validation, smoke-tests]
---

# Skill Optimization: turn experiential skills into operational skills

Use this skill when the user asks to review, refine, optimize, simplify, operationalize, or generalize an existing Hermes skill, especially when the skill came from a real project and has become long, case-specific, costly to load, hard to execute, or hard to verify.

Core goal: **preserve hard-won practical lessons while making the skill shorter, clearer, safer, more reusable, more operational, and easier to validate.**

Typical triggers: “重新审视这个 skill”, “这个 skill 有冗余吗?”, “把这些优化建议落实到 skill 里”, “把实战经验沉淀成可复用流程”, “优化 skill 的 skill”, “给 skill 仓库瘦身”, “哪些 skill 可以清除/归档”.

## Operating modes

### `review-only`

Use when the user asks to review, audit, inspect, or identify possible improvements. Load the skill and important linked files, diagnose issues, and propose concrete changes. **Do not edit** unless the user explicitly asks to apply changes.

### `apply-changes`

Use when the user asks to modify, optimize, implement suggestions, or “按照上述思路进行优化”. Edit the target skill and linked files, bump version, re-load the skill, validate, and report concisely.

When reviewing this skill itself, default to `review-only` unless the user asks to apply changes.

## Core principles

- Preserve valuable real-world lessons; move case-specific lessons to references rather than deleting them.
- Keep main `SKILL.md` focused on triggers, decisions, phases, validation, reporting, and pitfalls.
- Move long examples, case studies, prompts, templates, and scripts into linked files.
- Prefer operational guidance: exact commands, state files, manifests, validation steps, smoke tests, rollback points.
- Avoid unsafe over-automation. Side-effectful runners must default to dry-run or require explicit execution flags.
- Version the skill after meaningful changes.
- Re-load the skill after edits to confirm linked files are recognized.
- Run syntax checks or smoke tests whenever scripts or executable workflows are added or modified.

## Linked files

- `references/decision-guide.md` — when not to optimize, patch vs rewrite, extraction thresholds, target structure, scripting, versioning, safety, pitfalls.
- `references/scoring-rubric.md` — diagnostic scoring dimensions with evidence-based 0/1/2 scoring.
- `references/doc-implementation-checklist.md` — checklist for ensuring `SKILL.md` claims match linked files/scripts and durable user context.
- `templates/smoke-test-checklist.md` — reusable smoke-test plan for optimized skills.
- `templates/final-report-template.md` — final report, review-only report, and quick-review structures.
- `scripts/audit_skill_structure.py` — lightweight structural audit for a skill directory or `SKILL.md`.

## Workflow

### Phase 1 — Load and map

1. Load the target skill with `skill_view(target_skill)`.
2. Note purpose, triggers, workflow, code blocks, case-specific material, dependencies, environment assumptions, pitfalls, validation, linked files, and version.
3. If linked files exist, inspect important ones with `skill_view(target_skill, file_path=...)`.
4. Identify what belongs in the main skill vs linked files.

Deliverable:

- `review-only`: concise review map and issue list.
- `apply-changes`: internal edit plan.

### Phase 2 — Diagnose

Use `references/scoring-rubric.md` for complex reviews or when a score is useful. Use `scripts/audit_skill_structure.py` for quick structural checks.

Check for:

| Problem | Typical fix |
|---|---|
| Main doc too long or code-heavy | Move scripts/examples/references into linked files |
| Case details mixed into generic flow | Move to `references/<case-study>.md` |
| Repeated manual procedure | Add helper script, exact commands, or template |
| Risky side effects | Add backup, dry-run, confirmation, rollback |
| No resumability | Add state/manifest/log files |
| No validation | Add checks, smoke tests, or validation script |
| Docs exceed implementation | Align docs or mark feature manual/custom |
| Reports too verbose | Use concise final-report template |

Before recommending changes, consult `references/decision-guide.md` for when not to optimize and patch-vs-rewrite choice.

### Phase 3 — Choose target shape

Keep the main skill compact. Move supporting detail to:

- `references/` for case studies, prompts, API/model notes, decision guides.
- `scripts/` for repeatable inspect/plan/run/validate/state helpers.
- `templates/` for configs, report shapes, smoke-test checklists.

Only add scripts when they reduce repeated error-prone work or improve safety/validation. Do not script one-off judgement calls.

### Phase 3b — Slim a skill repository safely

Use when the user asks to reduce the number or size of installed skills rather than refactor one skill:

1. Run `skills_list` first to get the active registry count and categories.
2. Inspect on-disk size under `~/.hermes/skills` with a small script that finds directories containing `SKILL.md`, sums file sizes, and sorts largest first.
3. Produce deletion candidates in tiers instead of deleting immediately:
   - low-frequency/strongly niche skills;
   - dependency-heavy or platform-specific skills;
   - overlapping skills where one workflow can cover another;
   - large skills that should be archived or slimmed, not necessarily deleted.
4. Respect explicit keep/exclude instructions from the user, even if the skill appeared in a prior candidate list.
5. Do not infer that a recently modified skill was agent-created or redundant based on mtime alone. If ownership is unclear, label it as “recent/needs confirmation”; if the user says a skill is user-created or should be kept, exclude it from processing unless they later explicitly ask to archive/modify it.
6. Prefer archive over permanent deletion: move candidates to `~/.hermes/skills-archive/<timestamp>/...` preserving relative paths.
7. After archiving, prune empty directories only, then verify:
   - `skills_list` count changed as expected;
   - explicitly kept skills still exist in `~/.hermes/skills`;
   - sampled archived skills no longer exist in the active tree;
   - archive contains the expected number of `SKILL.md` directories.
8. Report only the archive path, moved count, active count, and key verification results unless the user asks for full logs.

### Phase 4 — Refactor safely

In `apply-changes` mode:

1. Preserve original intent and hard-earned pitfalls.
2. Move case-specific details, long code, prompts, and templates out of `SKILL.md`.
3. Add explicit success conditions, safe defaults, validation, and cleanup rules.
4. Use `skill_manage(action='patch')` for small fixes and `skill_manage(action='edit')` for major rewrites.
5. Write linked files with `skill_manage(action='write_file')`.
6. Bump version according to `references/decision-guide.md`.

### Phase 5 — Align docs with implementation

Use `references/doc-implementation-checklist.md`. Minimum checks:

- Every linked file mentioned in `SKILL.md` appears in `skill_view` linked files.
- Every documented mode is implemented or clearly marked manual/custom.
- Every script has usage, safe defaults, meaningful errors, and ignore rules for log/backup/temp directories when scanning.
- Side-effectful runners require explicit execution flags.
- Environment assumptions and durable user preferences are correctly scoped.

Patch immediately when docs and implementation disagree.

### Phase 6 — Validate

Minimum validation:

1. Re-load target skill with `skill_view(target_skill)`.
2. Confirm version changed if edits were meaningful.
3. Confirm linked files are listed and critical ones open.
4. Run syntax checks for scripts.
5. Run a light smoke test when executable workflow logic changed.
6. Fix issues found during validation.

For Python scripts:

```bash
python3 -m py_compile path/to/skill/scripts/*.py
python3 path/to/skill/scripts/audit_skill_structure.py path/to/skill_dir
```

For workflow scripts, use `templates/smoke-test-checklist.md`.

### Phase 7 — Report

Use `templates/final-report-template.md` when useful. Include:

- new version;
- main structural changes;
- files added/modified;
- validation performed;
- remaining limitations.

Avoid dumping the entire skill unless requested.

## Safety rules

- Do not delete or replace a skill without explicit user request.
- Do not edit in `review-only` mode unless the user asks to apply changes.
- Do not remove case-specific lessons; move them to references.
- Do not claim automation exists unless implementation exists.
- Do not run destructive smoke tests.
- Do not leave runners defaulting to overwrite files or call external services.
- Do not hide known limitations.
