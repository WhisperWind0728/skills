#!/usr/bin/env python3
"""Generate paragraph-aware chunks for Markdown files.

Usage:
  python chunk_markdown.py /path/to/book_root --plan translation_plan.json > chunks.json
  python chunk_markdown.py /path/to/book_root --file 'Part 01/Chapter 01.md' --chunk-size 6000

The script prefers splitting on blank-line paragraph boundaries. It does not translate;
it only emits chunk metadata and text ranges for downstream runners.
"""
from __future__ import annotations
from pathlib import Path
import argparse
import json
import re
from typing import Iterable


def paragraph_spans(text: str) -> list[tuple[int, int]]:
    spans: list[tuple[int, int]] = []
    pos = 0
    for m in re.finditer(r'\n\s*\n+', text):
        end = m.end()
        if end > pos:
            spans.append((pos, end))
        pos = end
    if pos < len(text):
        spans.append((pos, len(text)))
    return spans or [(0, len(text))]


def chunk_text(text: str, target_size: int) -> list[dict]:
    if len(text) <= target_size:
        return [{'chunk_id': 1, 'start': 0, 'end': len(text), 'chars': len(text)}]
    spans = paragraph_spans(text)
    chunks: list[dict] = []
    cur_start = spans[0][0]
    cur_end = spans[0][0]
    cid = 1
    for start, end in spans:
        if cur_end > cur_start and end - cur_start > target_size:
            chunks.append({'chunk_id': cid, 'start': cur_start, 'end': cur_end, 'chars': cur_end - cur_start})
            cid += 1
            cur_start = start
        cur_end = end
        # Hard-split a single very large paragraph if needed.
        while cur_end - cur_start > target_size * 1.35:
            hard_end = cur_start + target_size
            chunks.append({'chunk_id': cid, 'start': cur_start, 'end': hard_end, 'chars': hard_end - cur_start})
            cid += 1
            cur_start = hard_end
    if cur_end > cur_start:
        chunks.append({'chunk_id': cid, 'start': cur_start, 'end': cur_end, 'chars': cur_end - cur_start})
    return chunks


def chunks_for_file(root: Path, rel: str, chunk_size: int) -> dict:
    p = root / rel
    text = p.read_text(encoding='utf-8', errors='replace')
    return {'file': rel, 'chars': len(text), 'chunk_size': chunk_size, 'chunks': chunk_text(text, chunk_size)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('root')
    ap.add_argument('--plan', help='JSON plan from translation_plan.py')
    ap.add_argument('--file', help='Single relative file path')
    ap.add_argument('--chunk-size', type=int, help='Chunk size for --file')
    args = ap.parse_args()
    root = Path(args.root)
    out: dict = {'root': str(root), 'files': []}
    if args.plan:
        plan = json.loads(Path(args.plan).read_text(encoding='utf-8'))
        for rec in plan.get('files', []):
            if rec.get('skip') or rec.get('kind') == 'short':
                continue
            size = rec.get('chunk_size')
            if size:
                out['files'].append(chunks_for_file(root, rec['file'], int(size)))
    elif args.file and args.chunk_size:
        out['files'].append(chunks_for_file(root, args.file, args.chunk_size))
    else:
        ap.error('provide either --plan or --file with --chunk-size')
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
