# Gemini Context Packet Template

Use this when asking Gemini CLI or Gemini web UI to help with strategy, drafting, or critique. The goal is to give enough context for high-quality output without dumping the whole document.

```text
TASK ROLE
You are assisting with revision of a formal policy/technical Word report in English.

DOCUMENT ROLE
This is a single Word report. Its purpose is: <assessment / recommendations / technical memo / legal memo / report / etc.>.
If relevant, distinguish diagnostic content from operational recommendations.

STYLE AND CONSTRAINTS
- Formal, concise, policy-report style.
- Do not invent facts or cite sources not provided.
- Do not overstate legal or regulatory obligations.
- Preserve the document's terminology unless instructed otherwise.
- Keep the revision within the approved scope and location.

REVIEWER COMMENT(S)
- Comment ID <id>, <author>: "<comment text>"
- Comment ID <id>, <author>: "<comment text>"  # if grouped

CURRENT LOCATION
- Section: <heading>
- Anchor text: "<anchor text>"

LOCAL CONTEXT
<quote the current paragraph plus 1-3 relevant paragraphs before/after, or relevant table rows>

APPROVED REVISION INTENT
- <bullet>
- <bullet>
- Avoid: <unsupported facts, too-strong claims, wrong placement, etc.>

OUTPUT REQUIRED
Return only:
1. <Strategy check / revised paragraph / table rows / critique>, depending on task.
2. Text ready to insert, if drafting is requested.
3. A short note explaining which reviewer concern it addresses, if requested.
Do not provide generic advice. Do not include Markdown fences unless asked.
```

## Context-size guide

- Local sentence/paragraph: 500-1500 words.
- Small new subsection: 1500-3000 words.
- Table/matrix/structural addition: 3000-6000 words.
- Ambiguous policy judgement: include the most relevant neighboring sections, not the entire report.

## Prompt variants

### Source-bounded substantive addition

Use when a reviewer asks for new technical/policy content but the document lacks enough sourced data for an open-ended expansion. Ask Gemini for strategy plus bounded drafting, not free research.

```text
TASK ROLE
You are assisting with revision of a formal policy/technical Word report in English.

DOCUMENT ROLE
This is a diagnostic assessment report, not a recommendations-only report. It may identify gaps and implications, but should not overstate policy commitments.

STYLE AND CONSTRAINTS
- Formal, concise policy-report style.
- Do not invent facts, figures, sources, statistics, legal requirements, or citations not provided below.
- Do not strengthen recommendations beyond the approved intent.
- Keep the revision evidence-bounded and tied to the quoted document context.

REVIEWER COMMENT
- Comment ID <id>, <author>: "<comment text>"

RELEVANT EXISTING DOCUMENT CONTEXT
1. <anchor/section>: "<quoted existing text>"
2. <anchor/section>: "<quoted existing text>"
3. <anchor/section>: "<quoted existing text>"

APPROVED DIRECTION
- <where to insert>
- <what to cover>
- Avoid: <unsupported statistics, strong legal claims, recommendations for another report, etc.>

OUTPUT REQUIRED
Return only:
1. Strategy recommendation: exact insertion location and text shape.
2. 3-4 point outline.
3. Insertion-ready text, <target word count>.
4. Claims that would require external citation if expanded.
```

### Strategy check
Ask Gemini whether the proposed placement, scope, and strength of claim are appropriate. Do not ask for polished prose yet.

### Drafting
Give the approved intent and ask for text ready to insert. Specify length and tone.

### Post-edit critique
Give the original comment plus revised text and ask whether the revision fully addresses the comment without overstatement or unsupported facts.
