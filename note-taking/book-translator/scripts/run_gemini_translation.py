#!/usr/bin/env python3
"""Lightweight Gemini translation runner for book-translator plans.

This is a conservative execution helper, not a fully autonomous editor.
Recommended flow:
  1. python translation_plan.py BOOK_ROOT --mode standard --scope all > .translation-log/translation_plan.json
  2. python chunk_markdown.py BOOK_ROOT --plan .translation-log/translation_plan.json > .translation-log/chunks.json
  3. python run_gemini_translation.py BOOK_ROOT --plan .translation-log/translation_plan.json --chunks .translation-log/chunks.json --execute

Without --execute, it performs a dry run and writes no translations.
Currently implements zh_only output. For bilingual modes, use the plan but customize the writer.
"""
from __future__ import annotations
from pathlib import Path
import argparse
import json
import os
import re
import subprocess
import sys
from typing import Iterable

try:
    from state_utils import mark_file, add_event, load_state, save_state
except Exception:  # pragma: no cover - allows copied standalone use
    mark_file = add_event = load_state = save_state = None

LONG_PROMPT = """你是一位资深中文图书译者。请把下面英文原文完整翻译成自然、流畅、有出版品质的简体中文。
要求：必须完整翻译，不要省略、总结或中途停止；只输出译文，不要解释或 Markdown 代码块；整理 PDF/MarkItDown 导致的生硬断行；文风像中文非虚构图书译本，准确、顺滑、有叙事感。
"""
SHORT_PROMPT = """请将下面英文完整翻译为自然、流畅、有出版品质的简体中文。只输出译文；不要总结、省略、解释或添加 Markdown 代码块。保持段落结构，整理 PDF/MarkItDown 断行。
"""
BATCH_PROMPT = """请分别翻译以下多个 Markdown 文件为自然、流畅、有出版品质的简体中文。
要求：必须完整翻译每个 FILE 的内容，不要省略、总结或合并文件；必须原样保留每个 `<<<FILE: relative/path.md>>>` 标记，并把对应译文放在该标记后；只输出这些 FILE 标记和译文，不要解释，不要 Markdown 代码块。
"""

MARKER_RE = re.compile(r'^<<<FILE: (.+?)>>>\s*$', re.M)


def gemini_cmd(prompt: str, fallback_model: str | None = None) -> list[str]:
    cmd = ['gemini', '--skip-trust', '--output-format', 'text']
    if fallback_model:
        cmd += ['-m', fallback_model]
    cmd += ['--prompt', prompt]
    return cmd


def run_gemini(prompt: str, text: str, fallback_model: str | None = None, timeout: int = 600) -> str:
    full_prompt = prompt.rstrip() + '\n\n' + text
    env = os.environ.copy()
    env['PATH'] = f"{Path.home()}/.local/bin:{Path.home()}/.hermes/node/bin:" + env.get('PATH', '')
    proc = subprocess.run(gemini_cmd(full_prompt, fallback_model), text=True, capture_output=True, timeout=timeout, env=env)
    if proc.returncode != 0:
        raise RuntimeError(f'Gemini failed ({proc.returncode}): {proc.stderr[-1000:]}')
    return proc.stdout.strip() + '\n'


def simple_valid(src: str, out: str) -> bool:
    if not out.strip() or out.strip().startswith('```'):
        return False
    if len(src) > 1000:
        cjk = sum(1 for ch in out if '\u4e00' <= ch <= '\u9fff')
        if len(out) / max(len(src), 1) < 0.20 or cjk / max(len(src), 1) < 0.14:
            return False
    return True


