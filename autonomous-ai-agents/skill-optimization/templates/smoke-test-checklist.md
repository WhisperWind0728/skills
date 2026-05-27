# Smoke Test Checklist for Optimized Skills

Use this when a skill gains or changes executable workflow logic, especially scripts that inspect, plan, transform, run, validate, or clean up files.

## Setup

- [ ] Create a tiny fixture under `/workspace` or another safe temp directory.
- [ ] Use fake/minimal data; do not use valuable user files.
- [ ] Include at least one normal input and one edge case relevant to the script.
- [ ] Include a backup/log/temp folder if the script scans directories, to confirm ignore rules.

## Plan / inspect step

- [ ] Run inspect or plan command.
- [ ] Confirm command exits successfully.
- [ ] Confirm output is structured if expected, usually JSON.
- [ ] Confirm expected files/items are included.
- [ ] Confirm ignored backup/log/temp files are excluded.

## Transform / generate step

- [ ] Run transform/chunk/split/generate command on the fixture.
- [ ] Confirm outputs are created in expected location.
- [ ] Confirm output counts and names are plausible.
- [ ] Confirm original/source files remain intact unless the script explicitly transforms copies.

## Runner dry-run step

- [ ] Run runner without execution flag.
- [ ] Confirm it reports planned work.
- [ ] Confirm it does not write final outputs or call external services if dry-run is supposed to prevent that.
- [ ] Confirm execution requires an explicit flag such as `--execute`, `--apply`, or `--yes`.

## Validation step

- [ ] Run validation command.
- [ ] Confirm structured findings are produced.
- [ ] Confirm both clean and intentionally suspicious fixture cases behave as expected.
- [ ] Confirm heuristic warnings are labeled appropriately, not treated as absolute truth.

## State / resume step, if applicable

- [ ] Confirm state/log/manifest file is created.
- [ ] Confirm completed/skipped/failed records are written correctly.
- [ ] Confirm rerun skips completed items by default if documented.
- [ ] Confirm there is a way to force rerun when needed.

## Cleanup step, if applicable

- [ ] Confirm default cleanup does not delete source files, reports, or needed manifests.
- [ ] Confirm deep/destructive cleanup requires explicit user request or execution flag.

## Final verification

- [ ] Run syntax checks, e.g. `python3 -m py_compile scripts/*.py`.
- [ ] Reload the skill with `skill_view`.
- [ ] Confirm linked files appear.
- [ ] Document any remaining limitations in the final report.
