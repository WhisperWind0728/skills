# The Game case study

This reference preserves the book-specific details that used to live in the main `book-translator` skill. Use it only when working on *The Game* or when you need an example of adapting the generic workflow to an unusual structure.

## Source and environment

Typical WebUI/Docker path used previously:

```bash
BASE="/vault/2 - Source Material/Books/The Game"
```

MarkItDown source:

```text
The_Game-_Neil_Strauss.pdf
The_Game-_Neil_Strauss.md
```

Observed MarkItDown output was roughly:

```text
size_bytes: 882160
line_count: 20541
formfeeds: 501
```

## Outline adaptation

The book did not use a simple `Part -> Chapter` hierarchy. The first-level folders were:

```text
Step 01
Step 02
...
Step 11
```

Book-specific first-level titles:

```python
first_level_titles = {
    1: 'SELECT A TARGET',
    2: 'APPROACH AND OPEN',
    3: 'DEMONSTRATE VALUE',
    4: 'DISARM THE OBSTACLES',
    5: 'ISOLATE THE TARGET',
    6: 'CREATE AN EMOTIONAL CONNECTION',
    7: 'EXTRACT TO A SEDUCTION LOCATION',
    8: 'PUMP BUYING TEMPERATURE',
    9: 'MAKE A PHYSICAL CONNECTION',
    10: 'BLAST LAST-MINUTE RESISTANCE',
    11: 'MANAGE EXPECTATIONS',
}
first_label = 'Step'
named_second_level = {
    'MEET MYSTERY': ('Step 01', 'Chapter 01.md'),
    'MEET STYLE': ('Step 01', 'Chapter 02.md'),
}
back_matter = {
    'GLOSSARY': ('Back Matter', 'Glossary.md'),
    'ACKNOWLEDGMENTS': ('Back Matter', 'Acknowledgments.md'),
    'NOTES': ('Back Matter', 'Notes.md'),
}
```

## Broken heading example

The MarkItDown/PDF output included broken headings such as:

```text
STEP
CONNECTION

9

– MAKE A
PHYSICAL
```

The splitter therefore had to detect `STEP` followed by a number in nearby lines, not only a single-line `STEP 9` heading.

## Final clean split shape

The successful split was minimal and clean:

```text
Front Matter/
Step 01/Chapter 00.md ...
...
Step 11/Chapter 15.md
Back Matter/Glossary.md
Back Matter/Acknowledgments.md
Back Matter/Table of Contents.md
```

## Translation lessons

- Explicit `-m gemini-3-pro` returned `ModelNotFound`/404.
- Interactive Gemini CLI status showed `Auto (Gemini 3)`.
- Headless calls without `-m` worked and produced better prose than `gemini-2.5-pro`.
- Whole long chapters were prone to mid-output truncation, so adaptive chunking was necessary.
- Low ratio validation caught truncations that CJK dominance alone missed.

## Domain-specific term risks

For this book, scan suspicious translations around:

```text
pickup, pickup artist, seduction community, sarge, routine, neg, opener, set, AMOG,
field report, MSN GROUP, SUBJECT:, AUTHOR:
```

Especially guard against `pickup` being translated as `皮卡` in pickup-community contexts.
