# Skill Optimization Scoring Rubric

Use this rubric in `review-only` mode, or before/after major optimization work. Score each dimension:

```text
0 = missing or actively harmful
1 = partial / inconsistent / needs work
2 = good enough for routine reuse
```

Always include brief evidence for low scores or controversial scores. Evidence can be a quoted section, a missing linked file, a script behavior, or a mismatch between docs and implementation.

## Dimensions

| Dimension | 0 | 1 | 2 |
|---|---|---|---|
| Clarity | Workflow unclear; reader cannot tell what to do first | Main steps exist but order or success criteria are fuzzy | Clear phases, triggers, outputs, and success criteria |
| Reusability | Hardcoded to one case/project | Mostly generic but still contains case leakage | Generic workflow with case details isolated in references |
| Operationality | Mostly prose; no executable guidance | Some commands/templates but manual glue required | Exact commands/scripts/templates for repeated steps |
| Safety | Destructive actions lack backup/dry-run | Some safety guidance but incomplete | Dry-run/backup/rollback/confirmation rules are explicit |
| Validation | No validation or only “looks good” | Some checks, no structured output or smoke test | Validation scripts/checklists and smoke tests exist |
| Token efficiency | Main doc overloaded with code/cases/prompts | Some extraction but still bulky | Main doc concise; long material in linked files |
| Drift control | Docs claim things not implemented | Some mismatch risk; linked files not fully checked | Docs and scripts aligned; limitations explicit |
| Resumability/traceability | No state/log/manifest | Logs exist but not systematic | State/manifest/report conventions are clear |
| Maintainability | No naming/versioning convention | Some conventions but inconsistent | Clear naming, versioning, and update rules |
| User-fit | Ignores user preferences/report style | Partially aligned | Explicitly preserves durable user preferences where relevant without baking in temporary task details |

## Interpreting score

```text
0–7    high-priority refactor
8–13   usable but worth improving
14–18  solid operational skill
19–20  mature; only case-driven refinements needed
```

## Review output format

```text
Score: X/20
Strongest areas:
- ...
Weakest areas:
- ...
Evidence:
- <dimension>: <specific support for score or issue>
Recommended changes:
1. High priority ...
2. Medium priority ...
3. Optional ...
```

## Evidence examples

```text
Validation: 2/2
Evidence: SKILL.md requires py_compile after script changes and templates/smoke-test-checklist.md exists.

Drift control: 1/2
Evidence: SKILL.md documents concurrency, but run_*.py is serial and the limitation is not stated.
```

Do not overfit the score. Use it to make reviews consistent, not to replace judgement.
