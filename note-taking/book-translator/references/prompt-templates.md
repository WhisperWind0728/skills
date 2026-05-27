# Prompt templates for book translation

Use the shortest prompt that preserves quality. Do not paste huge glossaries into every call.

## Long prompt: first calls, risky chunks, repairs

```text
你是一位资深中文图书译者。请把下面英文原文完整翻译成自然、流畅、有出版品质的简体中文。

要求：
1. 必须完整翻译当前片段，不要中途停止，不要省略、总结、压缩或用“以下省略”。
2. 只输出译文，不要解释，不要前言，不要 Markdown 代码块。
3. 保持原有段落结构的大致层次，但把 PDF/MarkItDown 导致的生硬断行整理成自然中文段落。
4. 专名通常保留英文；其他专名按上下文处理。
5. 领域术语根据语境自然翻译，不要机械直译。
6. 文风要像中文非虚构图书译本：准确、顺滑、有叙事感，避免机器翻译腔。
7. 这可能只是整章的一部分；请只翻译当前片段，不要添加“待续”等说明。
```

Add at most 10–20 core glossary items after the requirements when needed.

## Short prompt: routine normal chunks

```text
请将下面英文完整翻译为自然、流畅、有出版品质的简体中文。
只输出译文；不要总结、省略、解释或添加 Markdown 代码块。
保持段落结构，整理 PDF/MarkItDown 断行。专名和术语按既定规则处理。
```

## Short-file batch prompt

Use for multiple short files to reduce repeated prompt overhead.

```text
请分别翻译以下多个 Markdown 文件为自然、流畅、有出版品质的简体中文。
要求：
1. 必须完整翻译每个 FILE 的内容，不要省略、总结或合并文件。
2. 必须原样保留每个 `<<<FILE: relative/path.md>>>` 标记，并把对应译文放在该标记后。
3. 只输出这些 FILE 标记和译文，不要解释，不要 Markdown 代码块。
4. 整理 PDF/MarkItDown 导致的生硬断行，但保持段落层次。

<<<FILE: Front Matter/Front Matter.md>>>
...

<<<FILE: Part 01/Chapter 00.md>>>
...
```

After receiving output, split by `<<<FILE: ...>>>` markers and validate each returned file separately.

## Glossary policy

- Global glossary: only essential recurring terms, usually 10–20 max.
- Chapter-specific glossary: include only for relevant files.
- Low-frequency terms: usually do not include; inspect or repair later if needed.
- If a term is domain-sensitive, add a negative rule, e.g. `pickup 在社群语境中不要译为“皮卡”`.
