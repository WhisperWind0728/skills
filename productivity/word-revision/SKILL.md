---
name: word-revision
description: Interactive revision-package workflow for revising a single Word .docx with reviewer comments, using OfficeCLI for inspection/editing, Gemini CLI for English drafting when useful, and Word Compare for final visible Track Changes.
version: 1.2.8
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [Word, DOCX, reviewer-comments, revision, track-changes, OfficeCLI, Gemini, Word-Compare]
---

# Word Revision

Use this skill when the user wants to revise a **single Word `.docx`** based on reviewer comments, with controlled discussion before edits, optional Gemini-assisted English drafting, OfficeCLI-based inspection/editing, and a final file that can show revision marks in Microsoft Word.

For broader DOCX review-tool trade-offs, also consult `word-review-comments-track-changes`.

## Core strategy

Default deliverable model in Hermes/Linux environments:

```text
original.docx + clean working.docx -> Word Compare / Word COM -> tracked.docx
```

OfficeCLI is used to inspect comments, locate anchors, edit the clean working copy, and validate structure. Do **not** rely on OfficeCLI to manufacture native Word Track Changes markup. If the final deliverable must merely display revision marks in Word, generate them by comparing the original and revised files in Word. If the user requires edits authored while Track Changes is actively enabled, use Microsoft Word desktop/COM or ask the user to perform those edits locally.

## Operating modes

- **interactive-package** — default when the user wants discussion. Group comments into revision packages; prepare a brief; wait for approval; draft/apply/verify; report the package result before moving on.
- **semi-automatic-routine** — use only when the user authorizes routine low-risk edits. Still log every action and escalate ambiguity.
- **manual-compare-only** — produce a clean revised copy plus exact instructions for the user to generate the tracked version in Word.
- **cross-file-handoff** — use when a reviewer comment says material belongs in a different report/file, or the user wants to continue the issue in a new session. Do not silently edit the second file from the current document workflow. Instead, write a concise handoff Markdown file that captures the source comment(s), approved treatment in the current document, target file path, likely target sections/anchors, validation caveats, remaining decision points, candidate wording, and exact next-session commands.

## Core principles

- Never modify the only copy of the document. Work from `original` and `working` copies.
- Treat the **revision package** as the atomic unit of interaction, not every individual comment.
- Lock the revision intent, target location, and affected content before executing substantive edits.
- Use Gemini as a strategy/drafting assistant only; the agent decides anchors, scope, and file operations.
- Send Gemini structured context, not just the reviewer comment.
- In interactive discussion, if the user requests translations of reviewer comments, include the original comment and a clear translation in every subsequent comment/package brief.
- When presenting proposed English wording, state whether it was drafted by Gemini CLI or by the agent without Gemini; do not let the user infer the drafting source.
- Preserve reviewer comments by default. If a proposed edit deletes the paragraph that anchors a comment, explicitly ask whether to keep/re-anchor the comment for reviewer response before deleting it; do not assume deleting the anchor and losing the comment is acceptable.
- Validate after every applied package and maintain a revision log.
- Leave TOC/page number/field refresh until substantive edits are complete.

## Linked files

- `templates/revision-brief.md` — pre-execution brief shown to the user for each package.
- `templates/gemini-context-packet.md` — copy/paste-ready prompt structure for Gemini CLI or web UI.
- `templates/revision-log-template.md` — package status values and log fields.
- `templates/package-result-report.md` — post-apply package report before proceeding to the next package.
- `templates/final-report-template.md` — concise user-facing completion report.
- `references/revision-package-taxonomy.md` — package types, grouping rules, and escalation triggers.
- `references/gemini-involvement-guide.md` — when to use no Gemini, one drafting round, or multi-round strategy/drafting/critique.
- `references/officecli-docx-operations.md` — safe OfficeCLI command patterns for inspect/apply/verify loops.
- `references/track-changes-word-compare.md` — final Word Compare rationale, manual steps, COM outline, and final Word checks.

## Workflow

### Interactive pacing protocol

Use this optimized loop whenever the user wants to discuss reviewer comments interactively:

