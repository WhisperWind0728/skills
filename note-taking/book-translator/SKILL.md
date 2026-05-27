---
name: book-translator
description: End-to-end workflow for converting a book PDF to Markdown with MarkItDown, splitting it into a clean Obsidian two-level outline, and translating with Gemini CLI using adaptive modes, batching, validation, repair, and resumable logs.
version: 2.2.3
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [obsidian, markdown, markitdown, books, chapter-splitting, translation, gemini-cli, pdf]
---

# Book Translator: efficient PDF/Markdown → split chapters → Gemini translation

Use this skill when the user has a book PDF or MarkItDown-generated Markdown and wants a clean Obsidian-friendly split and/or publication-quality Chinese translation.

Canonical output shape:

```text
Book Folder/
  Book.pdf
  Book.md                    # MarkItDown source; keep when available
  Front Matter/
    Front Matter.md
  Part 01/                   # or Step 01, Book 01, Section 01, Act 01...
    Chapter 00.md            # part intro/title/epigraph when needed
    Chapter 01.md
  Back Matter/
    Glossary.md
    Acknowledgments.md
    Table of Contents.md
```

Core rule: **preserve the book's real hierarchy, but keep the output minimal**. Do not add generated index pages, `Source: [[...]]` links, metadata blocks, or separators unless the user explicitly asks.

## Linked files

Use these instead of pasting long code into the chat whenever possible:

- `scripts/inspect_book_markdown.py` — inspect MarkItDown output, likely headings, trailing TOC, formfeeds, and risk signals.
- `scripts/split_book_markdown_template.py` — configurable splitter template; customize boundary rules per book.
- `scripts/translation_plan.py` — classify files as short/normal/risky/list, apply translation scope, group short files, suggest chunk sizes.
- `scripts/chunk_markdown.py` — generate paragraph-aware chunk boundaries from a translation plan.
- `scripts/run_gemini_translation.py` — lightweight resumable Gemini runner for `zh_only` output; dry-run by default, `--execute` to translate.
- `scripts/validate_translation.py` — compare translated files with English/source split backup and flag low ratio, strong/weak abrupt tails, warnings, fences, and suspicious terms.
- `scripts/state_utils.py` — helper for `.translation-log/state.json`, resume, skip-passed files, and usage records.
- `references/the-game-case-study.md` — concrete case study moved out of the main skill.
- `references/prompt-templates.md` — long/short prompt templates and short-file batch protocol.

## Environment defaults

Common user paths:

```text
Windows vault: F:\ObsidianFiles\Work
WSL vault:     /mnt/f/ObsidianFiles/Work
WebUI mount:   /vault
```

Gemini CLI in the WebUI container may require:

```bash
export PATH="$HOME/.local/bin:$HOME/.hermes/node/bin:$PATH"
gemini --version
```

If `gemini` is missing in WebUI but Node/npm are available under `~/.hermes/node`, restore it with:

```bash
export PATH="$HOME/.local/bin:$HOME/.hermes/node/bin:$PATH"
npm install -g @google/gemini-cli
mkdir -p "$HOME/.local/bin"
ln -sf "$HOME/.hermes/node/bin/gemini" "$HOME/.local/bin/gemini"
gemini --version
```

If headless calls fail with “Please set an Auth method”, run an interactive OAuth login once:

```bash
GEMINI_NO_BROWSER=1 gemini --skip-trust
# choose “Sign in with Google”, open the printed URL, paste the authorization code
```

Then smoke-test the preferred Auto/default Gemini 3 route without `-m`:

```bash
gemini --skip-trust --output-format text --prompt 'Reply with exactly: READY'
```

The interactive status bar should show something like `Auto (Gemini 3)`; use `/model` only interactively to inspect/change the default, then exit or kill the interactive process so it does not linger.

MarkItDown in the WebUI container may be:

```bash
$HOME/.venvs/markitdown/bin/markitdown
```

Always quote paths because vault folders often contain spaces.

## Operating modes

Choose the cheapest mode that still satisfies the user’s quality requirement.

