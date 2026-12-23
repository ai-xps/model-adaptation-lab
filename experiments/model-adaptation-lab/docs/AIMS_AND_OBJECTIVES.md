# Aims and objectives

## Aim

Build a small, inspectable adaptation lab that shows whether QLoRA on Apple Silicon can make a 4-bit instruction model emit a strict JSON migration-intake record from synthetic enterprise requests.

## Objectives

1. Freeze a measurable output contract: schema, vocabularies, quote integrity, and a deterministic human-review rule.
2. Generate a synthetic 28-family corpus with family-level train/validation/test splits and published hashes.
3. Score a frozen baseline with greedy decoding, then score the same held-out set after QLoRA.
4. Keep failed parses in the metric denominator. Do not repair Markdown fences or prose.
5. Report absolute deltas only, from real artefacts.
6. Keep the portable path free of MLX so Linux CI can validate data, schema, and metrics without weights.
7. Keep weights, adapters, and caches out of Git. Do not upload models from this lab.

## Out of scope

- Production change advisory, CAB automation, or live enterprise tickets
- Clinical, NHS, or patient data
- CUDA, bitsandbytes, or silent model substitution
- Using a second model as a judge
