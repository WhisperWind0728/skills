---
name: quant-study-workspace-setup
description: Set up a local quant-study learning workspace with data/notebooks/src/notes/reports, Obsidian-friendly index and course tracking notes, and a verified initial Git commit.
---

# Quant Study Workspace Setup

Use this when the user wants a local quantitative finance / quant learning workspace initialized on Ubuntu/Linux, especially with directories like `quant-study/data/raw`, `notebooks`, `src`, `notes`, and `reports`, plus Obsidian notes and Git verification.

## Standard output

Create a workspace such as:

```text
quant-study/
├── .git/
├── .gitignore
├── README.md
├── data/
│   ├── raw/
│   └── processed/
├── notebooks/
├── notes/
│   ├── course_tracking.md
│   └── index.md
├── reports/
└── src/
```

## Procedure

1. **Create directories first**

```bash
mkdir -p quant-study/data/raw \
         quant-study/data/processed \
         quant-study/notebooks \
         quant-study/src \
         quant-study/notes \
         quant-study/reports
```

2. **Check Git availability**

```bash
git --version
```

If Git is missing and `apt-get` is available, install it:

```bash
sudo apt-get update
sudo apt-get install -y git
git --version
```

Pitfall: minimal containers may not have Git installed. Do not assume Git exists just because the task is on Ubuntu. If `git` is missing and the user has no sudo/apt permissions, install/use Python `dulwich` as a fallback to inspect and write standard `.git` history (`python3 -m pip install --user dulwich`, then `from dulwich import porcelain`). Still record clearly that remote pushes require a real Git CLI or configured tooling.

3. **Add placeholder files so empty directories are committed**

Create `.gitkeep` in empty directories such as:

```text
data/raw/.gitkeep
data/processed/.gitkeep
notebooks/.gitkeep
src/.gitkeep
reports/.gitkeep
```

4. **Create `.gitignore`**

Use a starter `.gitignore` that excludes Python/Jupyter clutter and large local data while keeping `.gitkeep` placeholders:

```gitignore
# Python
__pycache__/
*.py[cod]
.venv/
venv/
.env

# Jupyter
.ipynb_checkpoints/

# OS / editor
.DS_Store
.vscode/
.idea/

# Large local data files: keep directory placeholders, do not commit datasets by default
data/raw/*
!data/raw/.gitkeep
data/processed/*
!data/processed/.gitkeep
```

5. **Create Obsidian-friendly notes inside `notes/`**

Create `notes/index.md` as the workspace index. Include wikilinks like `[[course_tracking|课程学习追踪]]` and references to `data/`, `src/`, `notebooks/`, and `reports/`.

Create `notes/course_tracking.md` with complete fields:

- 学习对象
- 工作区路径
- 开始日期
- 当前阶段
- 当前状态
- 主要目标
- 目录结构追踪
- 学习模块
- 每日/阶段记录模板
- Git 基础命令速查
- 验收清单

Include Git basics if requested or if the user says “补网 Git 基础命令”:

```bash
git status
git add .
git commit -m "你的提交说明"
git log --oneline
git diff
```

6. **Initialize and verify Git**

```bash
cd quant-study
git init
git config user.name "Quant Study"
git config user.email "quant-study@example.local"
git add .
git commit -m "Initialize quant study workspace"
git status --short
git log --oneline -1
```

If the user already has Git identity configured, do not overwrite global config. For isolated workspaces or containers, local repo config is fine.

7. **Update checklist after commit**

If `course_tracking.md` includes an acceptance checklist, mark Git initialization and commit items complete only after a real successful commit. Commit that checklist update too, or do it before the first commit if already known.

8. **Verification checklist**

Verify:

```bash
# existence
[ -d data/raw ] && [ -d data/processed ] && [ -d notebooks ] && [ -d src ] && [ -d notes ] && [ -d reports ]
[ -f notes/course_tracking.md ]
[ -d .git ]

# git health
git status --short
git log --oneline -1

# required fields
grep -q "学习对象" notes/course_tracking.md
grep -q "工作区路径" notes/course_tracking.md
grep -q "开始日期" notes/course_tracking.md
grep -q "当前阶段" notes/course_tracking.md
grep -q "当前状态" notes/course_tracking.md
grep -q "主要目标" notes/course_tracking.md
grep -q "Git 基础命令速查" notes/course_tracking.md
grep -q "验收清单" notes/course_tracking.md
```

## Notes and pitfalls

- Keep `/workspace` root clean: all quantstudy/CQF working files, notebooks, local notes, plans, helper scripts, exports, and migration artifacts should live under `/workspace/quant-study/` (for example `notebooks/`, `notes/`, `notes/plans/`, `src/`, `reports/`, or `archive/`). Do not place quantstudy files directly in `/workspace`; create a subfolder inside `/workspace/quant-study/` instead.
- If the user says “建 Obsidian 索引页” in the context of a local workspace, create the index under `quant-study/notes/` unless they explicitly ask to write into their main Obsidian vault.
- For this user, in the Hermes WebUI/container environment use `/vault/...` rather than `/mnt/f/...` for Obsidian writes. General quant notes path: `/vault/6 - Main Notes/Quant/Notes` (Windows `F:\\ObsidianFiles\\Work\\6 - Main Notes\\Quant\\Notes`). CQF daily completed notebook summaries go under `/vault/6 - Main Notes/Quant/CQF/CQF笔记` (Windows `F:\\ObsidianFiles\\Work\\6 - Main Notes\\Quant\\CQF\\CQF笔记`).
- For CQF daily learning tasks in the ongoing quant-study workflow: create/verify the requested notebook under `/workspace/quant-study/notebooks/`, then write a concise Obsidian Markdown summary as sequential `day1.md`, `day2.md`, `day3.md`, etc. under `/vault/6 - Main Notes/Quant/CQF/CQF笔记`. Use the sequential conversation day for the Obsidian filename even if the task heading has another curriculum label (e.g. “Day 9”). Include task checklist, core concepts, short code examples, exercise list, official documentation paths/API notes when requested, and 验收 answers. If the user updates a previous day’s task, update both the existing notebook and the existing daily note rather than creating a new note. Verify notebook JSON and note existence/content after edits.
- If asked to migrate a whole repo into a path named `notes`/`笔记`, warn about possible nested `notes/notes/` structure when the source repo already contains its own `notes/` directory. A cleaner target may be `...\\量化\\quant-study`, but follow the user's explicit path if they confirm it.
- If the target Windows/WSL path is not accessible from the current environment, do not create a fake `/mnt/f`. Instead, create a tarball of the repo (including `.git`) and/or a migration script with quoted paths, then explain how to run it from the user's real WSL environment.
- Do not commit large raw or processed data files by default. Track only placeholders.
- Empty directories are not tracked by Git; use `.gitkeep`.
- In minimal Ubuntu/Debian containers, installing Git may produce debconf frontend warnings; these are usually harmless if installation succeeds.
- If a tracked root file such as `README.md` is accidentally deleted and `git` CLI is unavailable, first try to recover it from the existing `.git` directory before drafting from scratch. Read `.git/HEAD` to find the current commit, zlib-decompress the loose commit object under `.git/objects/<first2>/<rest>`, parse its `tree`, parse the tree entries to find the blob for `README.md`, then zlib-decompress that blob and use it as the restoration baseline. This works without `git` or `dulwich` when objects are loose; if objects are packed, use `dulwich` or a real Git CLI instead.
- After changing acceptance checklist status in `course_tracking.md`, check `git status` again and commit the modification so the repository ends clean.