1. **Do not advance automatically.** After finishing one comment/package, provide a short result and wait for the user to say to continue (e.g. “下一条”) before presenting the next comment.
2. **For every comment/package discussion, present:** original reviewer comment, Chinese translation if the user requested it, current location/anchor, concise diagnosis, and 2-4 concrete treatment choices.
3. **Separate strategy from drafting.** First confirm the intended treatment; only then draft wording or call Gemini.
4. **Be explicit about drafting source.** When showing candidate English text, state whether it was drafted by Gemini CLI, by the agent without Gemini, or by Gemini then agent-edited.
5. **Use Gemini selectively.** Skip Gemini for mechanical fixes (TOC/page numbers, delivery logs, known acronym expansion, simple formatting). Use one Gemini drafting round for polished local prose. Use source-bounded strategy + drafting for technical, policy, governance, table/matrix, or placement-risk edits: provide only reviewer comment, existing document anchors, approved constraints, and explicit “do not invent facts/citations/data” instructions.
6. **Require approval before writing.** Show the final candidate text and wait for user approval before applying substantive edits to the DOCX. If a clarification/approval prompt times out, returns no explicit user choice, or returns a tool-generated fallback such as “use your best judgement”, do **not** use that as approval to write or proceed on substantive edits; re-ask or stop with the pending options. If the operation deletes or replaces a commented paragraph, explicitly ask whether the comment should be preserved/re-anchored so the user can reply to the reviewer.
7. **Apply and verify in a compact loop.** After writing, validate the DOCX, confirm text presence, check that comments remain anchored when relevant, fix obvious formatting mismatches (e.g. body font/size/alignment), update the revision log, and report only: where changed, validation result, and remaining manual checks.
8. **Keep reports lean.** Avoid detailed tool logs unless the user asks; store details in the revision log and artifact files.

### 0. Prepare copies and baseline files

Create immutable original and editable working copies. Extract existing comments and tracked changes. Validate the working copy before edits. Use the command patterns in `references/officecli-docx-operations.md`.

### 1. Build the comment map

For each reviewer comment, capture ID, author, comment text, anchor path/text, surrounding context, likely section, related comments, proposed treatment, and status. Use `templates/revision-log-template.md` for the log schema.

### 2. Group comments into revision packages

Group related comments when they address the same issue, section, table, terminology decision, or structural change. Do not process numeric order blindly. Use `references/revision-package-taxonomy.md` for common package types and escalation rules.

### 3. Prepare the pre-execution Revision Brief

For each non-trivial package, present a concise brief using `templates/revision-brief.md`. Include the involved comments, Chinese translations when requested, reviewer concern, exact location, proposed intent, operation type, Gemini plan, risks, and user decision points. Present treatment choices first; do not draft long text or execute until the user approves the treatment path unless the user authorized semi-automatic routine handling.

### 4. Use Gemini selectively

Decide Gemini involvement by risk:

- mechanical/formatting/delivery-log issues: no Gemini;
- local polished prose: one drafting round;
- technical, policy, governance, table/matrix, or ambiguous placement issues: strategy plus drafting, with optional post-edit critique.

Use `references/gemini-involvement-guide.md` and the context packet in `templates/gemini-context-packet.md`. Prefer Gemini CLI default/Auto without hard-coding `-m gemini-2.5-pro`; use fallback models only for repeated failures or explicit user request.

### 5. Review draft and confirm text

Before applying any Gemini output or agent-drafted text, check that it addresses the reviewer concern, stays within approved scope, avoids unsupported facts, matches document tone, and does not create unintended obligations or recommendations. In interactive mode, state the drafting source, show the final candidate text to the user, and wait for approval before writing. Treat timeouts, missing responses, or ambiguous acknowledgements as no approval for file writes.

### 6. Apply to the working DOCX

Use stable OfficeCLI paths or unique anchors when possible. For complex tables, comments, or unsupported operations, avoid risky raw OOXML unless the operation is fully understood; otherwise provide precise manual-edit instructions. Preserve existing reviewer comments unless the user asks to resolve/remove them.

### 7. Verify and log

After each applied package, validate the DOCX, confirm the intended text is present, check formatting consistency for newly inserted text, and update the revision log with package ID, comment IDs, approved intent, applied text, file/path, Gemini artifacts if saved, verification result, and remaining follow-up. In interactive mode, provide a concise package result report using `templates/package-result-report.md`, then stop and wait for the user's explicit go-ahead before presenting or working on the next substantive package.

### 8. Generate final tracked version

