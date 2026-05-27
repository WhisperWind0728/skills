#!/usr/bin/env python3
"""Validate translated book split against source backup.

Usage:
  python validate_translation.py /path/to/final_book_root /path/to/source_split_backup

Outputs JSON with suspicious files. This is heuristic, not a substitute for human review.
"""
from __future__ import annotations
from pathlib import Path
import argparse
import json
import re

WEAK_HALF_TAILS = ('的','了')
STRONG_HALF_TAILS = ('在','把','被','和','同','对','与','为','让','要','一个','一种','对应的','其实是')
BAD_FINAL_CHARS = set('，、；：-—')
WARNING_PATTERNS = ['Warning: 256-color support not detected']
EXCLUDE_PARTS = {'.translation-log', '.trash', '_backup', 'backup', 'backups'}
SUSPICIOUS_TERMS = [
    {'needle': '皮卡', 'context': re.compile(r'pickup|pickup artist|seduction community', re.I), 'note': 'pickup may have been mistranslated as 皮卡'},
]

def cjk_count(s: str) -> int:
    return sum(1 for ch in s if '\u4e00' <= ch <= '\u9fff')

def tail_status(txt: str, source_len: int) -> str | None:
    t = txt.strip()
    if not t:
        return None
    if t[-1] in BAD_FINAL_CHARS or t.endswith(STRONG_HALF_TAILS):
        return 'strong'
    # Normal Chinese can end with 的/了; flag only as weak for longer files.
    if source_len > 1500 and t.endswith(WEAK_HALF_TAILS):
        return 'weak'
    return None

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('target_root')
    ap.add_argument('source_backup')
    args = ap.parse_args()
    target = Path(args.target_root)
    backup = Path(args.source_backup)
    out = {'low_ratio': [], 'abrupt_strong': [], 'abrupt_weak': [], 'warning': [], 'fences': [], 'missing_source': [], 'suspicious_terms': []}
    for p in sorted(target.rglob('*.md')):
        rel_parts = p.relative_to(target).parts
        if any(part in EXCLUDE_PARTS for part in rel_parts):
            continue
        rel = p.relative_to(target)
        srcp = backup / rel
        if not srcp.exists():
            out['missing_source'].append(rel.as_posix())
            continue
        src = srcp.read_text(encoding='utf-8', errors='replace')
        txt = p.read_text(encoding='utf-8', errors='replace')
        ratio = len(txt) / max(len(src), 1)
        cjk_ratio = cjk_count(txt) / max(len(src), 1)
        tail = txt.strip()[-180:].replace('\n', ' / ')
        if len(src) > 1000 and (ratio < 0.25 or cjk_ratio < 0.18):
            out['low_ratio'].append({'file': rel.as_posix(), 'src_chars': len(src), 'txt_chars': len(txt), 'ratio': round(ratio, 3), 'cjk_ratio': round(cjk_ratio, 3), 'tail': tail})
        status = tail_status(txt, len(src))
        if status == 'strong':
            out['abrupt_strong'].append({'file': rel.as_posix(), 'tail': tail})
        elif status == 'weak':
            out['abrupt_weak'].append({'file': rel.as_posix(), 'tail': tail})
        if any(w in txt for w in WARNING_PATTERNS):
            out['warning'].append(rel.as_posix())
        stripped = txt.strip()
        if stripped.startswith('```') or stripped.endswith('```'):
            out['fences'].append(rel.as_posix())
        for rule in SUSPICIOUS_TERMS:
            if rule['needle'] in txt and rule['context'].search(src):
                out['suspicious_terms'].append({'file': rel.as_posix(), 'term': rule['needle'], 'note': rule['note']})
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
