# Reviewer guide

Five-minute path, from `experiments/model-adaptation-lab`:

```bash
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
# If weights are absent:
MALAB_ALLOW_DOWNLOAD=1 python -c "from mlx_lm import load; load('mlx-community/Qwen3-4B-Instruct-2507-4bit')"
python -m model_adaptation_lab.cli eval --split test
MALAB_RUN_FULL_TRAIN=1 python -m model_adaptation_lab.cli train
python -m model_adaptation_lab.cli eval --split test --adapted
python -m model_adaptation_lab.cli compare
python -m model_adaptation_lab.cli report
```

What to inspect:

- [docs/AIMS_AND_OBJECTIVES.md](../docs/AIMS_AND_OBJECTIVES.md) for the aim and objectives
- [docs/OUTPUT_CONTRACT.md](../docs/OUTPUT_CONTRACT.md) for the JSON contract
- [data/processed/manifest.json](../data/processed/manifest.json) for hashes and split counts
- [artifacts/eval_protocol.lock.json](../artifacts/eval_protocol.lock.json) for frozen decoding settings
- [artifacts/baseline_metrics.json](../artifacts/baseline_metrics.json) and [artifacts/adapted_metrics.json](../artifacts/adapted_metrics.json)
- [reports/experiment_report.md](experiment_report.md) for the measured write-up

Do not treat synthetic scores as production evidence.
