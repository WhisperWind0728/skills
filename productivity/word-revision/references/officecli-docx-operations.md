# OfficeCLI DOCX Operations

Use these patterns for safe inspect -> edit -> verify loops. Always quote paths.

## Environment

```bash
export PATH="$HOME/.local/bin:$HOME/.hermes/node/bin:$PATH"
officecli --version
```

## Prepare copies

```bash
DOCX="/path/to/input.docx"
ORIGINAL="/path/to/input.original.docx"
WORKING="/path/to/input.working.docx"
cp "$DOCX" "$ORIGINAL"
cp "$DOCX" "$WORKING"
```

## Extract baseline review data

```bash
officecli query "$WORKING" comment --json > comments.json || true
officecli query "$WORKING" trackedchange --json > trackedchanges.json || true
officecli validate "$WORKING"
```

If the document has existing reviewer comments or revisions, record that in the revision log before editing.

## Inspect structure and anchors

```bash
officecli view "$WORKING" annotated > annotated.txt
officecli get "$WORKING" / --depth 3 --json > structure.depth3.json
```

For a specific path from a query result:

```bash
officecli get "$WORKING" "/body/p[10]" --json
```

Prefer stable paths or comment anchors when available. Avoid positional edits after large insertions unless the path has been re-checked.

## Apply edits

Use OfficeCLI `set`, `add`, `remove`, or `batch` only after the target path and uniqueness are confirmed. For complex tables, comments, or unsupported operations, consider manual Word instructions rather than risky raw OOXML.

For inserting a new body paragraph after a known anchor, `officecli add` works reliably, but the inserted paragraph may inherit document defaults (often 11pt) rather than nearby body text formatting. Immediately inspect and, if needed, set paragraph/run formatting to match surrounding text:

```bash
officecli add "$WORKING" /body --type paragraph --after 'p[@paraId=12534A30]' --prop "text=$TEXT" --json
officecli set "$WORKING" '/body/p[@paraId=NEWID]' --prop 'align=justify' --prop 'font.latin=Calibri' --prop 'font.cs=Calibri' --prop 'size=12pt' --json
officecli set "$WORKING" '/body/p[@paraId=NEWID]/r[1]' --prop 'font.latin=Calibri' --prop 'font.cs=Calibri' --prop 'size=12pt' --json
```

For appending text to an existing commented paragraph, `officecli set ... --prop text=...` can preserve the comment records and anchors, but always re-query comments afterward to confirm the relevant `commentId`s still exist and remain anchored to the expected paragraph.

For acronym-table or simple annex-table additions, use a scratch copy first. `officecli add "$WORKING" '/body/tbl[N]' --type row --after 'tr[K]'` creates a blank row at the expected position and preserves validation, but may not inherit all borders/fonts from neighboring rows. Populate cells with `officecli set '/body/tbl[N]/tr[K+1]/tc[M]' --prop text=...` and set minimal formatting only when needed. Be cautious with `--from '/body/tbl[N]/tr[K]' --after ...`: in testing it duplicated a row but reported an unexpected path, so do not use copy-row mode in the real document unless you have verified the resulting row order and contents on a scratch file.

```bash
cp "$WORKING" /tmp/table-test.docx
officecli add /tmp/table-test.docx '/body/tbl[2]' --type row --after 'tr[16]' --json
officecli set /tmp/table-test.docx '/body/tbl[2]/tr[17]/tc[1]' --prop 'text=EU ETS' --json
officecli set /tmp/table-test.docx '/body/tbl[2]/tr[17]/tc[2]' --prop 'text=European Union Emissions Trading System' --json
officecli validate /tmp/table-test.docx
```

For inserting a new standalone matrix/table in the document body, first test the exact sequence on a scratch copy, then insert in production by chaining returned paths rather than relying on shifting positional indexes:

