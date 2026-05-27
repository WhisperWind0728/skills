---
name: quantstudy
description: Generate concise daily quant/CQF learning notebooks and matching Obsidian notes from user-provided daily task checklists, including official-documentation lookup, sequential day handling, and verification.
---

# QuantStudy Daily Workflow

Use this skill when the user gives a daily quantitative-learning / CQF / Python data-analysis task and asks for explanations, notebook generation, or daily Obsidian notes.

Common triggers:

- “今日量化学习任务...”
- “接下来是 dayN 内容...”
- “第 N 日内容...”
- “生成新笔记”
- “更新 dayN 的笔记”
- A checklist containing 学习项 / 产出 / 验收
- Any request involving `notebooks/*.ipynb` plus CQF/量化 daily notes

## User-specific paths

From Hermes WebUI/container, use:

```text
Project workspace: /workspace/quant-study
Notebook directory: /workspace/quant-study/notebooks
CQF / quant plans: /workspace/quant-study/notes/plans
Quant-study archive: /workspace/quant-study/archive
Obsidian quant notes: /vault/6 - Main Notes/Quant/Notes
CQF daily notes: /vault/6 - Main Notes/Quant/CQF/CQF笔记
```

Important workspace hygiene: all quantstudy/CQF working files, notebooks, local notes, plans, helper scripts, exports, and migration artifacts must live somewhere under `/workspace/quant-study/` (for example `notebooks/`, `notes/`, `notes/plans/`, `src/`, `reports/`, or `archive/`). Do **not** create quantstudy files directly in `/workspace`; keep `/workspace` root for project folders only.

Windows equivalent for the notes folder:

```text
F:\ObsidianFiles\Work\6 - Main Notes\Quant\CQF\CQF笔记
```

Important: write Obsidian files through `/vault/...`, not `/mnt/f/...`.

## Output contract

For normal daily learning tasks, unless the user explicitly asks for only one file, create or update both:

1. Requested notebook:

```text
/workspace/quant-study/notebooks/<requested_filename>.ipynb
```

2. Sequential Obsidian note:

```text
/vault/6 - Main Notes/Quant/CQF/CQF笔记/dayN.md
```

For weekly review / workspace-note tasks, also mirror the requested `notes/*.md` files into the Obsidian quant notes folder:

```text
/vault/6 - Main Notes/Quant/Notes/<same_filename>.md
```

If the weekly review is part of the ongoing CQF daily sequence, create the next sequential CQF daily summary note as well. Do **not** force a new notebook when the user only requested Markdown notes.

### Day-number rule

- If the user says “更新 dayN”, update that exact `dayN.md`.
- If the user asks for a new day but does not specify local note number, inspect existing `day*.md` files and choose the next number.
- If the user gives a course/calendar label like “Day 9” while local notes are at `day3.md`, keep local file sequence (`day4.md`) and mention the course label inside the note if useful.
- If the user gives a batch of original course labels and asks to remap them sequentially (e.g. “原 Day13-19 按顺序变成 day7-13，一个一个来”), process only the first uncompleted mapped day in the current turn unless they explicitly ask to continue. Update plan headings/checklists to show both labels, e.g. `Day 13（本地 day7）：DataFrame 基础`, and leave the next original day unchecked/pending.

Existing reference from this workflow:

- `day1.md`：NumPy 切片、布尔索引与广播
- `day2.md`：NumPy 统计与随机数
- `day3.md`：Matplotlib 基础作图
- `day4.md`：作图模板：双轴图与 1x2 子图
- `day5.md`：252 天收益率模拟与风险可视化 Mini Project
- `day6.md`：Week 1 复盘：NumPy + Matplotlib 基础
- `day7.md`：DataFrame 基础（原计划 Day 13）
- `day8.md`：筛选、排序、增删改列（原计划 Day 14）
- `day9.md`：时间索引与收益率（原计划 Day 15）
- `day10.md`：滚动窗口与重采样（原计划 Day 16）
- `day11.md`：第一次上网获取真实数据（原计划 Day 17），使用 Akshare `stock_zh_a_daily` 下载 `sz000001` 至 `/workspace/quant-study/data/raw/akshare_sz000001_daily_20210515_20260515.csv`，脚本 `/workspace/quant-study/src/fetch_single_stock.py`
- `day12.md`：真实数据清洗（原计划 Day 18），清洗 `/workspace/quant-study/data/raw/akshare_sz000001_daily_20210515_20260515.csv` 至 `/workspace/quant-study/data/processed/akshare_sz000001_daily_20210515_20260515_cleaned.csv`，质量报告同目录，模板 notebook `/workspace/quant-study/notebooks/data_quality_check_template.ipynb`
- `day13.md`：Week 2 复盘（原计划 Day 19），生成 `/workspace/quant-study/notes/week2-review.md`、`/workspace/quant-study/reports/week2_review_sz000001_overview.png`，并更新 `question_bank.md`、A股字段/复权/数据目录笔记

