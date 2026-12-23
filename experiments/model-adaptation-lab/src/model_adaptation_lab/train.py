"""Training config validation and adapter verification."""

from __future__ import annotations

import json
from pathlib import Path

import yaml

from model_adaptation_lab.config import ADAPTER_PATH, CONFIG_PATH, MLX_MODEL_ID

REQUIRED_KEYS = (
    "model",
    "train",
    "fine_tune_type",
    "data",
    "seed",
    "num_layers",
    "batch_size",
    "iters",
    "learning_rate",
    "max_seq_length",
    "mask_prompt",
    "adapter_path",
    "lora_parameters",
)


def load_train_config(path: Path = CONFIG_PATH) -> dict:
    payload = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError("training config must be a mapping")
    missing = [key for key in REQUIRED_KEYS if key not in payload]
    if missing:
        raise ValueError(f"training config missing keys: {missing}")
    if payload["model"] != MLX_MODEL_ID:
        raise ValueError(f"unexpected model {payload['model']}; expected {MLX_MODEL_ID}")
    if payload["fine_tune_type"] != "lora":
        raise ValueError("fine_tune_type must be lora; quantised input selects QLoRA")
    if payload["mask_prompt"] is not True:
        raise ValueError("mask_prompt must be true for chat completions")
    lora = payload["lora_parameters"]
    for key in ("rank", "scale", "dropout", "keys"):
        if key not in lora:
            raise ValueError(f"lora_parameters missing {key}")
    return payload


def adapter_files_exist(adapter_path: Path = ADAPTER_PATH) -> bool:
    return (adapter_path / "adapters.safetensors").exists() and (
        adapter_path / "adapter_config.json"
    ).exists()


def verify_adapter(adapter_path: Path = ADAPTER_PATH) -> dict:
    if not adapter_files_exist(adapter_path):
        raise FileNotFoundError(
            f"adapter files missing under {adapter_path}; training is not complete"
        )
    config = json.loads((adapter_path / "adapter_config.json").read_text(encoding="utf-8"))
    return {
        "adapter_path": str(adapter_path),
        "weights": str(adapter_path / "adapters.safetensors"),
        "config": config,
    }


def verify_adapter_load(adapter_path: Path = ADAPTER_PATH) -> str:
    """Load the adapter and run one greedy prompt. Training is incomplete without this."""
    from model_adaptation_lab.infer import generate_one, load_model

    model, tokenizer = load_model(str(adapter_path))
    sample = (
        "The payroll application currently sits on a VMware cluster. "
        "Please rehost it to AWS. Ticket load-check is synthetic."
    )
    return generate_one(model, tokenizer, sample)