```bash
# 1. add lead-in paragraph after stable anchor and parse returned /body/p[@paraId=...]
officecli add "$WORKING" /body --type paragraph --after 'p[@paraId=ANCHOR]' --prop "text=$LEAD" --json

# 2. add caption after returned lead paragraph; style minimally to match existing captions
officecli add "$WORKING" /body --type paragraph --after 'p[@paraId=LEADID]' --prop "text=$CAPTION" --json
officecli set "$WORKING" '/body/p[@paraId=CAPTIONID]' --prop 'style=StandardWeb' --prop 'align=center' --prop 'bold=true' --prop 'italic=true' --json

# 3. add table after returned caption path, populate cells, then add a closing paragraph after the table path
officecli add "$WORKING" /body --type table --after 'p[@paraId=CAPTIONID]' --prop rows=8 --prop cols=4 --json
officecli set "$WORKING" '/body/tbl[N]' --prop 'colWidths=1453,2795,3260,2171' --prop 'border.top=single' --prop 'border.bottom=single' --prop 'border.left=single' --prop 'border.right=single' --prop 'border.insideH=single' --prop 'border.insideV=single' --json
officecli set "$WORKING" '/body/tbl[N]/tr[1]/tc[1]' --prop 'text=Gap area' --prop 'font=Calibri' --prop 'size=10pt' --prop 'bold=true' --json
officecli add "$WORKING" /body --type paragraph --after 'tbl[N]' --prop "text=$CLOSING" --json
```

`officecli add ... --after 'tbl[N]'` can insert a paragraph immediately after a table. Avoid header-cell shading unless you have validated the exact OpenXML-safe property syntax. In testing, `--prop 'shading.fill=#BFBFBF'` produced invalid DOCX because OpenXML expects fill without `#` and requires `w:shd/@w:val`; if shading is not essential, use bold headers and borders only.

For adding columns to an existing Word table, OfficeCLI may not expose a high-level column operation. Use a scratch copy and raw OOXML if necessary, then promote only after validation. Field-tested safe pattern:

1. Extract `word/document.xml`, parse the first/target `<w:tbl>`, and append `<w:tc>` cells to every `<w:tr>`.
2. Update `<w:tblGrid>` to the new column count and choose conservative widths; expect a manual Word layout check for wide tables.
3. Create new cell paragraphs/runs with matching minimal formatting from existing table cells (`Calibri`, `w:sz=21` for 10.5pt-style table text, centered paragraph for short categorical values, header bold/italic if the original header uses it).
4. Generate new `w14:paraId` values **below `0x80000000`**. Values beginning with `8`-`F` fail validation (`MaxExclusive` constraint).
5. Preserve root namespace declarations and `mc:Ignorable`: do **not** serialize the entire document with a naïve ElementTree root if it drops namespace prefixes. Safer: parse the document, serialize only the modified `<w:tbl>` fragment, then replace the first/target `<w:tbl>...</w:tbl>` string inside the original `document.xml` text. This preserves document-level namespace declarations and avoids `MarkupCompatibility Ignorable attribute is invalid` errors.
6. Validate the scratch file, query comments/tracked changes, confirm dimensions (e.g. 15×8), and verify raw XML plus annotated view before replacing the working copy.

After every edit:

```bash
# Capture stderr too: some OfficeCLI validation messages are emitted on stderr, so plain `| tee` may save an empty file.
(officecli validate "$WORKING" 2>&1 || true) | tee validate.after.txt
officecli query "$WORKING" comment --json > comments.after.json || true
officecli query "$WORKING" trackedchange --json > trackedchanges.after.json || true
officecli view "$WORKING" annotated > annotated.after.txt
```

When producing a named final copy from `working.docx`, do not assume the copy is correct just because `cp` returned successfully. Immediately verify the named final file itself: compare checksum/size to `working.docx`, run `officecli validate` on the final file, and confirm the key inserted/revised phrases from the final file's annotated view or raw `word/document.xml`.

## Verification checks

- DOCX validates or warnings are documented; if validation has a pre-existing warning/error, compare the captured baseline and post-edit messages and state that the message is unchanged rather than calling validation “passed.”
- Inserted/revised text is present in the expected section of the actual deliverable file, not only in the working copy.
- No unintended broad replacements occurred; for single-paragraph replacements, optionally compare `word/document.xml` paragraphs by `w14:paraId` between original and final to confirm only the intended paragraph changed and no paragraph IDs were added/removed.
- Existing comments/revisions still appear unless the user asked to remove/resolve them.
- TOC/page fields are left for the final Word pass.

## Failure handling

If validation fails or the target path cannot be resolved:

1. Stop editing.
2. Preserve the working copy for diagnosis.
3. Restore from original/previous backup if needed.
4. Report the exact blocker and propose a manual Word edit if fidelity risk is high.