## Style

The user prefers:

- 简洁中文
- Short runnable examples
- Practical quant framing: returns, volatility, risk, distributions, time series
- Enough theory to pass 验收, not long textbook explanations
- Clean Obsidian notes without extra index pages or clutter

## Procedure

### 1. Load related skills

At task start, load these if available/relevant:

- `obsidian`
- `quant-study-workspace-setup`

For daily CQF/quant note generation, load `quant-study-workspace-setup` as a lightweight path/convention reference only: use its workspace/Obsidian path rules, but do **not** run workspace initialization, Git checks, Git commits, or directory setup unless the user explicitly asks to initialize/migrate/repair the workspace.

### 2. Parse the daily task

Extract:

- Topic/title
- Learning checklist
- Requested notebook filename/path
- Requested Markdown note path(s), especially `notes/*.md`
- Acceptance criteria
- Required exercise count
- Whether official documentation lookup is required
- Whether the task is a new day, a weekly review, or an update to an earlier day

If the prompt updates an earlier day, update both the relevant notebook and `dayN.md` instead of creating a new note.

If the prompt is a weekly review (e.g. “Week 1 复盘”) with checklist items that reference local files like `notes/Pandas速查.md` or `量化学习总索引.md`, inspect `/workspace/quant-study/notes/plans/`, `/workspace/quant-study/notes/index.md`, and the Obsidian Quant folders; then create/update the requested local Markdown files, mirror them to `/vault/6 - Main Notes/Quant/Notes/`, create the next sequential CQF daily summary note when applicable, and mark matching local/Obsidian plan checklist items complete after verification.

### 3. Determine target note number

When uncertain, inspect existing notes with `search_files(target="files")` under:

```text
/vault/6 - Main Notes/Quant/CQF/CQF笔记
```

Choose the next available `dayN.md`. Do not overwrite an existing day unless the user explicitly asked to update it.

### 4. Official docs lookup

If the task asks to check official docs, verify official URLs before writing.

Preferred sources:

- NumPy: `https://numpy.org/doc/stable/...`
- pandas: `https://pandas.pydata.org/docs/...`
- Matplotlib: `https://matplotlib.org/stable/...`
- Python: `https://docs.python.org/3/...`
- SQLite: `https://www.sqlite.org/lang_select.html` or other relevant `sqlite.org` pages for SQL basics
- SQL practice: `https://sqlzoo.net/wiki/SELECT_basics` when the plan explicitly says SQLZoo
- SciPy: `https://docs.scipy.org/doc/scipy/...`
- statsmodels: `https://www.statsmodels.org/stable/...`
- scikit-learn: `https://scikit-learn.org/stable/...`

If browser automation is unavailable in Hermes WebUI (for example Chrome is not installed), verify documentation URLs with a lightweight terminal/Python `urllib.request` status check instead of stopping or installing Chrome:

```bash
python3 - <<'PY'
import urllib.request
for url in ['https://www.sqlite.org/lang_select.html']:
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=20) as r:
        print(url, r.status)
PY
```

Record in both notebook and note:

- At least one official documentation path
- One concrete API question answered from the docs

Example:

```text
文档路径：https://numpy.org/doc/stable/reference/generated/numpy.percentile.html
问题：np.percentile(returns, 5) 中的 5 是什么？
答案：它是 q 参数，表示 0 到 100 的百分比位置。
```

### 5. Generate the notebook

