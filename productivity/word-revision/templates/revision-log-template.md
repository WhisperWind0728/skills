# Revision Log Template

Use a Markdown or spreadsheet log. Each revision package should map reviewer comments to concrete actions and verification results.

## Status values

```text
pending
brief-prepared
awaiting-user-approval
awaiting-gemini
draft-ready
applied
verified
deferred
not-applicable
manual-word-check
```

## Package record

```text
## Package <number>: <short title>

Status: <status>
File: <working docx path>
Related comments:
- <comment id> | <author> | <short comment summary>

Approved intent:
- <bullet>

Location:
- Section: <heading>
- Anchor/path: <OfficeCLI path or anchor text>

Operation:
- add / replace / delete / move / log-only / defer

Gemini artifacts:
- Prompt: <path or N/A>
- Output: <path or N/A>
- Mode: none / drafting / strategy+drafting / critique

Final text or action summary:
<inserted/revised text, or concise summary if too long>

Verification:
- officecli validate: <passed / warning / failed>
- text presence check: <passed / N/A>
- manual Word check needed: <yes/no and why>

Follow-up:
- <none / deferred item / final TOC update / Word Compare / etc.>
```

## Logging rules

- Do not mark a package `verified` until the working DOCX has been validated or the limitation is documented.
- Use `deferred` for items that belong outside the current single-document scope.
- Use `not-applicable` for delivery-only issues that do not require text edits.
- Keep enough detail for the user to audit what changed without reading the entire document.
