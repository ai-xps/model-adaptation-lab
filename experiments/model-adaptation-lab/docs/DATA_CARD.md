# Data card

## Summary

Synthetic enterprise migration intake requests. No real tickets, customers, or patient records.

## Generation

- Generator version `1.0.0`
- Schema version `1.0.0`
- Seed `42`
- 28 named families, 24 variants each
- Labels are written from structured templates, not from a remote LLM

## Splits

Whole families stay in one split.

| Split | Families | Rows |
| --- | --- | --- |
| train | 20 | 420 |
| valid | 4 | 90 |
| test | 4 | 90 |

Hashes live in `data/processed/manifest.json`.

## Intended use

Teach and evaluate strict JSON extraction after QLoRA. Not for operational migration decisions.

## Risks

The requests are short and templated. A high score would still leave real tickets untested. Family wording can leak surface cues that a production corpus would not share.