Create valid `.ipynb` JSON directly with `write_file` or `execute_code`.

Notebook structure:

1. Title and goals/checklist
2. Imports
3. Concept sections with concise explanation
4. Runnable examples
5. Quant-style example where useful
6. Exercises requested by the user
7. Official docs section if required
8. 验收答案

Use reproducible randomness:

```python
np.random.seed(42)
```

Standard simulated returns snippet:

```python
returns = np.random.normal(loc=0.0005, scale=0.02, size=252)
```

Matplotlib tasks must use object-oriented API:

```python
fig, ax = plt.subplots()
ax.plot(x, y, label='data')
ax.set_title('Title')
ax.set_xlabel('X label')
ax.set_ylabel('Y label')
ax.legend()
plt.show()
```

pandas tasks should usually include:

```python
df.head()
df.info()
df.describe()
```

and concise indexing examples such as `.loc[]` / `.iloc[]` when relevant.

### 6. Generate/update the Obsidian note

Write concise Markdown to the correct `dayN.md`.

Include:

- `# dayN｜主题`
- Corresponding notebook path
- Completed checklist
- Core concepts
- A **complete runnable Python code block** copied/condensed from the notebook code cells so the user can run the whole demo directly from Obsidian
- Official docs record, if required
- Exercise list
- 验收答案

Important user preference: do **not** provide only “核心代码” / short snippets in CQF daily notes. The Obsidian note must contain the full runnable code needed to reproduce the notebook result, while still keeping explanations concise.

### 7. Verification before final response

Always verify the artifacts that the task actually required.

For daily notebook + Obsidian-note tasks, verify:

