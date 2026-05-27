# Package Result Report Template

Use this after applying and verifying a revision package, before moving to the next substantive package in interactive mode.

```text
Package <number> result: <short title>

Applied to:
- File: <working docx path>
- Section/path: <heading, anchor, or OfficeCLI path>

What changed:
- <concise summary of the edit>
- <note if text was added, replaced, deleted, deferred, or logged only>

Final text / excerpt:
<quote the inserted/revised text, or a short excerpt if long>

Verification:
- officecli validate: <passed / warning / failed>
- text presence check: <passed / N/A>
- comments/revisions preserved: <yes/no/needs Word check>
- manual Word check needed: <yes/no and why>

Gemini use:
- <none / strategy / drafting / critique>
- <optional one-line note on whether Gemini output was modified before applying>

Status:
- <verified / manual-word-check / deferred / not-applicable>

Next step:
- Stop here and wait for the user to say to continue (e.g. “下一条”) before presenting the next package. If there is a blocker, explain it instead.
```

## Reporting rules

- Keep this report short enough for iterative work: changed location, verification result, and manual checks only unless more detail is needed.
- Do not present the next comment/package in the same response; wait for explicit user go-ahead.
- Include enough detail for the user to confirm the package was implemented as intended.
- If verification fails, stop and propose recovery instead of continuing.
- If the package changed where later comments should be applied, mention that dependency before proceeding.
