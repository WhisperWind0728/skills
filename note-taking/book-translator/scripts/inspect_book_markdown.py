#!/usr/bin/env python3
"""Inspect MarkItDown book Markdown before splitting.

Usage:
  python inspect_book_markdown.py /path/to/Book.md
"""
from __future__ import annotations
from pathlib import Path
import re
import sys

HEADING_RE = re.compile(r'^(PART|STEP|BOOK|SECTION|ACT)\s+([0-9IVXLCDM]+|ONE|TWO|THREE|FOUR|FIVE|SIX|SEVEN|EIGHT|NINE|TEN)\b', re.I)
CHAPTER_RE = re.compile(r'^(CHAPTER|PROLOGUE|EPILOGUE)\b(?:\s+\w+)?', re.I)
BACK = {'GLOSSARY','ACKNOWLEDGMENTS','ACKNOWLEDGEMENTS','NOTES','BIBLIOGRAPHY','INDEX','Table of Contents'}
RISK_RE = re.compile(r'\b(sex|oral sex|fuck|orgasm|breasts|stripper|porn|MSN GROUP|SUBJECT:|AUTHOR:|field report|pickup artist|sarge|AMOG|routine|neg|opener|set)\b', re.I)

def clean(s: str) -> str:
    return s.replace('\f', '').strip()

def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    p = Path(sys.argv[1])
    text = p.read_text(encoding='utf-8', errors='replace')
    lines = text.splitlines(keepends=True)
    print(f'path: {p}')
    print(f'exists: {p.exists()}')
    print(f'size_bytes: {p.stat().st_size}')
    print(f'line_count: {text.count(chr(10)) + 1}')
    print(f'formfeeds: {text.count(chr(12))}')
    print(f'risk_signal_count: {len(RISK_RE.findall(text))}')
    toc_lines = [i for i, ln in enumerate(lines, 1) if clean(ln) == 'Table of Contents']
    print(f'table_of_contents_lines: {toc_lines[:10]}')
    cutoff = toc_lines[0] if toc_lines else len(lines) + 1
    matches = []
    for i, ln in enumerate(lines[:cutoff-1], 1):
        s = clean(ln)
        if HEADING_RE.match(s) or CHAPTER_RE.match(s) or s in BACK or re.fullmatch(r'(PART|STEP|BOOK|SECTION|ACT)', s, re.I):
            window = ' / '.join(clean(x) for x in lines[i-1:min(i+10, len(lines))] if clean(x))
            matches.append((i, s, window[:220]))
    print('\nlikely_headings_before_first_toc:')
    for item in matches[:80]:
        print(item)
    if len(matches) > 120:
        print('...')
    for item in matches[-40:] if len(matches) > 80 else []:
        print(item)
    print('\nfirst_500_chars:')
    print(text[:500].replace('\f', ''))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