- Notebook exists
- Notebook JSON parses
- `nbformat == 4`
- Notebook contains required key APIs/topics
- Notebook code cells parse with `ast.parse`; Markdown Python code blocks parse when possible
- For generated reusable functions/templates, verify added parameters are actually used in the function body (e.g. `volume_alpha` must feed `alpha=volume_alpha`, not remain hard-coded)
- Avoid overfitting verification to one literal implementation string. If a notebook demonstrates multiple modes via a loop/list (for example `for how in ['inner', 'left', 'right', 'outer']`) rather than repeated literal calls like `how='inner'`, treat that as valid after confirming the runnable code covers all required cases.
- If dependencies are available and the daily Obsidian note includes a self-contained runnable Python block, optionally execute that extracted block from a temporary file under `/workspace/quant-study/archive/` to catch runtime errors; remove the temporary file afterward. Do not execute notebooks wholesale unless requested.
- If dependencies are unavailable, still do static notebook inspection by printing/reviewing relevant code cells rather than relying only on keyword checks. For pandas notebooks in minimal containers where `import pandas` fails, do **not** install pandas unless execution is requested; instead validate notebook JSON, parse code cells with `ast.parse`, inspect CSV files with Python stdlib `csv`, and verify required API names/content are present. If `execute_code` lacks pandas but the project terminal environment has it, run pandas-dependent verification with `terminal` from `/workspace/quant-study` and reserve `execute_code` for file writing / stdlib-only checks.
- When generating `.ipynb` JSON programmatically, watch for accidental literal newlines inside string literals (e.g. `print('\n...')` becoming a real newline between quotes after JSON/source splitting). Run `ast.parse` on every code cell; if it fails with “unterminated string literal”, patch the cell to use `print()` plus `print('...')` or escape the backslash as `\\n`.
- When embedding runnable Python code inside a Python script that writes Markdown, avoid using the same triple-quote delimiter for the outer Python string and inner SQL/Python strings. Example pitfall: `r'''... cur.execute('''CREATE TABLE ...''') ...'''` breaks the generator script with `SyntaxError`. Use different delimiters (`r"""...'''SQL'''..."""`) or escape the inner quotes, then verify with `ast.parse` and execute the extracted code block.
- When generating math-heavy Markdown notes with LaTeX braces (`\sum_{i=1}^n`, `\begin{cases}`, `\sqrt{dt}`), do not wrap the whole note in a Python f-string just to insert a code block; single `{}` in LaTeX will be interpreted by f-string parsing and can cause `SyntaxError: single '}' is not allowed`. Prefer a raw template with a sentinel like `__CODE__`, then `template.replace('__CODE__', code)`, or escape every literal brace. Still run the generator script once and parse/execute extracted Python code blocks.
- For AkShare multi-stock download tasks, use a reproducible script pattern rather than ad-hoc terminal snippets: normalize symbols (`000001 -> sz000001`, `600000 -> sh600000`), default to 5-10 liquid A-share symbols, call `ak.stock_zh_a_daily`, add metadata columns (`symbol`, `adjust`, `fetch_date`, `interface_name`, `interface_version`, `documentation_url`), standardize CSV columns across all symbols, write one raw CSV per symbol under `/workspace/quant-study/data/raw/`, and write a JSON+CSV manifest recording symbols, date range, rows, status/errors, AkShare version, interface name, and docs URL. Verify with `python3 -m py_compile`, run the script, inspect manifest, and validate each CSV with Python stdlib `csv` for expected columns/row counts. Record the exact rerun command in the daily Obsidian note.
- For AkShare A-share/ETF **minute-line** pulls, first try EastMoney APIs (`stock_zh_a_hist_min_em` / `fund_etf_hist_min_em`) when date-window support is needed. If EastMoney fails with `RemoteDisconnected` / connection aborts, fallback to Sina `stock_zh_a_minute(symbol='sh600000'/'sz000001', period='1', adjust='')`, then filter `day` to the China trading date. `stock_zh_a_minute` also worked for ETF symbols such as `sz159516`. Keep the primary error in the manifest so the fallback is auditable.
- For multi-timeframe intraday indicators (e.g. 15/30/60min MACD/KDJ), `ak.stock_zh_a_minute(symbol='sh600326'/'sz159516', period='15'/'30'/'60', adjust='')` returns historical bars (observed 1970 rows) for both A-shares and ETF `159516`. Do **not** filter to only today's rows before computing MACD/KDJ; keep history for indicator warmup, then require the latest bar date to equal the current China trade date before triggering a live signal.
- For reusable real-time A-share signal monitors under `/workspace/quant-study`, prefer a standalone project folder such as `/workspace/quant-study/realtime-signal-monitor/` containing `realtime_signal_monitor.py`, `src/signal_monitor/`, `config/signal_watchlist.csv`, `data/state/`, and `logs/`. Externalize the watchlist to the project-local `config/signal_watchlist.csv` with columns `code,name,kind,enabled,notes`, so symbols can be added/disabled without editing Python. For Feishu delivery, support both incoming webhook (`FEISHU_WEBHOOK_URL`) and official `larksuite/cli`: `lark-cli im +messages-send --chat-id oc_xxx --text ... --idempotency-key ...` or via `npx -y @larksuite/cli@latest`. lark-cli setup in Hermes may require either existing Hermes `FEISHU_APP_ID`/secret then `lark-cli config bind --source hermes --identity bot-only`, or a separate CLI app via `lark-cli config init --force-init --new` when Hermes Feishu app credentials are absent, then `lark-cli auth login --recommend`. Run `lark-cli config bind --help` first because it requires user confirmation of identity policy (`bot-only` safer for bot alerts, `user-default` for personal-resource access).
- Obsidian note exists
- Note contains title, notebook path, checklist, official docs URL if required, and acceptance answers

For weekly review / local workspace-note tasks, verify:

