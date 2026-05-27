# Good Input Guide — Discovery Loop Agent

The Discovery Loop is only as good as its inputs. This guide describes what good inputs look like and what happens when inputs fall short.

## What Good Input Looks Like

**External signals (minimum 5, ideally 10+):**
- Raw interview notes — not sanitized summaries. Include the awkward quotes, the contradictions, the off-topic comments.
- Support ticket content — verbatim text, not the CS agent's paraphrase.
- NPS verbatims — the actual text, not the score.
- Behavioral data — funnel completion rates, drop-off points, adoption logs.

**Internal signals (minimum 2):**
- Retro notes before they've been cleaned up for the deck.
- Design review comments, including the risks that were flagged and deprioritized.
- Engineering postmortems.
- Slack exports from relevant threads (not curated summaries).

## What Degrades Output Quality

| Input problem | Degradation behavior |
|---|---|
| Fewer than 5 external signals | Recommendations blocked. Low confidence. Human review required. |
| Fewer than 2 internal signals | Contradiction detection disabled. |
| Sanitized meeting notes (conflicts removed) | Contradictions missed. System cannot flag what was erased. |
| Paraphrased interview notes | Evidence fields will contain the paraphrase, not verbatim merchant language. |
| Roadmap snapshot older than 14 days | Stale context warning. Gap mapping may be inaccurate. |

## What the System Cannot Do

- It cannot detect contradictions it was not given. If the retro notes say "no major issues" and the real retro had conflict, the conflict is invisible.
- It cannot weight signals by participant expertise or source authority. A senior engineer's postmortem and a junior PM's meeting notes are treated equally by default.
- It cannot verify behavioral data accuracy. If the funnel data is wrong, the synthesis is wrong.