After all packages are verified in the clean working copy, generate the final visible-revision file through Microsoft Word Compare or Word COM. Follow `references/track-changes-word-compare.md`. Final Word checks should include comments, tracked changes, TOC/fields, page numbers, tables, and layout.

### 9. Final workspace cleanup

When the user says the revision task is complete or asks to clean the workspace, create a lean handoff state rather than leaving every OfficeCLI/Gemini scratch artifact in the project root:

1. Keep only the durable surface files in the working folder: `README.md`, `original.docx`, `working.docx`, the final named revised copy, primary `revision-log*.md`, reviewer-reply drafts if any, final validation output, and final checksum file.
2. Move process artifacts into a timestamped hidden archive directory such as `.process-archive-YYYYMMDD/`, preserving relative paths and writing a `manifest.md`. Prefer archival/move over permanent deletion unless the user explicitly requests irreversible deletion.
3. Typical process artifacts to archive: `apply-*`, `comments-*`, `annotated-*`, `trackedchanges-*`, `validate-after-*`, `validate-before-*`, `get-*`, `inserted-*`, `anchor-*`, `scratch-*`, `test-*`, `working.before-*`, temporary PDFs, raw OOXML/debug summaries, Gemini prompt/output files, and auxiliary font/test folders.
4. After cleanup, update or create `README.md` so a future user can immediately see final deliverables, processed comments, validation caveats, archive location, and remaining manual Word tasks.
5. Validate `working.docx` before refreshing the final named copy, then copy `working.docx` to the final named copy and compute final checksums after copying. Do not run OfficeCLI inspection on the final named copy after checksum generation if byte-identical checksums are being used as evidence.

### Cross-file reviewer-comment handoff

When a comment in the current document asks whether content should move to a separate report, preserve the current document's role and avoid scope creep:

1. Identify the exact source comment(s), reviewer, and issue.
2. Record what was already done in the current document: diagnostic text retained, recommendations softened, comments preserved, validation status, and relevant anchors.
3. Inspect the target file only enough to find likely landing sections and baseline caveats; do not apply substantive edits to the target unless the user explicitly starts that file's workflow.
4. Write a standalone handoff file in the current working folder, named clearly (for example `HANDOFF-comment-28-recommendations-transfer.md`). Include target file path, likely target headings/anchors, validation caveats, candidate treatment options, candidate wording if useful, and exact commands for the next session to create a safe working copy and baseline validate.
5. In the final user report, give only the handoff path and a copy-paste prompt for the next session.

## Validation checklist

Before reporting completion:

- original and working copies exist;
- comment map/revision log exists;
- every package is `verified`, `deferred`, or `not-applicable` with a reason;
- `officecli validate` passes or warnings are documented;
- final tracked version is produced or clear Word Compare instructions are provided;
- remaining manual checks are listed.

## Reporting

Use `templates/final-report-template.md`. Keep reports concise: processed comments/packages, working copy path, tracked copy path or pending compare step, log path, and manual checks still required.

In interactive comment-by-comment work, after applying and verifying a package, report only the result for that package (what was inserted/changed, validation status, remaining manual checks) and stop. Do not introduce the next comment/package in the same response unless the user explicitly asks to continue; wait for the user's go-ahead so unresolved discussion about the just-applied edit is not skipped.

## Pitfalls

- Do not edit the original directly.
- Do not let Gemini decide locations or perform file operations.
- Do not prompt Gemini with comment-only context.
- Do not paste the whole document unless global restructuring truly requires it.
- Do not apply AI text without checking for invented facts, overstatement, or scope creep.
- Do not update TOC/page numbers before substantive edits are complete.
- Do not claim native Track Changes were authored unless Word desktop/COM actually created them.
- If you need a final named copy to be byte-identical to `working.docx`, run validation before the final `cp` and compute checksums after copying. OfficeCLI validation/inspection can rewrite DOCX package bytes even when the semantic document content is unchanged, so validating the final named copy after checksum creation may invalidate byte-for-byte checksum claims.
- When `officecli add --json` reports an inserted paragraph as text such as `Added paragraph at /body/p[@paraId=...]`, extract that path from the `data`/`message` string and verify with `officecli get`; do not rely only on exact full-text matching in `officecli view annotated`, because annotated output may split runs or symbols and cause false negatives.