- Requested `notes/*.md` files exist under `/workspace/quant-study/notes/`
- The same requested Markdown notes are mirrored under `/vault/6 - Main Notes/Quant/Notes/`
- The next sequential CQF daily summary note exists under `/vault/6 - Main Notes/Quant/CQF/CQF笔记/dayN.md` when the review is part of the ongoing daily CQF sequence
- Supporting files mentioned in the checklist were created/updated (e.g. `Pandas速查.md`, `量化学习总索引.md`)
- Local and Obsidian index links are updated if appropriate
- Matching items in `/workspace/quant-study/notes/plans/*.md` and the corresponding Obsidian plan are checked only after the corresponding artifact exists
- Markdown Python code blocks parse with `ast.parse` where possible
- For Week 3 / multi-asset reviews, if the checklist asks for an aggregate analysis result, generate a real reproducible report under `/workspace/quant-study/reports/` (CSV plus Markdown/JSON summary when useful), not just a written summary. Use the processed long-panel CSV when available, compute monthly returns/rankings with pandas in `terminal` if needed, record the exact report paths in `notes/weekN-review.md` and the sequential daily note, and execute the embedded reproduction code during verification.
- When a weekly review asks to update durable process notes such as `数据清洗流程.md` or `数据目录规范.md`, patch/append concise version-management rules and mirror the updated files to Obsidian; verify local and Obsidian mirror contents match exactly.
- For tool/template consolidation days such as “工具层模板整理”, prefer durable script templates under `/workspace/quant-study/src/templates/` plus a concise `src/templates/README.md`, not only Markdown snippets. Also create/update a local template index note such as `/workspace/quant-study/notes/模板总表.md`, mirror it to `/vault/6 - Main Notes/Quant/Notes/模板总表.md`, create the sequential CQF day note, and mark the matching plan checklist only after artifacts exist. Verification should include `python3 -m py_compile` for template modules, `ast.parse` of Markdown Python code blocks, and a small runtime smoke test that imports the template functions and runs the intended pipeline on existing sample data when dependencies/data are available.
- For market/trading-foundation days such as “数学直觉补强 + 交易基础补充”, create each requested local `notes/*.md` file and mirror it to `/vault/6 - Main Notes/Quant/Notes/`. Use lightweight web verification for sources: YouTube links can be checked via the YouTube oEmbed endpoint when transcript tooling is unavailable; A-share rules should be grounded in official exchange/government pages where possible (e.g. SSE/SZSE trading mechanism/overview for T+1, price limits, order types, auction/execution; gov.cn/MOF/Tax authority pages for stamp tax). The daily note should explicitly answer why theoretical signals do not equal real execution, covering at least T+1, price limits, suspension, ST/delisting, stamp tax/costs, liquidity, slippage, and order matching. Verification should confirm local/Obsidian mirrors match, required terms are present, source URLs return HTTP 200/oEmbed metadata, and embedded Python examples parse/run if included.

Example verification:

```python
from pathlib import Path
import json
nb = Path('/workspace/quant-study/notebooks/FILE.ipynb')
note = Path('/vault/6 - Main Notes/Quant/CQF/CQF笔记/dayN.md')
nbj = json.loads(nb.read_text(encoding='utf-8'))
assert nbj['nbformat'] == 4
assert note.exists()
```

Do not run all notebook cells unless the user asks for execution or the environment has the needed dependencies. JSON validation is sufficient for file-generation tasks.

### 8. Final response

Keep it brief:

```text
已完成 dayN。

Notebook:
/workspace/quant-study/notebooks/...

Obsidian:
/vault/6 - Main Notes/Quant/CQF/CQF笔记/dayN.md

已验证：notebook JSON 有效，笔记包含验收答案/官方文档路径。
```

## Pitfalls

- Do not write notes to `/mnt/f/...` in Hermes WebUI/container.
- Do not skip docs lookup when explicitly requested.
- Do not only explain; actually write the notebook and note.
- For plotting/notebook snippets that reference `df`, `returns`, or template functions, include a preceding data-preparation cell/snippet or a guard such as `if 'df' not in globals(): ...`; otherwise users who run a section after restarting/skipping cells get `NameError: name 'df' is not defined`.
- Do not stop after notebook generation; create/update the daily note too.
- Do not overwrite the wrong `dayN.md`; inspect existing files when uncertain.
- Do not force Ubuntu/Jupyter dependency installation; the user may run notebooks in Windows VS Code. Only install dependencies if execution is explicitly required.
- If an earlier daily task is revised, patch/update the existing note and notebook rather than creating a new note.
- If the requested notebook filename and local note number differ, keep both: notebook follows the requested filename, note follows local sequential `dayN.md`.
- For weekly review tasks where the user asks for `notes/weekN-review.md`, keep outputs in `/workspace/quant-study/notes/`, mirror those notes to `/vault/6 - Main Notes/Quant/Notes/`, update the Obsidian plan/index, and create the next sequential CQF daily summary note if this is part of the ongoing daily CQF flow. Do not invent a notebook unless requested.