def split_batch_output(text: str) -> dict[str, str]:
    matches = list(MARKER_RE.finditer(text))
    out: dict[str, str] = {}
    for i, m in enumerate(matches):
        rel = m.group(1).strip()
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        out[rel] = text[start:end].strip() + '\n'
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('root')
    ap.add_argument('--plan', required=True)
    ap.add_argument('--chunks', required=True)
    ap.add_argument('--log-dir', default='.translation-log')
    ap.add_argument('--execute', action='store_true', help='Actually call Gemini and overwrite zh_only target files')
    ap.add_argument('--fallback-model', default='gemini-2.5-pro')
    ap.add_argument('--timeout', type=int, default=600)
    ap.add_argument('--retry-fallback', action='store_true', help='Retry failed/invalid unit with fallback model')
    ap.add_argument('--no-skip-completed', action='store_true', help='Do not skip files marked completed in state.json')
    args = ap.parse_args()

    root = Path(args.root)
    log_dir = root / args.log_dir
    plan = json.loads(Path(args.plan).read_text(encoding='utf-8'))
    chunks = json.loads(Path(args.chunks).read_text(encoding='utf-8'))
    chunk_by_file = {f['file']: f for f in chunks.get('files', [])}
    state = load_state(log_dir) if load_state else {'completed_files': []}
    completed = set() if args.no_skip_completed else set(state.get('completed_files', []))
    dry = not args.execute
    print(json.dumps({'dry_run': dry, 'root': str(root), 'mode': plan.get('mode'), 'scope': plan.get('scope')}, ensure_ascii=False))
    if add_event:
        add_event(log_dir, 'run-start', dry_run=dry, mode=plan.get('mode'), scope=plan.get('scope'))

    # Short batches first.
    for batch in plan.get('short_file_batches', []):
        todo = [rel for rel in batch if rel not in completed]
        if not todo:
            continue
        payload = []
        for rel in todo:
            payload.append(f'<<<FILE: {rel}>>>\n' + (root / rel).read_text(encoding='utf-8', errors='replace'))
        src_payload = '\n\n'.join(payload)
        print(f'batch: {todo}')
        if dry:
            continue
        out = run_gemini(BATCH_PROMPT, src_payload, timeout=args.timeout)
        parts = split_batch_output(out)
        if set(todo) - set(parts):
            if args.retry_fallback:
                out = run_gemini(BATCH_PROMPT, src_payload, fallback_model=args.fallback_model, timeout=args.timeout)
                parts = split_batch_output(out)
            missing = set(todo) - set(parts)
            if missing:
                raise RuntimeError(f'Missing FILE markers from Gemini output: {sorted(missing)}')
        for rel in todo:
            src = (root / rel).read_text(encoding='utf-8', errors='replace')
            txt = parts[rel]
            if not simple_valid(src, txt):
                if args.retry_fallback:
                    single = f'<<<FILE: {rel}>>>\n{src}'
                    retry = run_gemini(BATCH_PROMPT, single, fallback_model=args.fallback_model, timeout=args.timeout)
                    txt = split_batch_output(retry).get(rel, txt)
                if not simple_valid(src, txt):
                    if mark_file: mark_file(log_dir, rel, 'failed', reason='invalid-batch-output')
                    raise RuntimeError(f'Invalid batch translation for {rel}')
            (root / rel).write_text(txt, encoding='utf-8')
            if mark_file: mark_file(log_dir, rel, 'completed', strategy='short-batch')

    # Chunked/whole non-short files.
    for rec in plan.get('files', []):
        rel = rec['file']
        if rec.get('skip') or rec.get('kind') == 'short' or rel in completed:
            continue
        src = (root / rel).read_text(encoding='utf-8', errors='replace')
        file_chunks = chunk_by_file.get(rel, {}).get('chunks') or [{'chunk_id': 1, 'start': 0, 'end': len(src)}]
        print(f'file: {rel} chunks={len(file_chunks)} kind={rec.get("kind")}')
        if dry:
            continue
        translated_parts = []
        for ch in file_chunks:
            piece = src[ch['start']:ch['end']]
            prompt = LONG_PROMPT if rec.get('kind') == 'risky' else SHORT_PROMPT
            out = run_gemini(prompt, piece, timeout=args.timeout)
            if not simple_valid(piece, out) and args.retry_fallback:
                out = run_gemini(LONG_PROMPT, piece, fallback_model=args.fallback_model, timeout=args.timeout)
            if not simple_valid(piece, out):
                if mark_file: mark_file(log_dir, rel, 'failed', reason=f'invalid-chunk-{ch["chunk_id"]}')
                raise RuntimeError(f'Invalid translation for {rel} chunk {ch["chunk_id"]}')
            translated_parts.append(out.strip())
        final = '\n\n'.join(translated_parts).strip() + '\n'
        if not simple_valid(src, final):
            if mark_file: mark_file(log_dir, rel, 'failed', reason='invalid-merged-output')
            raise RuntimeError(f'Invalid merged translation for {rel}')
        (root / rel).write_text(final, encoding='utf-8')
        if mark_file: mark_file(log_dir, rel, 'completed', strategy='chunked', chunks=len(file_chunks))

    if add_event:
        add_event(log_dir, 'run-finish', dry_run=dry)
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
