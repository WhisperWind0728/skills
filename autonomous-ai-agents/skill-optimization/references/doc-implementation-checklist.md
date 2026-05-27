# Documentation–Implementation Consistency Checklist

Use after changing a skill’s `SKILL.md`, linked files, scripts, templates, or examples.

## Linked files

- [ ] Every linked file mentioned in `SKILL.md` exists.
- [ ] `skill_view(skill_name)` lists the linked files.
- [ ] Important linked files can be opened with `skill_view(skill_name, file_path=...)`.
- [ ] Case-specific details are in `references/`, not cluttering main flow.
- [ ] Long prompts/templates are in `references/` or `templates/`, not repeated in the main doc.

## Modes and features

- [ ] Every mode documented in `SKILL.md` is implemented or clearly marked manual/custom.
- [ ] Default mode is safe and obvious.
- [ ] Review-only vs apply-changes behavior is clear when relevant.
- [ ] Scope/output options are either implemented in scripts or labeled as requiring customization.

## Scripts

For every script:

- [ ] Has usage docstring.
- [ ] Has safe defaults.
- [ ] Emits structured output when used for planning/validation.
- [ ] Has meaningful error messages.
- [ ] Ignores log/backup/temp directories when scanning trees.
- [ ] Does not perform destructive operations unless explicitly requested.
- [ ] If it writes files or calls external services, it supports dry-run or requires an execution flag.
- [ ] If it is serial, docs do not imply built-in concurrency.
- [ ] If it claims resume/skip behavior, state files actually support it.

## Commands and paths

- [ ] Example commands use realistic paths or clearly say scripts must be copied / referenced by skill path.
- [ ] Commands quote paths that may contain spaces.
- [ ] Commands create required output directories before redirecting into them.
- [ ] Environment assumptions are documented.

## User preferences and durable context

- [ ] Durable user preferences are preserved when relevant.
- [ ] Temporary task details are not baked into the generic skill.
- [ ] Environment assumptions are labeled as environment-specific, not universal.
- [ ] User-facing report style matches known durable preferences when applicable.
- [ ] Project-specific paths, model quirks, or quota lessons are moved to case references unless broadly reusable.

## Validation and cleanup

- [ ] Syntax checks are documented for executable files.
- [ ] Smoke test exists or is explicitly unnecessary.
- [ ] Cleanup happens only after validation/reporting.
- [ ] Cleanup policy distinguishes default cleanup from destructive/deep cleanup.

## Version and report

- [ ] Version was bumped appropriately.
- [ ] Final report includes files changed, validation performed, and limitations.
