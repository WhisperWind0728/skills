#!/usr/bin/env python3
"""Configurable book splitter template.

Copy this script into a task workspace, customize CONFIG, then run:
  python split_book_markdown_template.py

It intentionally requires per-book customization. Do not assume headings from one book fit another.
"""
from __future__ import annotations
from pathlib import Path
from datetime import datetime
import json
import re
import shutil

CONFIG = {
    'base': '/path/to/Book Folder',
    'source_md': 'Book.md',
    'first_label': 'Part',  # Part, Step, Book, Section, Act...
    'first_level_titles': {
        # 1: 'TITLE OF PART ONE',
    },
    'named_second_level': {
        # 'PROLOGUE': ('Front Matter', 'Prologue.md'),
    },
    'back_matter': {
        'GLOSSARY': ('Back Matter', 'Glossary.md'),
        'ACKNOWLEDGMENTS': ('Back Matter', 'Acknowledgments.md'),
        'ACKNOWLEDGEMENTS': ('Back Matter', 'Acknowledgements.md'),
        'NOTES': ('Back Matter', 'Notes.md'),
        'BIBLIOGRAPHY': ('Back Matter', 'Bibliography.md'),
        'INDEX': ('Back Matter', 'Index.md'),
    },
    'backup_root': None,  # None => BASE/.translation-log/backups
}

ROMAN = {
    'I': 1, 'II': 2, 'III': 3, 'IV': 4, 'V': 5, 'VI': 6, 'VII': 7, 'VIII': 8, 'IX': 9, 'X': 10,
    'XI': 11, 'XII': 12, 'XIII': 13, 'XIV': 14, 'XV': 15, 'XVI': 16, 'XVII': 17, 'XVIII': 18, 'XIX': 19, 'XX': 20,
}
WORD_NUM = {
    'ONE': 1, 'TWO': 2, 'THREE': 3, 'FOUR': 4, 'FIVE': 5, 'SIX': 6, 'SEVEN': 7, 'EIGHT': 8, 'NINE': 9, 'TEN': 10,
}

def clean(s: str) -> str:
    return s.replace('\f', '').strip()

def parse_ordinal_token(token: str) -> int | None:
    t = token.strip().upper()
    if re.fullmatch(r'\d{1,3}', t):
        return int(t)
    if t in ROMAN:
        return ROMAN[t]
    if t in WORD_NUM:
        return WORD_NUM[t]
    return None

def allowed_first(n: int, first_titles: dict[int, str]) -> bool:
    return (not first_titles) or n in first_titles

def detect_first_level(i: int, s: str, lines: list[str], first_titles: dict[int, str]) -> int | None:
    m = re.match(r'^(?:STEP|PART|BOOK|SECTION|ACT)\s+([\dIVXLCDM]+|ONE|TWO|THREE|FOUR|FIVE|SIX|SEVEN|EIGHT|NINE|TEN)\b', s, re.I)
    if m:
        n = parse_ordinal_token(m.group(1))
        return n if n is not None and allowed_first(n, first_titles) else None
    if re.fullmatch(r'(?:STEP|PART|BOOK|SECTION|ACT)', s, re.I):
        window = [clean(x) for x in lines[i-1:min(i+24, len(lines))]]
        for w in window:
            n = parse_ordinal_token(w)
            if n is not None and allowed_first(n, first_titles):
                return n
    return None

def main() -> int:
    base = Path(CONFIG['base'])
    if str(base) == '/path/to/Book Folder':
        raise SystemExit('Customize CONFIG["base"] and CONFIG["source_md"] before running this template.')
    src = base / CONFIG['source_md']
    if not src.exists():
        raise SystemExit(f'Source Markdown not found: {src}')

    text = src.read_text(encoding='utf-8', errors='replace')
    lines = text.splitlines(keepends=True)
    starts = []
    pos = 0
    for ln in lines:
        starts.append(pos)
        pos += len(ln)

    toc_line = next((i for i, ln in enumerate(lines, 1) if clean(ln) == 'Table of Contents'), None)
    cutoff = toc_line or len(lines) + 1
    first_titles = CONFIG['first_level_titles']
    first_label = CONFIG['first_label']
    current_first = None
    bounds = []

    for i, ln in enumerate(lines[:cutoff-1], 1):
        s = clean(ln)
        folder = file = None
        n = detect_first_level(i, s, lines, first_titles)
        if n:
            current_first = n
            folder = f'{first_label} {n:02d}'
            file = 'Chapter 00.md'
        elif s in CONFIG['named_second_level']:
            folder, file = CONFIG['named_second_level'][s]
        else:
            m = re.fullmatch(r'CHAPTER\s+(\d+)', s, re.I)
            if m and current_first:
                folder = f'{first_label} {current_first:02d}'
                file = f'Chapter {int(m.group(1)):02d}.md'
            elif s in CONFIG['back_matter']:
                folder, file = CONFIG['back_matter'][s]
        if folder and file:
            bounds.append({'line': i, 'start': starts[i-1], 'folder': folder, 'file': file, 'label': s})

    if not bounds:
        raise SystemExit('No split boundaries detected. Inspect headings and customize CONFIG/rules before retrying.')

    all_bounds = []
    if text[:bounds[0]['start']].strip():
        all_bounds.append({'line': 1, 'start': 0, 'folder': 'Front Matter', 'file': 'Front Matter.md', 'label': 'Front Matter'})
    all_bounds.extend(bounds)
    if toc_line:
        all_bounds.append({'line': toc_line, 'start': starts[toc_line-1], 'folder': 'Back Matter', 'file': 'Table of Contents.md', 'label': 'Table of Contents'})
    for idx, b in enumerate(all_bounds):
        b['end'] = all_bounds[idx+1]['start'] if idx + 1 < len(all_bounds) else len(text)

    log = base / '.translation-log'
    backup_root = Path(CONFIG['backup_root']) if CONFIG['backup_root'] else log / 'backups'
    backup = backup_root / ('split-before-overwrite-' + datetime.now().strftime('%Y%m%d_%H%M%S'))
    backup.mkdir(parents=True, exist_ok=True)

    folders = sorted({b['folder'] for b in all_bounds})
    for name in folders:
        p = base / name
        if p.exists():
            shutil.move(str(p), str(backup / name))

    written = []
    for b in all_bounds:
        outdir = base / b['folder']
        outdir.mkdir(parents=True, exist_ok=True)
        body = text[b['start']:b['end']].replace('\f', '').strip() + '\n'
        out = outdir / b['file']
        out.write_text(body, encoding='utf-8')
        written.append(out)

    manifest = {
        'source': str(src),
        'backup': str(backup),
        'written_count': len(written),
        'sections': [{k: b[k] for k in ('folder','file','line','label')} for b in all_bounds],
    }
    (backup / '_replacement_manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
