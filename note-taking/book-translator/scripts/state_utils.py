#!/usr/bin/env python3
"""Small helpers for resumable book translation state.

This module can be imported by task-specific translation scripts.
"""
from __future__ import annotations
from pathlib import Path
from datetime import datetime, timezone
import json


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def load_state(log_dir: str | Path) -> dict:
    p = Path(log_dir) / 'state.json'
    if not p.exists():
        return {'phase': 'init', 'completed_files': [], 'failed_files': [], 'skipped_files': [], 'events': []}
    return json.loads(p.read_text(encoding='utf-8'))


def save_state(log_dir: str | Path, state: dict) -> None:
    p = Path(log_dir)
    p.mkdir(parents=True, exist_ok=True)
    tmp = p / 'state.json.tmp'
    final = p / 'state.json'
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding='utf-8')
    tmp.replace(final)


def add_event(log_dir: str | Path, event: str, **data) -> dict:
    state = load_state(log_dir)
    state.setdefault('events', []).append({'time': now_iso(), 'event': event, **data})
    save_state(log_dir, state)
    return state


def mark_file(log_dir: str | Path, rel_file: str, status: str, **data) -> dict:
    state = load_state(log_dir)
    key = {'completed': 'completed_files', 'failed': 'failed_files', 'skipped': 'skipped_files'}[status]
    for k in ('completed_files', 'failed_files', 'skipped_files'):
        state.setdefault(k, [])
        if rel_file in state[k]:
            state[k].remove(rel_file)
    state[key].append(rel_file)
    state.setdefault('file_meta', {})[rel_file] = {'status': status, 'updated_at': now_iso(), **data}
    save_state(log_dir, state)
    return state


def record_usage(log_dir: str | Path, before: int | None = None, after: int | None = None) -> dict:
    p = Path(log_dir)
    p.mkdir(parents=True, exist_ok=True)
    usage_path = p / 'usage.json'
    usage = json.loads(usage_path.read_text(encoding='utf-8')) if usage_path.exists() else {}
    if before is not None:
        usage['gemini_quota_before_percent'] = before
    if after is not None:
        usage['gemini_quota_after_percent'] = after
        if 'gemini_quota_before_percent' in usage:
            usage['gemini_quota_delta_percent'] = after - usage['gemini_quota_before_percent']
    usage['updated_at'] = now_iso()
    usage_path.write_text(json.dumps(usage, ensure_ascii=False, indent=2), encoding='utf-8')
    return usage
