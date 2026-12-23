# Experiment report

Experiment ID: `qlora-qwen3-4b-migration-v1`

Status: baseline RAN, training RAN, adapted evaluation RAN, comparison RAN.

This report uses only measured artefacts. The benchmark is synthetic and small.

## Host and software

From [environment.json](environment.json) and the installed packages used for the live run:

- System: Darwin arm64, `macOS-27.3-arm64-arm-64bit`
- Python: 3.12.13
- MLX: 0.31.2
- MLX-LM: 0.31.3
- Checkpoint: `mlx-community/Qwen3-4B-Instruct-2507-4bit`
- Snapshot: `50d427756c6b1b2fe0c0a10f67fbda1fc8e82c1b`
- `model.safetensors` size: 2263022417 bytes
- `model.safetensors` SHA-256: `2a73c6c248601ab904e035548abd8e6abb65ea27dcb5f342fb0a8910eb44173f`

## Frozen protocol

From [../artifacts/eval_protocol.lock.json](../artifacts/eval_protocol.lock.json):

- Prompt SHA-256: `feceec7d21b56a291cc760cce976532c9340f943cd59a6572e41d4ea9ad52440`
- Test SHA-256: `45206cbe2dd8ee35606b3bdca7bfcac4f489457d4058cd33ed6b0d09b94c52b6`
- Decoding: greedy, temperature 0.0, `max_tokens=512`

The stock Qwen3 chat template inserts an empty think block into the training target, while the generation prompt stops at `<|im_start|>assistant`. The first 300-iteration adapter emitted tool-call wrappers around otherwise structured JSON. The strict parser rejected all 90 rows. Those figures are preserved in [adapted_unaligned_template_metrics.json](adapted_unaligned_template_metrics.json): JSON parse rate 0.0, invalid/malformed output rate 1.0.

The lab then trained and evaluated with a JSON-only chat template that keeps the same generation prompt and trains assistant turns as JSON only. The published adapted metrics below come from that aligned run. The parser still does not repair wrappers or prose.

## Training

Aligned 300-iteration QLoRA run:

- Trainable parameters: 0.016% (0.655M / 4022.468M)
- Peak memory: 3.573 GB
- Validation loss: 0.713 at iteration 1, 0.260 at 50, 0.112 at 100, 0.100 at 150, 0.096 at 200, 0.076 at 250, 0.074 at 300
- Train loss at iteration 300: 0.043
- Adapter files and a one-prompt load check completed

See [training_summary.md](training_summary.md). Adapter weights stay out of Git.

## Held-out metrics

Source files: [../artifacts/baseline_metrics.json](../artifacts/baseline_metrics.json), [../artifacts/adapted_metrics.json](../artifacts/adapted_metrics.json), [../artifacts/comparison_metrics.json](../artifacts/comparison_metrics.json). `n = 90`.

| Metric | Baseline | Adapted | Absolute delta |
| --- | ---: | ---: | ---: |
| JSON parse rate | 1.0 | 0.9777777777777777 | -0.022222222222222254 |
| Strict schema pass rate | 0.7666666666666667 | 0.9444444444444444 | 0.1777777777777777 |
| Workstream accuracy | 0.7666666666666667 | 0.9444444444444444 | 0.1777777777777777 |
| Workstream macro F1 | 0.37083906524710797 | 0.43139329805996474 | 0.06055423281285677 |
| Migration-strategy accuracy | 0.6555555555555556 | 0.9222222222222223 | 0.2666666666666667 |
| Migration-strategy macro F1 | 0.37007832269121904 | 0.5318452380952381 | 0.16176691540401905 |
| Source-environment accuracy | 0.7555555555555555 | 0.9333333333333333 | 0.1777777777777778 |
| Target-environment accuracy | 0.7444444444444445 | 0.9111111111111111 | 0.16666666666666663 |
| Risk-flag micro precision | 0.4423076923076923 | 0.7307692307692307 | 0.28846153846153844 |
| Risk-flag micro recall | 1.0 | 0.8260869565217391 | -0.17391304347826086 |
| Risk-flag micro F1 | 0.6133333333333333 | 0.7755102040816326 | 0.16217687074829934 |
| Missing-information micro F1 | 0.5826086956521739 | 0.9328621908127208 | 0.35025349516054693 |
| Human-review precision | 0.1891891891891892 | 0.5641025641025641 | 0.3749133749133749 |
| Human-review recall | 0.15555555555555556 | 0.4888888888888889 | 0.3333333333333333 |
| Human-review F1 | 0.17073170731707318 | 0.5238095238095238 | 0.3530778164924506 |
| Evidence-quote validity rate | 0.3333333333333333 | 0.5888888888888889 | 0.2555555555555556 |
| Full-record exact match | 0.0 | 0.05555555555555555 | 0.05555555555555555 |
| Invalid/malformed output rate | 0.23333333333333334 | 0.05555555555555555 | -0.17777777777777778 |
| Semantic pass rate | 0.3333333333333333 | 0.5888888888888889 | 0.2555555555555556 |

Deltas are absolute differences. They are not percentage improvements.

## Observations

- Baseline already produced parseable JSON on all 90 test rows, but schema pass rate was 0.767 and full-record exact match was 0.0.
- After aligned QLoRA, schema pass rate was 0.944 and strategy accuracy was 0.922.
- JSON parse rate fell from 1.0 to 0.978 because two adapted rows were invalid JSON.
- Risk-flag micro recall fell from 1.0 to 0.826, while micro precision rose from 0.442 to 0.731.
- Evidence-quote validity and semantic pass rate both rose from 0.333 to 0.589. Exact match stayed low because gold quotes use short template spans.
- Adapted error analysis recorded no workstream confusions on parsed rows, two `retire->retain` strategy errors, 19 missed human-review cases, 10 invented or invalid quotes, and 2 invalid JSON rows.
- Macro F1 remains modest because scoring averages over the full label vocabulary, including labels with zero support in this four-family test split.

Classification reports: [classification_baseline.md](classification_baseline.md), [classification_adapted.md](classification_adapted.md). Error analysis: [error_analysis.md](error_analysis.md).

## What these numbers do not show

They do not show production migration quality, safety, or regulatory compliance. The test split is 90 synthetic rows from four families. A later family split or a real ticket corpus could change every figure above.