| Mode | Use when | Translation strategy | Validation |
|---|---|---|---|
| `fast` | short book/document, clean Markdown, low risk, user wants speed | whole chapters or large chunks; batch short files | file-level only, repair obvious failures |
| `standard` | default for normal books | dynamic chunking; batch short files; risk-aware smaller chunks | chunk/file validation, repair suspicious files |
| `strict` | long book, messy OCR/PDF, sensitive/risky content, publication-quality requirement | conservative chunking, lower concurrency, detailed logs | chunk/file/whole-book validation + repair manifest |

Default to `standard` unless the user asks for speed (`fast`) or the source is clearly high-risk/long/messy (`strict`).

## Phase 1 — Convert

If only a PDF is present, convert with MarkItDown before splitting. Do not split directly from PDF unless MarkItDown is unavailable and the user agrees.

```bash
BASE="/path/to/Book Folder"
"$HOME/.venvs/markitdown/bin/markitdown" "$BASE/Book.pdf" -o "$BASE/Book.md"
```

Then inspect the result with `scripts/inspect_book_markdown.py`.

Success conditions:

- Source `.md` exists and has plausible size/line count.
- Formfeeds, broken headings, and trailing TOC candidates are known.
- Source PDF and `.md` are preserved.

## Phase 2 — Inspect and split

Detect before splitting:

- Front matter before the first real part/chapter.
- First-level headings: `PART`, `STEP`, `BOOK`, `SECTION`, `ACT`, etc.
- Second-level headings: `CHAPTER`, named chapters, or book-specific labels.
- Back matter: `GLOSSARY`, `ACKNOWLEDGMENTS`, `NOTES`, `BIBLIOGRAPHY`, `INDEX`, `Table of Contents`.
- Broken/OCR headings and duplicate trailing TOC headings.

Split rules:

- Keep original PDF and MarkItDown source `.md` in the book folder.
- Create only `Front Matter/`, real first-level folders, and `Back Matter/`.
- Use simple file names such as `Chapter 00.md`, `Chapter 01.md`, `Glossary.md`.
- Remove `\f` formfeeds from split files.
- Back up existing generated split folders before overwriting.
- Use `scripts/split_book_markdown_template.py` as the starting point, copied/customized per book. Do not run the template with placeholder paths.

Success conditions:

- Split files are non-empty and formfeed-free.
- No generated clutter (`Source: [[...]]`, `Chapter Index`, `Master Index`) appears.
- The folder tree matches the book’s real hierarchy.
- Existing generated split folders, if any, were moved to a recoverable backup before overwrite.

## Phase 3 — Back up and initialize resumable state

Before translating, copy the clean English/source split to a recoverable backup. Prefer a unified log tree unless the user wants an ultra-clean book folder:

```text
Book Folder/.translation-log/
  state.json
  usage.json
  manifests/
  backups/
  repairs/
  chunks/
  reports/
```

If keeping the book folder clean is more important, place bulky backups under `/vault/.trash`, but still record their paths in `.translation-log/state.json`.

State requirements:

- Record `phase`, `mode`, `source_backup`, `completed_files`, `failed_files`, and `skipped_files`.
- Record Gemini quota baseline at start when available: `.translation-log/usage.json`.
- On resume, skip target files that already exist and pass validation against the source backup.

## Phase 4 — Plan translation for cost and quality

Use `scripts/translation_plan.py` to classify files before calling Gemini, then `scripts/chunk_markdown.py` to generate paragraph-aware chunk boundaries for non-short files. Planning/validation scripts ignore default log/backup folders such as `.translation-log`, `.trash`, `_backup`, `backup`, and `backups`.

Typical commands after copying linked scripts into a task-local `scripts/` folder, or replacing `scripts/...` with the skill script path:

```bash
mkdir -p "$BASE/.translation-log"
python scripts/translation_plan.py "$BASE" --mode standard --scope all > "$BASE/.translation-log/translation_plan.json"
python scripts/chunk_markdown.py "$BASE" --plan "$BASE/.translation-log/translation_plan.json" > "$BASE/.translation-log/chunks.json"
```

Always inspect `translation_plan.json` before running Gemini, especially the `skip`, `kind`, and `chunk_size` fields.

### Dynamic chunk sizing

