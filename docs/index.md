# Model Adaptation Lab

Public viewing page for the synthetic MLX QLoRA Enterprise Migration Intake Assistant.

**Not for production use. Not clinically validated. Synthetic enterprise text only.**

- Repository: [https://github.com/ai-xps/model-adaptation-lab](https://github.com/ai-xps/model-adaptation-lab)
- Project README: [https://github.com/ai-xps/model-adaptation-lab/blob/main/README.md](https://github.com/ai-xps/model-adaptation-lab/blob/main/README.md)

## Aim

Show whether QLoRA on Apple Silicon can make a 4-bit instruction model emit a strict JSON migration-intake record from synthetic enterprise requests, then measure that change against a frozen baseline.

## Objectives

1. Freeze a measurable JSON contract.
2. Generate a synthetic 28-family corpus with family-level splits and published hashes.
3. Score a frozen baseline, then score the same held-out set after QLoRA.
4. Keep failed parses in the metric denominator.
5. Report absolute deltas from real artefacts only.
6. Keep Linux CI free of MLX and model weights.
7. Keep weights and adapters out of Git.

## Start here

1. [Aims and objectives](https://github.com/ai-xps/model-adaptation-lab/blob/main/experiments/model-adaptation-lab/docs/AIMS_AND_OBJECTIVES.md)
2. [Architecture](https://github.com/ai-xps/model-adaptation-lab/blob/main/experiments/model-adaptation-lab/docs/ARCHITECTURE.md)
3. [Output contract](https://github.com/ai-xps/model-adaptation-lab/blob/main/experiments/model-adaptation-lab/docs/OUTPUT_CONTRACT.md)
4. [Evaluation protocol](https://github.com/ai-xps/model-adaptation-lab/blob/main/experiments/model-adaptation-lab/docs/PROTOCOL.md)
5. [Data card](https://github.com/ai-xps/model-adaptation-lab/blob/main/experiments/model-adaptation-lab/docs/DATA_CARD.md)
6. [Experiment report](https://github.com/ai-xps/model-adaptation-lab/blob/main/experiments/model-adaptation-lab/reports/experiment_report.md)
7. [Reviewer guide](https://github.com/ai-xps/model-adaptation-lab/blob/main/experiments/model-adaptation-lab/reports/reviewer_guide.md)
8. [Safety](https://github.com/ai-xps/model-adaptation-lab/blob/main/experiments/model-adaptation-lab/SAFETY.md)
9. [Limitations](https://github.com/ai-xps/model-adaptation-lab/blob/main/experiments/model-adaptation-lab/docs/LIMITATIONS.md)
10. [Lab README](https://github.com/ai-xps/model-adaptation-lab/blob/main/experiments/model-adaptation-lab/README.md)

## Held-out snapshot

Test split: 90 synthetic rows. Source files: `baseline_metrics.json`, `adapted_metrics.json`, `comparison_metrics.json`.

| Metric | Baseline | Adapted | Absolute delta |
| --- | ---: | ---: | ---: |
| JSON parse rate | 1.000 | 0.978 | -0.022 |
| Strict schema pass rate | 0.767 | 0.944 | +0.178 |
| Workstream accuracy | 0.767 | 0.944 | +0.178 |
| Migration-strategy accuracy | 0.656 | 0.922 | +0.267 |
| Semantic pass rate | 0.333 | 0.589 | +0.256 |
| Full-record exact match | 0.000 | 0.056 | +0.056 |

These scores describe this lab only.
