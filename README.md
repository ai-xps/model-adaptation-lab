# Model Adaptation Lab


Portfolio context: see the [AI-XPS Portfolio Capability Map](https://github.com/ai-xps/ai-engineering-bridge/blob/main/PORTFOLIO_CAPABILITY_MAP.md) for this repository's role, related engineering capabilities, reviewer evidence and current claim boundaries.

Inspectable MLX QLoRA lab for a **synthetic** Enterprise Migration Intake Assistant.

**Not for production migration decisions. Not clinically validated. Synthetic enterprise text only.** See [experiments/model-adaptation-lab/SAFETY.md](experiments/model-adaptation-lab/SAFETY.md).

Public repository: [https://github.com/ai-xps/model-adaptation-lab](https://github.com/ai-xps/model-adaptation-lab)

This workspace is not the AI-XPS Healthcare Intelligence Platform. The lab is isolated here so platform CI and RAG modules stay untouched.

The folder name also mentions scaling. That scaling work is not started. `experiments/` currently contains `model-adaptation-lab` only. Do not treat the lab held-out metrics as a scaling result.

## Aim

Show whether QLoRA on Apple Silicon can make a 4-bit instruction model emit a strict JSON migration-intake record from synthetic enterprise requests, and measure that change against a frozen baseline.

## Objectives

1. Freeze a measurable JSON contract: schema, vocabularies, quote integrity, and a deterministic human-review rule.
2. Generate a synthetic 28-family corpus with family-level train/validation/test splits and published hashes.
3. Score a frozen baseline with greedy decoding, then score the same held-out set after QLoRA.
4. Keep failed parses in the metric denominator. Do not repair Markdown fences, wrappers, or prose.
5. Report absolute deltas only, from real artefacts.
6. Keep the portable path free of MLX so Linux CI can validate data, schema, and metrics without weights.
7. Keep weights, adapters, and caches out of Git. Do not upload models from this lab.

Full statement: [experiments/model-adaptation-lab/docs/AIMS_AND_OBJECTIVES.md](experiments/model-adaptation-lab/docs/AIMS_AND_OBJECTIVES.md)

## What the lab does

1. Turns a short synthetic migration request into one JSON object.
2. Fine-tunes `mlx-community/Qwen3-4B-Instruct-2507-4bit` with MLX QLoRA on Apple Silicon.
3. Scores baseline and adapted runs with the same prompt, test file, and decoding settings.
4. Publishes hashes, metrics, classification reports, and error analysis.

The assistant returns fields such as `workstream`, `migration_strategy`, source and target environments, risk flags, missing information, a human-review flag, and evidence quotes.

## Measured held-out results

These figures come from `artifacts/baseline_metrics.json`, `artifacts/adapted_metrics.json`, and `artifacts/comparison_metrics.json`. The test split has 90 synthetic rows from four families. Deltas are adapted minus baseline.

| Metric | Baseline | Adapted | Absolute delta |
| --- | ---: | ---: | ---: |
| JSON parse rate | 1.000 | 0.978 | -0.022 |
| Strict schema pass rate | 0.767 | 0.944 | +0.178 |
| Workstream accuracy | 0.767 | 0.944 | +0.178 |
| Migration-strategy accuracy | 0.656 | 0.922 | +0.267 |
| Source-environment accuracy | 0.756 | 0.933 | +0.178 |
| Target-environment accuracy | 0.744 | 0.911 | +0.167 |
| Human-review F1 | 0.171 | 0.524 | +0.353 |
| Evidence-quote validity rate | 0.333 | 0.589 | +0.256 |
| Semantic pass rate | 0.333 | 0.589 | +0.256 |
| Full-record exact match | 0.000 | 0.056 | +0.056 |
| Invalid/malformed output rate | 0.233 | 0.056 | -0.178 |

The adapted run improved schema validity and field accuracy on this small synthetic set. JSON parse rate fell slightly because two adapted rows were not valid JSON. Full-record exact match stayed low because gold evidence quotes use short template spans. These scores are not production evidence.

Read the full write-up: [experiments/model-adaptation-lab/reports/experiment_report.md](experiments/model-adaptation-lab/reports/experiment_report.md)

## Quick start

Portable path, no model weights:

```bash
cd experiments/model-adaptation-lab
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
python -m model_adaptation_lab.cli generate
python scripts/validate_data.py
ruff check src tests
pytest -q
```

Live Apple Silicon path:

```bash
pip install -e ".[mlx]"
python scripts/preflight.py
python -m model_adaptation_lab.cli eval --split test
MALAB_RUN_FULL_TRAIN=1 python -m model_adaptation_lab.cli train
python -m model_adaptation_lab.cli eval --split test --adapted
python -m model_adaptation_lab.cli compare
python -m model_adaptation_lab.cli report
```

## Documentation

- [Lab README](experiments/model-adaptation-lab/README.md)
- [Aims and objectives](experiments/model-adaptation-lab/docs/AIMS_AND_OBJECTIVES.md)
- [Architecture](experiments/model-adaptation-lab/docs/ARCHITECTURE.md)
- [Output contract](experiments/model-adaptation-lab/docs/OUTPUT_CONTRACT.md)
- [Evaluation protocol](experiments/model-adaptation-lab/docs/PROTOCOL.md)
- [Data card](experiments/model-adaptation-lab/docs/DATA_CARD.md)
- [Reproducibility](experiments/model-adaptation-lab/docs/REPRODUCIBILITY.md)
- [Limitations](experiments/model-adaptation-lab/docs/LIMITATIONS.md)
- [Portfolio review](experiments/model-adaptation-lab/docs/PORTFOLIO_REVIEW.md)
- [Reviewer guide](experiments/model-adaptation-lab/reports/reviewer_guide.md)
- [Experiment report](experiments/model-adaptation-lab/reports/experiment_report.md)
- [Public viewing page](docs/index.md)

## Licence

MIT. See [LICENSE](LICENSE). The synthetic requests are original fictional lab material.