Start larger for low-risk text; shrink only for risk signals or validation failures.

| Source type | Suggested strategy |
|---|---|
| Very short files `<1200` chars | batch multiple files; combined source usually `<6000` chars |
| Normal narrative | `5000–7000` chars/chunk in `standard`; up to `8000` in `fast`; `3500–5000` in `strict` |
| Dialogue-heavy | `3500–5000` chars/chunk |
| Sensitive/explicit/high-risk | `1000–2500` chars/chunk |
| Lists/glossary/tables | `1200–2500` chars/chunk |
| Repeated failure | paragraph-level |

Risk signals include explicit/sexual terms, forum/message headers, field reports, pickup-community terminology, long lists/glossaries, OCR noise, and repeated validation failures. Do not force every file into small chunks by default. The word `set` alone is too common to be a risk signal; treat it as risky only with pickup-community context.

### Short-file batching

Batch short files by default to reduce prompt overhead:

- Eligible: each file `<1200` chars, combined source usually `<6000` chars.
- Use explicit `<<<FILE: relative/path.md>>>` markers.
- Require Gemini to preserve markers exactly so outputs can be split back.
- Validate each returned file separately.

### Scope options

Ask or infer only when it materially matters:

- `translate_scope=all` — default.
- `body_only` — skip front matter/back matter.
- `body_plus_front_matter` — skip index/TOC/long notes.
- `skip_index_and_toc` — save tokens on index/TOC-heavy books.

These are implemented in `scripts/translation_plan.py --scope ...`; verify the resulting `skip` flags before running translation.

### Output options

Default to `zh_only`. Support when requested:

- `zh_only` — overwrite split files with Chinese translation. Supported by `scripts/run_gemini_translation.py`.
- `bilingual_paragraph` — English paragraph followed by Chinese paragraph; plan/chunk scripts can be reused, but writer must be customized.
- `bilingual_file_pair` — keep English and Chinese as separate files/folders; plan/chunk scripts can be reused, but writer must be customized.

## Phase 5 — Translate with Gemini CLI

Prefer Gemini CLI Auto/default for Gemini 3 quality. In this environment, **do not assume `gemini-3-pro` is a valid explicit model ID**.

```bash
export PATH="$HOME/.local/bin:$HOME/.hermes/node/bin:$PATH"
gemini --skip-trust --output-format text --prompt "$PROMPT"
```

Use `gemini-2.5-pro` only as fallback for specific chunks/files that repeatedly fail under Auto/default.

Before long jobs, smoke test both default and fallback if needed:

```bash
printf 'Hello.' | gemini --skip-trust --output-format text --prompt '翻译成中文，只输出译文。'
printf 'Hello.' | gemini --skip-trust -m gemini-2.5-pro --output-format text --prompt '翻译成中文，只输出译文。'
```

Concurrency:

- `fast`: up to 3 for low-risk/short batches.
- `standard`: default 2.
- `strict`: 1–2.
- Reduce to 1 on 429/capacity/timeouts/truncation spikes.

Prompt policy:

- Use the long prompt for first calls, high-risk chunks, and repairs.
- Use the short prompt for routine normal chunks to reduce repeated prompt tokens.
- Keep a tiny global glossary, usually 10–20 essential terms max.
- Add chapter-specific terms only for relevant files.
- Do not paste a whole-book glossary into every chunk.

For semi-automated `zh_only` runs, copy linked scripts into a task-local `scripts/` folder or use the skill script paths. Run the runner in dry-run mode first, inspect the planned work, then run with `--execute`:

```bash
python scripts/run_gemini_translation.py "$BASE" \
  --plan "$BASE/.translation-log/translation_plan.json" \
  --chunks "$BASE/.translation-log/chunks.json"

python scripts/run_gemini_translation.py "$BASE" \
  --plan "$BASE/.translation-log/translation_plan.json" \
  --chunks "$BASE/.translation-log/chunks.json" \
  --execute --retry-fallback
```

The runner is intentionally conservative and currently serial: it writes state, supports short-file batches and paragraph-aware chunks, retries optional fallback for invalid units, and skips completed files. For higher concurrency, use external orchestration only after validating the serial plan. For bilingual output, customize the writer instead of using the default overwrite behavior.

