# Skill Optimization Decision Guide

Use this reference for detailed judgement calls while keeping the main `SKILL.md` compact.

## When not to optimize

Do **not** modify a skill, or recommend only minimal changes, when:

- It is already short, single-purpose, and easy to execute.
- The requested change is speculative rather than based on repeated use.
- No operational pain has appeared yet.
- The user only asked for review-only.
- Optimization would make the skill more abstract but less useful.
- A new script/template would be harder to maintain than the original prose.

In these cases, report “leave as-is” or propose a tiny patch instead of a refactor.

## Light patch vs full rewrite

Use `skill_manage(action='patch')` when:

- One section is stale.
- One command/path is wrong.
- One checklist item is missing.
- A linked file needs a small correction.

Use `skill_manage(action='edit')` or a full main-doc rewrite when:

- Workflow order is wrong.
- Main doc is bloated or dominated by case-specific content.
- Multiple sections conflict.
- The skill’s structure prevents safe execution.
- You need to introduce new operating modes or a new architecture.

## Size and extraction thresholds

Use these as heuristics, not hard rules:

```text
<150 lines     compact
150–300 lines  acceptable
300–500 lines  review for extraction
>500 lines     strongly consider moving code/cases/prompts to linked files
```

Also consider extraction when:

- `SKILL.md` contains more than 2 long code blocks.
- It contains more than one real-project case.
- A prompt/template appears repeatedly.
- A command sequence has 3+ dependent steps.
- Validation requires parsing structured output.

## Target skill structure

A well-optimized skill usually has:

```text
SKILL.md
references/
  <domain>-case-study.md
  prompt-templates.md
  model-or-api-notes.md
  scoring-rubric.md
scripts/
  audit_skill_structure.py
  inspect_<thing>.py
  plan_<workflow>.py
  run_<workflow>.py
  validate_<output>.py
  state_utils.py
templates/
  config.example.yaml
  smoke-test-checklist.md
  final-report-template.md
```

Recommended main `SKILL.md` sections:

1. Trigger conditions and output shape.
2. Operating modes.
3. Core principles.
4. Linked files and when to use them.
5. Environment assumptions.
6. Phased workflow.
7. Validation and repair.
8. Cleanup/reporting.
9. Pitfalls.

## When to script

Add a helper script when at least one is true:

- The same code block would be reused 2+ times.
- The command sequence has 3+ dependent steps.
- The task requires parsing, filtering, diffing, or structured validation.
- Manual execution is error-prone.
- A dry-run/plan step would improve safety.
- Skill itself lacks basic structure/version metadata.

Do **not** add a script when:

- The step is a one-off judgement call.
- The task depends heavily on human interpretation.
- The script would create side effects without clear backup/rollback.
- A one-line command is clearer than a script.

Good scripts have:

- CLI usage in docstring.
- Safe defaults.
- Clear input/output files.
- JSON output for plans/manifests/validation.
- Dry-run mode for side-effectful operations.
- Ignore rules for logs/backups/temp files.
- Meaningful exit codes and error messages.

## Versioning guidance

- Patch version: small doc/script fixes, typo, path correction, minor validation improvement.
- Minor version: new linked file, new mode, new script, meaningful workflow change.
- Major version: changed skill purpose, output structure, or backward-incompatible workflow.

Examples:

```text
2.2.0 -> 2.2.1  # small corrections
2.2.1 -> 2.3.0  # new script or mode
2.x -> 3.0.0    # major rewrite or new architecture
```

## Safety rules

- Do not delete or replace a skill without explicit user request.
- Do not edit in review-only mode unless the user asks to apply changes.
- Do not remove case-specific lessons; move them to references instead.
- Do not claim automation exists unless the script implements it.
- Do not run destructive commands in smoke tests.
- Do not leave a runner defaulting to overwrite files; require explicit execution flags.
- Do not hide known limitations; document them clearly.

## Common pitfalls

- Over-optimizing the main doc while losing the tacit lesson that made the skill valuable.
- Moving code to scripts but forgetting to list them in `SKILL.md`.
- Adding options to the docs that are not implemented in scripts.
- Making scripts too specific to the original case.
- Letting smoke-test fixtures get accidentally included by plan scripts.
- Treating heuristic validation as absolute truth.
- Bumping version inconsistently or not at all.
- Forgetting to re-load the skill after editing.
