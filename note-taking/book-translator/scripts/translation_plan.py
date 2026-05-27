#!/usr/bin/env python3
"""Plan book translation chunks/batches.

Usage:
  python translation_plan.py /path/to/book_split_root [--mode fast|standard|strict] [--scope all|body_only|body_plus_front_matter|skip_index_and_toc]

Prints JSON plan. Excludes .translation-log by default.
"""
from __future__ import annotations
from pathlib import Path
import argparse
import json
import re

EXPLICIT_RE = re.compile(r'\b(sex|oral sex|fuck|orgasm|breasts|stripper|porn)\b', re.I)
FORUM_RE = re.compile(r'\b(MSN GROUP|SUBJECT:|AUTHOR:|field report)\b', re.I)
PICKUP_CONTEXT_RE = re.compile(r'\b(pickup artist|seduction community|sarge|AMOG|routine|neg|opener|target|approach|kino)\b', re.I)
SET_RE = re.compile(r'\bset\b', re.I)
LIST_RE = re.compile(r'(^\s*[-*+]\s+|^\s*\d+[.)]\s+|^\s*\w+\s*[:：])', re.M)
EXCLUDE_PARTS = {'.translation-log', '.trash', '_backup', 'backup', 'backups'}

SKIP_BY_SCOPE = {
    'all': set(),
    'body_only': {'Front Matter', 'Back Matter'},
    # Keep front matter; skip common long/reference-heavy back matter.
    'body_plus_front_matter': {
        'Back Matter/Index.md', 'Back Matter/Table of Contents.md', 'Back Matter/Notes.md',
        'Back Matter/Endnotes.md', 'Back Matter/Bibliography.md', 'Back Matter/References.md',
    },
    'skip_index_and_toc': {'Back Matter/Index.md', 'Back Matter/Table of Contents.md'},
}


def is_scope_skipped(rel: str, scope: str) -> bool:
    rules = SKIP_BY_SCOPE[scope]
    parts = rel.split('/')
    if 'Front Matter' in rules and parts and parts[0] == 'Front Matter':
        return True
    if 'Back Matter' in rules and parts and parts[0] == 'Back Matter':
        return True
    return rel in rules


def has_risk(text: str) -> bool:
    if EXPLICIT_RE.search(text) or FORUM_RE.search(text):
        return True
    # `set` alone is too common. Treat it as risky only with pickup-community context.
    if SET_RE.search(text) and PICKUP_CONTEXT_RE.search(text):
        return True
    return bool(PICKUP_CONTEXT_RE.search(text))


def classify(text: str) -> str:
    if len(text) < 1200:
        return 'short'
    if has_risk(text):
        return 'risky'
    if len(LIST_RE.findall(text)) >= 8:
        return 'list'
    return 'normal'


def chunk_size(kind: str, mode: str) -> int | None:
    if kind == 'short':
        return None
    table = {
        'fast': {'normal': 8000, 'risky': 2500, 'list': 2500},
        'standard': {'normal': 6000, 'risky': 2000, 'list': 2200},
        'strict': {'normal': 4000, 'risky': 1500, 'list': 1800},
    }
    return table[mode].get(kind, table[mode]['normal'])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('root')
    ap.add_argument('--mode', choices=['fast','standard','strict'], default='standard')
    ap.add_argument('--scope', choices=['all','body_only','body_plus_front_matter','skip_index_and_toc'], default='all')
    ap.add_argument('--short-batch-limit', type=int, default=6000)
    args = ap.parse_args()
    root = Path(args.root)
    items = []
    short_batch = []
    short_chars = 0
    batches = []
    for p in sorted(root.rglob('*.md')):
        rel_parts = p.relative_to(root).parts
        if any(part in EXCLUDE_PARTS for part in rel_parts):
            continue
        rel = p.relative_to(root).as_posix()
        skip = is_scope_skipped(rel, args.scope)
        text = p.read_text(encoding='utf-8', errors='replace')
        kind = classify(text)
        rec = {'file': rel, 'chars': len(text), 'kind': kind, 'chunk_size': chunk_size(kind, args.mode), 'skip': skip}
        items.append(rec)
        if not skip and kind == 'short':
            if short_batch and short_chars + len(text) > args.short_batch_limit:
                batches.append(short_batch)
                short_batch = []
                short_chars = 0
            short_batch.append(rel)
            short_chars += len(text)
    if short_batch:
        batches.append(short_batch)
    plan = {'root': str(root), 'mode': args.mode, 'scope': args.scope, 'files': items, 'short_file_batches': batches}
    print(json.dumps(plan, ensure_ascii=False, indent=2))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
