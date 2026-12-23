# Evaluation protocol

Experiment ID: `qlora-qwen3-4b-migration-v1`

## Frozen before baseline

The lockfile `artifacts/eval_protocol.lock.json` records:

- prompt SHA-256
- test-file SHA-256
- model ID `mlx-community/Qwen3-4B-Instruct-2507-4bit`
- temperature `0` / greedy decoding
- `max_tokens=512`

Adapted evaluation must match those hashes.

## Shared decoding

- JSON-only chat template with `add_generation_prompt=True`
- The generation prompt matches the stock Qwen3 prompt and ends at `<|im_start|>assistant`
- The template omits the empty think block that the stock template inserts into training targets
- Sampler `make_sampler(temp=0)`
- Parser rejects Markdown fences and surrounding prose
- Schema uses `extra="forbid"`

## Metrics

Failed parses stay in the denominator.

- JSON parse rate
- strict schema pass rate
- workstream accuracy and macro F1
- migration-strategy accuracy and macro F1
- source-environment accuracy
- target-environment accuracy
- risk-flag micro/macro precision, recall, F1
- missing-information micro/macro precision, recall, F1
- human-review precision, recall, F1
- evidence-quote validity rate
- full-record exact match
- invalid/malformed output rate

Comparison reports adapted minus baseline as absolute differences.

## Limits

The held-out set is 90 synthetic rows from four families. Scores describe this lab, not production migration quality.
