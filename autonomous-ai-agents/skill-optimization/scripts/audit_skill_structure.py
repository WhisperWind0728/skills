#!/usr/bin/env python3
"""Lightweight structural audit for a Hermes skill.

Usage:
  python audit_skill_structure.py /path/to/skill_dir
  python audit_skill_structure.py /path/to/SKILL.md

Outputs JSON with simple structural signals: line count, code block count,
version presence, linked files on disk, and common section presence. This script
is intentionally heuristic; use it to support review, not replace judgement.
"""
from __future__ import annotations
from pathlib import Path
import argparse
import json
import re

COMMON_SECTIONS = [
    'Operating modes', 'Core principles', 'Linked files', 'Phase',
    'Validation', 'Safety', 'Pitfalls', 'Versioning', 'Report'
]


def audit(path: Path) -> dict:
    skill_md = path / 'SKILL.md' if path.is_dir() else path
    root = skill_md.parent
    text = skill_md.read_text(encoding='utf-8', errors='replace')
    lines = text.splitlines()
    code_blocks = len(re.findall(r'^```', text, flags=re.M)) // 2
    version = None
    m = re.search(r'^version:\s*([^\n]+)', text, flags=re.M)
    if m:
        version = m.group(1).strip()
    linked = []
    for sub in ('references', 'templates', 'scripts', 'assets'):
        d = root / sub
        if d.exists():
            for p in sorted(d.rglob('*')):
                rel_parts = p.relative_to(root).parts
                if '__pycache__' in rel_parts or p.suffix in {'.pyc', '.pyo'}:
                    continue
                if p.is_file():
                    linked.append(p.relative_to(root).as_posix())
    section_presence = {name: (name.lower() in text.lower()) for name in COMMON_SECTIONS}
    warnings = []
    if len(lines) > 500:
        warnings.append('SKILL.md over 500 lines; strongly consider extracting details.')
    elif len(lines) > 300:
        warnings.append('SKILL.md over 300 lines; review for extraction.')
    if code_blocks > 2:
        warnings.append('More than 2 code blocks; consider moving long code to scripts/templates.')
    if not version:
        warnings.append('No version field found in frontmatter.')
    if 'scripts/' in text and not any(p.startswith('scripts/') for p in linked):
        warnings.append('SKILL.md mentions scripts/ but no script linked files found on disk.')
    if 'references/' in text and not any(p.startswith('references/') for p in linked):
        warnings.append('SKILL.md mentions references/ but no reference linked files found on disk.')
    return {
        'skill_md': str(skill_md),
        'line_count': len(lines),
        'code_block_count': code_blocks,
        'version': version,
        'linked_file_count': len(linked),
        'linked_files': linked,
        'section_presence': section_presence,
        'warnings': warnings,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('path')
    args = ap.parse_args()
    print(json.dumps(audit(Path(args.path)), ensure_ascii=False, indent=2))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
