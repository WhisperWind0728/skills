---
name: getnote-html-export-markdown
description: Convert manually downloaded Get笔记 HTML note exports into clean Markdown notes, handling hidden JSON blobs, attachments, Windows Zone.Identifier files, title/tag/created metadata, filename sanitization, verification, and optional source cleanup.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [getnote, html, markdown, notes, obsidian, batch-conversion]
---

# Get笔记 HTML Export → Markdown

Use this when the user manually downloads Get笔记 notes/knowledge-base files as `.html` exports and asks to turn the main content into Markdown, optionally deleting source files afterwards.

## When this applies

Typical source files look like:

- Many hash-named HTML files, e.g. `f3335271389e33d54a4aca15832f4939.html`.
- Matching Windows metadata files like `*.html:Zone.Identifier`.
- HTML contains:
  - `<div id="jsonData" ... data-json="...">` hidden blob.
  - `<div class="note">` main content.
  - `<h1>` title.
  - `创建于：...` paragraph.
  - `span.tag` tags.
  - Optional `<div class="attachment"><audio ...>` or other attachments.
  - Main note body after `<hr>` with headings such as `📑 智能总结`, `📅 章节概要`, `✨ 金句精选`.

## Recommended workflow

1. **List and inspect source files**

Use file tools first:

```python
from pathlib import Path
root = Path('/workspace/fitness')  # or user-provided folder
htmls = sorted(root.glob('*.html'))
zone = list(root.glob('*:Zone.Identifier')) + list(root.glob('*.Zone.Identifier'))
print(len(htmls), len(zone))
```

Read one sample HTML and confirm `.note`, `<h1>`, tags, and body after `<hr>` are present.

2. **Summarize before conversion**

Use BeautifulSoup to extract title and approximate content length for each file. This catches duplicates and empty exports before modifying files.

3. **Convert only main content**

Rules:

- Use `.note` as root if present; otherwise fall back to `body`.
- Use `<h1>` or `<title>` as Markdown title.
- Extract metadata:
  - `创建于` from early paragraphs.
  - tags from `span.tag`.
- Convert body content after the first `<hr>`.
- Drop hidden JSON, `script`, `style`, and attachments (`audio`, `video`, `source`, `.attachment`) unless the user explicitly wants media preserved.
- Convert inline formatting:
  - `<strong>/<b>` → `**text**`
  - `<em>/<i>` → `*text*`
  - `<a href="https://getnotes.seek:...">timestamp</a>` → keep only timestamp text, because it is not useful outside the original HTML.
  - Other links → `[text](url)`.
- Convert headings/lists/tables/pre/code where present.
- Source HTML may have malformed nested block elements inside `<p>`; recurse through children and preserve headings/lists rather than flattening everything.
- Post-process common Get笔记 summary patterns: lines like `**主题**` should become subheadings (`#### 主题`) when not simple metadata bullets.
- For filenames, sanitize invalid filesystem characters. Important: `/` in titles such as `外卖/食堂` must become `_` in the filename, while the Markdown H1 can preserve the slash.

4. **Verify before cleanup**

Before deleting source files, check every output:

- File exists.
- Size/content length is non-trivial (e.g. > 200 chars).
- Starts with `# `.
- Count of generated `.md` equals count of source `.html`.

5. **Cleanup only after verification**

If the user said source files need not be kept:

- Delete source `.html` files.
- Delete `*:Zone.Identifier` / `*.Zone.Identifier` files.
- Re-check that no HTML/Zone files remain.

## Batch conversion script template

Adapt `root` as needed. This is intentionally conservative and drops attachments.

