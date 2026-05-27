---
name: obsidian-weekly-execution-plan
description: Create or revise a weekly execution plan in the user's Obsidian vault by synthesizing Quant, English, and fitness source plans into a week folder with daily schedule notes and verified internal links.
---

# Obsidian Weekly Execution Plan

Use this skill when the user asks to create a weekly plan, revise a week after poor execution, or generate a new `week NN` folder under the Obsidian vault, especially when the plan combines:

- Quant/CQF learning
- English learning
- Fitness/nutrition

Common triggers:

- “帮我写第二周的计划”
- “计划执行得不顺利，怎么增强执行力”
- “遵循 `F:\ObsidianFiles\Work\6 - Main Notes` 里三个文件夹下各自的 `plans` 文件夹中的主旨”
- “创建 week 02 / week 03 daily schedule”

## User paths

In Hermes/WebUI use `/vault/...`, not `/mnt/f/...`.

Windows path:

```text
F:\ObsidianFiles\Work
```

Hermes path:

```text
/vault
```

Weekly execution plans live under:

```text
/vault/2026/week NN/
/vault/2026/week NN/总计划week-NN.md
/vault/2026/week NN/daily schedule/
```

Source plan roots:

```text
/vault/6 - Main Notes/Quant/plans
/vault/6 - Main Notes/English/plans
/vault/6 - Main Notes/fitness/plans
```

Useful source files:

```text
/vault/6 - Main Notes/Quant/plans/README.md
/vault/6 - Main Notes/Quant/Notes/course_tracking.md
/vault/6 - Main Notes/English/plans/README.md
/vault/6 - Main Notes/English/plans/weekly-schedule.md
/vault/6 - Main Notes/fitness/plans/README.md
/vault/6 - Main Notes/fitness/plans/Plans/phase-1/weekly-schedule.md
/vault/6 - Main Notes/fitness/plans/Plans/phase-1/nutrition-plan.md
```

## Procedure

### 1. Load prerequisite skills

Load `obsidian`. If the weekly plan includes Quant/CQF, also load `quantstudy` and `quant-study-workspace-setup` for path/progress conventions only; do not initialize workspace or create daily notebooks unless explicitly asked.

### 2. Inspect source plans and current progress

Before writing a new week, inspect relevant source plans:

- Quant: `README.md`, current week plan (`week0-8/weekN.md`), and `Notes/course_tracking.md` if present.
- English: `README.md` and `weekly-schedule.md`.
- Fitness: phase-specific `weekly-schedule.md` and `nutrition-plan.md`.

If the user says their prior week execution failed, also inspect the previous weekly daily schedule notes and summarize actual completion patterns:

- checkbox completion counts per day;
- any `小结` / `总结` sections;
- late-week collapse pattern;
- material feedback, e.g. HN/news okay for reading but poor for listening, long podcast too hard, TED/BBC/VOA/transcript materials better.

### 3. Choose quant sequence from durable progress, not from calendar guess

Use `course_tracking.md` or latest CQF day note to determine current Quant stage. Example learned case:

- `course_tracking.md` said Week 4 complete and ready for Week 5 / CQF M1L1-M1L2.
- Therefore the next execution week used Quant Day34-Day40, not the user's visible “week 02” calendar number.

If there is ambiguity, inspect plan files and latest `day*.md` under:

```text
/vault/6 - Main Notes/Quant/CQF/CQF笔记
```

### 4. Use execution-oriented plan design

For a week after poor execution, do not simply make an ideal full-day plan. Build an execution plan:

- Quant remains the main task if the user says “量我觉得没问题” or similar. Use substantial daily blocks, e.g. `90-120min 主学习 + 15-30min 收尾记录`, not a trivial 25min minimum.
- English follows the source principle: interest-driven, scaffolded, no naked long podcast listening. Prefer TED / TED-Ed / BBC Learning English / VOA Learning English / Reuters/CNBC short clips with transcript/subtitles. Buzzing/HN can be used for topic selection and reading, not necessarily listening.
- Fitness follows the current phase plan. For this user, phase-1 currently uses a chest/back/shoulders/legs split:
  - Mon: chest + core
  - Tue: back + biceps/triceps
  - Wed: recovery + core
  - Thu: shoulders + biceps/triceps
  - Fri: legs, waist-friendly
  - Sat: Zone 2 + stretching
  - Sun: rest
- Keep daily checkboxes fewer than the previous over-detailed plan.
- Include a short “if plan starts collapsing” priority rule: preserve Quant, shrink English to 10min, simplify workout, do not repay debt by staying up late.
- Add a `今日记录` section to every daily note: quant done, English material/output, workout/waist state, diet rough notes, next first step.

### 5. Create standard folder/file structure

Create:

```text
/vault/2026/week NN/总计划week-NN.md
/vault/2026/week NN/daily schedule/mon.md
/vault/2026/week NN/daily schedule/tue.md
/vault/2026/week NN/daily schedule/wed.md
/vault/2026/week NN/daily schedule/thu.md
/vault/2026/week NN/daily schedule/fri.md
/vault/2026/week NN/daily schedule/sat.md
/vault/2026/week NN/daily schedule/sun.md
/vault/2026/week NN/daily schedule/english-log.md
```

Refuse to overwrite if the target `week NN` folder already exists unless the user explicitly asks to revise it.

### 6. Link style

For Markdown links with spaces in paths, URL-encode spaces. Example:

```markdown
[→](./daily%20schedule/mon.md)
[量化学习计划](../../6%20-%20Main%20Notes/Quant/plans/README.md)
```

Prefer Markdown links for relative cross-folder references so they can be validated mechanically. Use local daily links from the master weekly plan and `./english-log.md` from daily notes.

### 7. Verify links before final response

Parse every Markdown file under the new week folder and verify internal Markdown links and wikilinks resolve to existing files.

Report only:

- final folder structure;
- which source principles were followed;
- link-check count and missing link count.

Do not include long implementation logs unless asked.

## Pitfalls

- Do not assume “Week 02” means Quant Week 2. Use current Quant progress from `course_tracking.md` / latest day notes.
- Do not reduce Quant too much when the user says Quant volume is fine; execution redesign should mainly reduce friction and over-checklisting around English/fitness/diet.
- Do not make HN/news the default listening material after the user reports it is hard to listen to; use TED/BBC/VOA/transcript sources for listening.
- Do not create many nutrition checkboxes. The user prefers rough diet records and later AI analysis.
- Do not use Obsidian wikilinks for relative paths like `[[../../...]]`; they may not resolve. Use Markdown relative links with URL-encoded spaces and verify.
- Do not overwrite an existing week folder without an explicit revision request.
