# Gemini Involvement Guide

Use Gemini only when it improves judgement or writing quality. Do not use it for mechanical edits that the agent can perform deterministically.

## No Gemini

Use no Gemini for:

- page numbers, TOC, field refresh notes;
- obvious typos and minor punctuation;
- mechanical acronym expansion when the full form is known;
- delivery/logging issues such as missing translated versions;
- simple table formatting that does not require content judgement.

## One drafting round

Use one Gemini round when the revision intent is already clear and the task is polished English drafting:

- add a concise paragraph;
- smooth a local rewrite;
- turn bullets into formal report prose;
- align tone with the surrounding text.

Prompt Gemini with the approved intent and local context. Ask for insertion-ready text only.

## Multi-round use

Use two or three rounds for high-risk packages:

1. **Strategy round** — ask whether placement, scope, and strength of claim are appropriate.
2. **Source-bounded drafting round** — request insertion-ready text based only on approved strategy and quoted document context.
3. **Critique round** — optional; check whether the revision addresses the reviewer comment without overstatement or unsupported facts.

High-risk examples:

- technical standards or certification requirements;
- regulatory status or carbon pricing claims;
- governance recommendations and institutional roles;
- country-specific constraints (e.g. water stress, desalination, infrastructure, costs) where unsupported statistics or policy claims would be risky;
- gap-analysis matrices;
- cross-document placement decisions;
- any edit that might imply legal, contractual, or policy commitments.

## Model usage

Prefer Gemini CLI default/Auto, often shown as `Auto (Gemini 3)` in the interactive status bar:

```bash
gemini --skip-trust --output-format text --prompt "$PROMPT"
```

Do not hard-code `-m gemini-2.5-pro` by default. Use fallback only for repeated failures or explicit user request.

## Source-bounded drafting for factual additions

When a reviewer asks to add substantive material that could invite unsupported facts, do not ask Gemini to “write about” the topic freely. Build a bounded context packet containing:

- the reviewer comment and plain-language intent;
- exact existing document anchors that support the addition;
- the proposed insertion location and diagnostic/recommendation boundary;
- explicit constraints such as: no new facts, figures, citations, thresholds, legal claims, or policy commitments unless provided;
- requested output shape: placement strategy, 3-4 point outline, insertion-ready text, and a note listing claims that would require external citation if expanded.

After Gemini responds, preserve useful structure but remove or soften: unsupported quantification, absolute claims, “mandatory” language, new concepts not present in the provided context, and recommendations that belong in a separate recommendations report.

## Review rules

Never apply Gemini output directly. When presenting candidate wording to the user, explicitly label it as Gemini output, agent-drafted text, or Gemini output revised by the agent. Check for:

- direct response to reviewer comment;
- correct location and scope;
- unsupported facts or invented citations;
- overstatement or excessive recommendations;
- tone mismatch;
- unintended obligations or institutional commitments.
