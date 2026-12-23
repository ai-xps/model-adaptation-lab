# Reproducibility

## Portable path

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

Expected generator output: train 420, valid 90, test 90.

## Live path

Apple Silicon only.

```bash
pip install -e ".[mlx]"
python scripts/preflight.py
```

If the checkpoint is absent:

```bash
MALAB_ALLOW_DOWNLOAD=1 python -c "from mlx_lm import load; load('mlx-community/Qwen3-4B-Instruct-2507-4bit')"
```

Then:

```bash
python -m model_adaptation_lab.cli eval --split test
MALAB_RUN_FULL_TRAIN=1 bash scripts/train_qlora.sh
python -m model_adaptation_lab.cli eval --split test --adapted
python -m model_adaptation_lab.cli compare
python -m model_adaptation_lab.cli report
```

Training uses `scripts/train_mlx.py`, which binds the JSON-only chat template before MLX-LM builds the dataset. Training is complete only when `adapters.safetensors` and `adapter_config.json` exist and a one-prompt load check succeeds.

## What is not reproduced from Git

`.venv/`, model caches, `artifacts/qlora/`, `artifacts/runs/`, and `*.safetensors` stay local.
