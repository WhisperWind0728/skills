# Final Report Template

Keep the final report concise unless the user requests the full log.

```text
已完成 <document name> 的 Word 修订流程。

- 批注/修改包处理：<processed>/<total>，其中 verified <n>，deferred <n>，not-applicable <n>
- Clean working copy: <path>
- Tracked changes version: <path or 'pending Word Compare'>
- Revision log: <path>
- Gemini usage: <used/not used; optional brief note>
- 需要人工最终检查：<TOC/page numbers/layout/comments/tables/Word Compare/etc.>
```

## If Word Compare is pending

```text
当前已完成 clean revised working copy。由于当前环境不能可靠生成原生 Word 修订标记，请在 Microsoft Word 中使用 Review -> Compare，将 original.docx 与 working.docx 比较并保存为 tracked.docx。具体步骤见 references/track-changes-word-compare.md。
```

## If some items were deferred

List only the reason and destination/scope, not a long discussion:

```text
Deferred:
- Comment <id>: belongs to another deliverable / requires client decision / requires source verification.
```
