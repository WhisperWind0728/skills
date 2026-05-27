---
name: study-plan-from-course-docs
description: Build a structured learning plan from one or more source course/planning documents, compare coverage, identify gaps, expand missing supporting topics, and save plan artifacts into an Obsidian vault or local markdown files.
version: 1.0.0
author: Hermes Agent
license: MIT
---

# Study Plan From Course Documents

Use when a user has:
- a course outline / syllabus / book of contents
- an existing learning plan that needs review or optimization
- a desire for a concrete phase-based, week-based, or day-based roadmap
- an Obsidian vault or markdown destination for the outputs

This workflow is especially useful when the user wants both:
1. a practical learning path, and
2. full coverage of the source material.

## Goals

Produce one or more of:
- optimized learning plan
- full-coverage curriculum map
- daily checklist / execution plan
- Obsidian-friendly checkbox template
- supplementary-topics note describing what must be learned outside the source curriculum

## Inputs to gather

At minimum collect:
- source curriculum document(s)
- existing study plan (if any)
- target output location (optional but preferred)
- user priority: practical path, full coverage, or both

Optional but helpful:
- daily/weekly study time
- prior completed prerequisites
- desired delivery format (plain markdown, checkbox template, table, Obsidian note)

## Workflow

### 1. Read the source documents first

Read the curriculum outline and extract:
- module names
- lecture / chapter IDs
- supporting materials (whiteboards, exercises, assignments, Excel/Python packs, notes)
- missing-title placeholders (e.g. lectures listed only as "see filename")

Read the user's current plan and identify:
- what is already covered
- what is too broad
- what is missing
- where granularity drops off

### 2. Decide the planning mode

There are two common modes:

#### A. Practical path mode
Optimize for ability-building first.
Reorder content if necessary so the user reaches usable competence quickly.

Typical order:
- tools / setup / data basics
- foundation modules
- applied/risk/strategy modules
- advanced/specialized modules later

#### B. Full coverage mode
Every lecture/chapter from the source must appear explicitly in the schedule.
Use this mode when the user says things like:
- maximize use of the course
- make sure every course is included
- verify nothing is omitted

When full coverage matters, create a coverage map table:
- item
- included?
- week(s)
- treatment type (deep study / practical demo / concept coverage / filename-to-verify)

### 3. Compare curriculum vs plan explicitly

Do not assume a module-level mention means full coverage.
Check lecture-by-lecture or chapter-by-chapter.

A reliable method:
- list every source item explicitly
- mark whether it appears in the plan
- identify missing items
- identify items only vaguely referenced
- add them back with explicit week placement

### 4. Expand supporting topics outside the curriculum

For practical learning plans, add a separate section for "must learn outside the course".
This often includes:
- data interfaces and market data quirks
- Python library docs
- backtesting and evaluation methodology
- market microstructure / execution basics
- math intuition resources
- data cleaning / data engineering basics
- research workflow / note-taking / output habits
- factor-research basics when relevant to quant or investing workflows

For each topic include:
- why it matters
- what subtopics must be understood
- minimum competency goal
- minimum deliverable/output

### 4.5 Integrate a supplemental plan into an existing daily checklist

When the user asks whether a supplemental/"other work" document has been folded into an existing week/day plan, and then asks to integrate it:
1. First compare the supplemental document's explicit insertion map against the existing plan by week and by required deliverable. Do not treat conceptual overlap as complete integration if named outputs are missing.
2. Classify each supplemental category as: fully integrated, partially integrated, not needed in this horizon, or missing.
3. When editing the plan in place, preserve the original file by writing a timestamped or descriptive backup first, e.g. `*.before-other-work-integration.md`.
4. Prefer minimal additive edits that keep the user's existing week/day structure intact. Add missing bullets under the closest existing day rather than rewriting the whole plan unless asked.
5. For quant-study plans, common missing integration items are explicit data-quality notes, market microstructure/transaction constraints, official library documentation habits, and SciPy/financial-calculation notes.
6. After writing, verify by directly reading the file and counting/locating critical inserted terms. If search tools behave unexpectedly with non-ASCII text or regex punctuation, use a small Python script with `Path.read_text(...).count(term)` as a fallback.

### 5. Produce layered outputs

Best practice is to generate plans in layers, not just one document.

Recommended sequence:
1. optimized master plan
2. full-coverage supplement (if user wants all source material included)
3. short-horizon daily checklist (e.g. first 4-8 weeks)
4. Obsidian checkbox template if the user uses Obsidian

### 6. Obsidian delivery format

If writing into an Obsidian vault:
- use markdown with clear headings
- add YAML frontmatter if useful
- use checkbox lists for execution notes
- use wikilinks to related notes when appropriate
- use stable folder placement specified by the user

If the vault is on Windows and accessed from Linux/WSL, translate paths like:
- `F:\Vault\...` -> `/mnt/f/Vault/...`

Verify the target path exists before writing.
If it doesn't exist, create directories.

### 7. Daily checklist design

When the user wants daily tasks:
- include learning object
- concrete actions
- expected output artifact
- acceptance / verification criteria
- optional "need to search web" section

This is more actionable than vague day plans.

A useful structure per day:
- Learning object
- Concrete actions
- Deliverables
- Acceptance criteria
- Web supplement (if needed)

### 8. File set to create

A good multi-file deliverable often looks like:
- master optimized plan
- full-coverage mapping plan
- week 0-N daily checklist
- Obsidian checkbox template
- supplementary-topics note

## Pitfalls

### Pitfall 1: treating module mention as complete coverage
If the source says M5L1-M5L8, the plan should not merely say "M5 fixed income". Map each lecture explicitly when coverage matters.

### Pitfall 2: over-optimizing for practical speed and dropping source completeness
If the user wants maximal use of the course, keep advanced modules in the roadmap even if they are deprioritized.

### Pitfall 3: not separating "must learn outside the course"
Users often need explicit outside-course topics. Put these in a dedicated note or section.

### Pitfall 4: writing only high-level weekly summaries
If the user asks for daily execution, provide daily tasks with outputs and acceptance criteria.

### Pitfall 5: failing to verify the Obsidian path
Always check the target vault path and write there only after verification.

## Verification checklist

Before finishing, confirm:
- every requested source item is accounted for
- missing lectures/chapters were explicitly identified and placed
- external supplemental topics are clearly separated
- files were saved to the requested destination
- if an Obsidian template was requested, it is checkbox-friendly and readable

## Example reusable outputs

- `optimized-study-plan.md`
- `full-coverage-study-plan.md`
- `week0-8-daily-checklist.md`
- `obsidian-checklist-template.md`
- `other-required-work.md`

## When to use this skill

Use this skill when the user says things like:
- optimize my study plan from these documents
- make sure all course content is included
- turn this syllabus into a practical roadmap
- write it into my Obsidian vault
- expand what I need to learn outside the course