## Phase 6 — Validate; never trust exit code alone

A successful Gemini CLI exit can still be incomplete. Validate every merged file and, in `standard`/`strict`, every chunk or batch item.

Core checks:

| Check | Suspicious when |
|---|---|
| translation/source ratio | long files often `<0.25` |
| CJK/source ratio | long files often `<0.18` |
| tail completeness | strong: comma/dash/colon or strong half-phrase; weak: long file ending in `的/了` |
| output pollution | Gemini warnings, code fences, model explanations |
| chunk/batch integrity | missing/duplicated chunk IDs or `<<<FILE:...>>>` markers |
| term sanity | known bad translations such as `pickup` → `皮卡` in pickup-community context |

Use `scripts/validate_translation.py` against the English/source split backup. Ratios are heuristics: inspect before repairing if a file is very short, mostly lists, poetry, or table-like.

## Phase 7 — Repair only what is suspicious

When validation flags a file or chunk:

1. Locate the English/source backup.
2. Back up the suspect translation under `.translation-log/repairs/`.
3. Retry only the suspect file/chunk, not the whole book.
4. Shrink chunk size; if needed, split paragraph-level.
5. Fallback to `gemini-2.5-pro` only for the specific failing chunk/file.
6. Save candidates and a repair manifest.
7. Atomically replace the final `.md` only after validation passes.

On reruns, skip files that already pass validation. This is mandatory for long books to avoid wasting quota.

## Phase 8 — Optional terminology consistency pass

For domain-heavy books, run a lightweight script scan before using more Gemini calls. Look for known risky terms, untranslated leftovers, or inconsistent renderings. Only send local, suspicious snippets back to Gemini when script checks are insufficient.

For pickup-community books, specifically guard against `pickup` → `皮卡`, and check terms such as `routine`, `neg`, `opener`, `set`, `sarge`, and `AMOG` in context.

## Phase 9 — Completion report and cleanup

Before deleting anything:

1. Run final validation.
2. Record Gemini current quota if possible.
3. Write or update concise `Translation Report.md` only if useful or requested.
4. Report to the user briefly, prioritizing Gemini daily quota: `before% → after%，本任务消耗 delta%` when baseline exists.
5. If no baseline exists, say exact task-specific Gemini consumption cannot be reconstructed.

Cleanup levels:

- **Default cleanup**: delete temporary chunks, failed partial outputs, empty backups, and obvious candidates; keep `Translation Report.md`, `summary.json`, `usage.json`, and source backup unless the user wants deeper cleanup.
- **Deep cleanup**: only after user requests/approves; may delete `.translation-log/`, source split backups, repair candidates, and task-specific `.trash` residue.

Usually keep:

- Source PDF.
- MarkItDown source `.md`.
- Final translated folder tree.
- Optional `Translation Report.md` / compact summary.

Default final response should stay concise: Gemini quota delta if known, cleanup category summary, and confirmation of remaining final deliverables. Do not dump call counts, chunk counts, retry counts, or file sizes unless asked.

## Process cleanup

- Headless Gemini calls (`gemini --prompt ...`) should exit after each call.
- Use interactive Gemini CLI only to inspect `/model` or status; then exit or kill it.
- After long/background jobs, check for stale interactive sessions.
- Do not leave translation scripts running without `.translation-log/state.json` and visible logs.

## Pitfalls

- Do **not** use `deep_translator`, `GoogleTranslator`, or ad-hoc public translation endpoints for publication-quality translation.
- Do **not** translate entire long books in one prompt.
- Do **not** use high concurrency blindly; it can increase rate limits, truncations, and repair work.
- Do **not** overwrite source split files without an English/source backup.
- Do **not** add Obsidian index/source clutter unless requested.
- Do **not** rely only on CJK-vs-Latin ratio; truncated Chinese may still be mostly CJK.
- Do **not** treat explicit `gemini-3-pro` as equivalent to CLI `Auto (Gemini 3)`.
- Watch for trailing Table of Contents, broken OCR headings, and split part/chapter titles across lines.