```python
from pathlib import Path
from bs4 import BeautifulSoup, NavigableString, Tag
import re, html as htmlmod

root = Path('/workspace/fitness')

INVALID = r'[/\\:*?"<>|\x00-\x1f]'

def safe_filename(title: str, fallback: str) -> str:
    title = (title or fallback).strip()
    title = re.sub(INVALID, '_', title)
    title = re.sub(r'\s+', ' ', title).strip(' ._') or fallback
    return title[:120] + '.md'

def is_attachment(node):
    return isinstance(node, Tag) and ('attachment' in (node.get('class') or []) or node.name in ('audio','source','video'))

def inline(node):
    if isinstance(node, NavigableString):
        return str(node)
    if not isinstance(node, Tag):
        return ''
    name = node.name.lower()
    if name in ('script','style','audio','source','video'):
        return ''
    if name in ('strong','b'):
        s = ''.join(inline(c) for c in node.children).strip()
        return f'**{s}**' if s else ''
    if name in ('em','i'):
        s = ''.join(inline(c) for c in node.children).strip()
        return f'*{s}*' if s else ''
    if name == 'br':
        return '  \n'
    if name == 'a':
        text = ''.join(inline(c) for c in node.children).strip() or node.get('href','')
        href = node.get('href','')
        if not href or href.startswith('https://getnotes.seek'):
            return text
        return f'[{text}]({href})'
    return ''.join(inline(c) for c in node.children)

def block(node):
    if isinstance(node, NavigableString):
        return str(node) if str(node).strip() else ''
    if not isinstance(node, Tag) or is_attachment(node):
        return ''
    name = node.name.lower()
    if name in ('script','style'):
        return ''
    if re.fullmatch(r'h[1-6]', name):
        return f"\n\n{'#'*int(name[1])} {inline(node).strip()}\n\n"
    if name == 'p':
        has_block = any(isinstance(c, Tag) and c.name and c.name.lower() in {'h1','h2','h3','h4','h5','h6','ul','ol','div','table','pre'} for c in node.children)
        if has_block:
            return ''.join(block(c) if isinstance(c, Tag) else inline(c) for c in node.children)
        s = inline(node).strip()
        return f'\n\n{s}\n\n' if s else ''
    if name in ('div','section','article','body'):
        return ''.join(block(c) for c in node.children)
    if name in ('ul','ol'):
        out = []
        ordered = name == 'ol'
        for i, li in enumerate(node.find_all('li', recursive=False), 1):
            text = inline(li).strip()
            marker = f'{i}. ' if ordered else '- '
            if text:
                out.append(marker + text + '\n')
        return '\n' + ''.join(out) + '\n'
    if name == 'hr':
        return '\n\n---\n\n'
    if name == 'pre':
        return f"\n\n```\n{node.get_text().strip()}\n```\n\n"
    s = inline(node).strip()
    return f'\n\n{s}\n\n' if s else ''

def clean(md):
    md = htmlmod.unescape(md).replace('\xa0', ' ')
    md = '\n'.join(line.rstrip() for line in md.splitlines())
    md = re.sub(r'\n{3,}', '\n\n', md)
    return md.strip() + '\n'

converted = []
for src in sorted(root.glob('*.html')):
    soup = BeautifulSoup(src.read_text(encoding='utf-8', errors='ignore'), 'html.parser')
    note = soup.select_one('.note') or soup.body or soup
    title_tag = note.find('h1') or soup.find('title')
    title = title_tag.get_text(' ', strip=True) if title_tag else src.stem
    created = ''
    for p in note.find_all('p')[:6]:
        txt = p.get_text(' ', strip=True)
        if '创建于' in txt:
            created = txt.replace('创建于：','').replace('创建于:','').strip()
            break
    tags = []
    for span in note.select('span.tag'):
        t = span.get_text(strip=True)
        if t and t not in tags:
            tags.append(t)

    hr = note.find('hr')
    nodes = list(hr.next_siblings) if hr else list(note.children)
    body = clean(''.join(block(n) for n in nodes))

    # Promote standalone bold headings commonly emitted in Get笔记 summaries.
    lines = []
    for line in body.splitlines():
        m = re.fullmatch(r'\*\*(.+?)\*\*', line.strip())
        if m and not m.group(1).startswith(('时长','参与人数','内容类型')):
            lines += ['', '#### ' + m.group(1), '']
        else:
            lines.append(line)
    body = clean('\n'.join(lines))

    meta = []
    if created: meta.append(f'- 创建于：{created}')
    if tags: meta.append('- 标签：' + '、'.join(tags))
    md = '# ' + title + '\n' + ('\n'.join(meta) + '\n\n' if meta else '\n') + '---\n\n' + body

    out = root / safe_filename(title, src.stem)
    out.write_text(clean(md), encoding='utf-8')
    converted.append((src, out))

bad = []
for src, out in converted:
    txt = out.read_text(encoding='utf-8', errors='ignore')
    if not txt.startswith('# ') or len(txt.strip()) < 200:
        bad.append((src.name, out.name, len(txt)))
if bad:
    raise SystemExit(f'Bad Markdown outputs: {bad[:10]}')

# Only cleanup after successful verification and only if requested.
for src, _ in converted:
    src.unlink()
for z in list(root.glob('*:Zone.Identifier')) + list(root.glob('*.Zone.Identifier')):
    z.unlink()

print('converted', len(converted))
print('remaining_html', len(list(root.glob('*.html'))))
```

## Verification report format

Keep final report concise:

```text
- Processed folder: /workspace/fitness
- Converted: 56 HTML → 56 Markdown
- Deleted source HTML and Zone.Identifier files after verification
- Preserved: title, created time, tags, smart summary, chapter outline, quotes, todos
- Dropped: hidden JSON, scripts/styles, audio attachments
```

## Pitfalls

- Do not use shell `rm` until Markdown outputs are verified.
- Do not preserve `data-json` hidden blobs unless explicitly requested; they are huge and not clean note content.
- `read_file` may truncate huge HTML lines because `data-json` can be enormous; use BeautifulSoup parsing rather than manual line editing.
- Filename and Markdown title can differ when title contains `/`: filename must sanitize `/`, H1 can preserve it.
- If users ask to organize course notes afterward, move Markdown files only after verifying counts; update H1 titles to match new course names.
