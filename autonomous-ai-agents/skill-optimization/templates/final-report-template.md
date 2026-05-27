# Final Report Template for Skill Optimization

Use this structure after applying changes to a skill. Keep it concise unless the user asks for details.

```text
Updated skill: <skill-name> <old-version> → <new-version>

Changed:
- <main workflow/doc change>
- <safety/validation change>
- <operational/script/template change>

Added/updated linked files:
- references/...
- scripts/...
- templates/...

Validation:
- skill_view reload: OK / issue
- linked files recognized: OK / issue
- syntax checks: OK / not applicable
- smoke test: OK / not applicable / issue

Remaining limitations:
- <limitation 1>
- <limitation 2>
```

## Review-only report variant

```text
Review result for <skill-name>:

Score: <X>/20, if rubric was used.

Strong points:
- ...

Issues / opportunities:
1. High priority: ...
2. Medium priority: ...
3. Optional: ...

Evidence:
- <specific section/file/script behavior>

Recommended next step:
- Apply changes / leave as-is / clarify scope.
```

## Quick review variant

Use when the user asks a lightweight “还有没有值得优化的地方?” style question.

```text
Quick review for <skill-name>:

Verdict: leave as-is / tiny patch / worth refactoring

Top issues:
1. ...
2. ...
3. ...

Suggested action:
- ...

Do not change yet because:
- ...
```

## Style rules

- Do not paste the full skill unless requested.
- Mention only meaningful files changed.
- Separate validation performed from recommendations.
- If something could not be validated, say so explicitly.
- In `review-only`, do not imply changes were made.