Additional field-tested cautions:

- `officecli query "$WORKING" comment --json` returns comment records under `data.results` with the total in `data.matches`; do not assume `data.comments` exists. When checking comment preservation, parse `data.results` and inspect each record's `format.id` and `format.anchoredTo`.
- Some DOCX tables of contents are static body text rather than Word TOC fields. Before treating a TOC/page-number comment as an editable field issue, inspect `word/document.xml` for `TOC` field instructions or `officecli get` the anchor. If no TOC field exists, log it as a final Word pagination/manual-refresh check and avoid manually changing page numbers before substantive edits are complete.
- For final static-TOC page-number fixes after all substantive edits, use a narrow run-level correction only for the comment range or exact TOC entry flagged by the reviewer. Make a backup first, then test the exact `officecli set` commands on a scratch copy. For a page-number run that already contains a tab plus the number, set only the number text (for example `--prop 'text=16'`), not an explicit tab string, because OfficeCLI may preserve the existing tab and an explicit `\t16` can create a double-tab-like result.
- After a static-TOC correction, verify with both OfficeCLI and an independent raw OOXML read in a fresh process. Check that `officecli get` reports the intended run values, `officecli validate` passes, comments are still present, and the target `word/document.xml` paragraph contains the new page number and no old page number in the corrected range. If OfficeCLI and raw ZIP/XML appear to disagree, do not finalize; re-run fresh-process checks on the same `working.docx`, record checksum/size, and only mark the package verified once the persisted XML agrees.
- When deleting a paragraph that is the anchor for a reviewer comment, expect the associated comment to disappear and comment/tracked-change counts may decrease. This can be correct, but log it explicitly as an expected side effect rather than treating it as accidental comment loss. If preserving the comment is required, prefer not to delete the anchored paragraph directly; either replace its text with a minimal placeholder, move/re-anchor the comment manually in Word, or use the raw-OOXML re-anchoring recovery below on a scratch copy first.
- Field-tested recovery for preserving a deleted anchored comment: if a user needs the duplicate paragraph removed but still needs to reply to the reviewer comment, recover the comment from the pre-delete backup and re-anchor it to an adjacent surviving paragraph. In raw OOXML terms: (1) copy the original `<w:comment ... w:id="ID">...</w:comment>` entry from `word/comments.xml` in the pre-delete backup back into current `word/comments.xml` if OfficeCLI removed it; (2) insert `<w:commentRangeStart w:id="ID"/>` just after the target paragraph's `<w:pPr>` and insert `<w:commentRangeEnd w:id="ID"/>` plus a `Kommentarzeichen` run containing `<w:commentReference w:id="ID"/>` before the target paragraph's closing `</w:p>` in `word/document.xml`; (3) do not invent or renumber the existing `w:id`; (4) verify on a scratch copy first with `officecli validate`, `officecli query "$DOCX" comment --json`, raw `word/document.xml`, and annotated view. The desired result is that the deleted paragraph's `paraId` is absent, the comment ID/text is present, and `format.anchoredTo` points to the surviving paragraph.
- `officecli validate` writes validation errors to stderr in some environments; capture with `2>&1 | tee ...` when creating baseline/after logs, otherwise the saved validation file may be empty even though the terminal displayed an error.
- After each package, if a named final/revised copy is maintained in addition to `working.docx`, refresh that named copy from `working.docx` only after verification and then verify the named copy independently (text presence/checksum/annotated view). Avoid reporting a stale final copy that predates the latest edit.
- If `officecli get`/`officecli view` shows a recent edit but raw ZIP/XML inspection or a copied final file does not, suspect a resident OfficeCLI process holding unsaved in-memory state. Run `officecli close "$WORKING"` to flush/close the resident process, then re-check raw `word/document.xml`, regenerate the annotated view, and only then copy/verify the named final file. Also close any resident process for the named final before overwriting it, otherwise subsequent OfficeCLI reads may use stale cached state.
- Automated pagination substitutes such as Spire.Doc with custom fonts can help diagnose likely page shifts in Linux environments without Word/LibreOffice, but they are not authoritative for Word pagination. Use them as evidence only; for final deliverables, prefer Microsoft Word's layout/Compare pass when available.
