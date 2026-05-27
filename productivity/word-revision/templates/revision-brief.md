# Revision Brief Template

Use this before executing a non-trivial revision package. Keep it concise enough for user approval, but specific enough to prevent vague edits.

```text
Revision Package <number>: <short title>

Related comments:
- ID <id>, <author>: "<comment text>"
  Chinese translation: <clear Chinese translation if requested>
- ID <id>, <author>: "<comment text>"  # if grouped
  Chinese translation: <clear Chinese translation if requested>

Reviewer concern:
<plain-language interpretation of what the reviewer wants fixed>

Current anchor / location:
- File: <working docx path>
- Section: <heading if known>
- Anchor text: "<exact or abbreviated anchor text>"
- Related local context: <quote or summarize 1-3 relevant paragraphs/table rows>

Proposed revision intent:
- <what the revision should accomplish>
- <what should not be changed or overstated>

Treatment choices:
- A. <minimal / log-only / defer option>
- B. <standard recommended option>
- C. <expanded / higher-risk option, if applicable>
- D. <skip/defer, if genuinely available>

Proposed operation:
- Operation: add / replace / delete / move / log-only / defer
- Exact target location: <paragraph/table/section/path>
- Expected length: <sentence / paragraph / subsection / table rows>
- Tone: <formal, cautious, operational, diagnostic, etc.>

Gemini involvement:
- none / drafting only / strategy + drafting / post-edit critique
- Reason: <why this level is appropriate>

Risks / user decisions:
- <only include genuine decisions, not routine details>

Approval requested:
First choose the treatment path. I will draft/call Gemini only after you approve the strategy; I will write to the DOCX only after you approve the final text.
```

## Briefing rules

- Include exact comment IDs so the revision log can map actions back to comments.
- Include Chinese translations of reviewer comments whenever the user has requested translations in the session.
- Include anchor text and surrounding context; do not describe location vaguely.
- State whether this is a text edit, delivery/log issue, formatting issue, or deferred item.
- If the edit may belong in another document, say so explicitly and ask before moving scope.
- For low-risk routine packages, the user may authorize batching; still log the same fields internally.
