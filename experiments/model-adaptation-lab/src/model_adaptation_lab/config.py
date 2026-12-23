"""Paths, experiment identity, and decoding defaults."""

from __future__ import annotations

from pathlib import Path

from model_adaptation_lab import EXPERIMENT_ID, GENERATOR_VERSION, SCHEMA_VERSION

ROOT = Path(__file__).resolve().parents[2]
SEED = 42
TRAIN_N = 420
VALID_N = 90
TEST_N = 90
MAX_SEQ_LENGTH = 1024
MAX_TOKENS = 512
TEMPERATURE = 0.0
BASE_MODEL_ID = "Qwen/Qwen3-4B-Instruct-2507"
MLX_MODEL_ID = "mlx-community/Qwen3-4B-Instruct-2507-4bit"
ADAPTER_PATH = ROOT / "artifacts" / "qlora" / "qwen3-4b-enterprise-migration"
SMOKE_ADAPTER_PATH = ROOT / "artifacts" / "smoke" / "qwen3-4b-enterprise-migration"
DATA_GENERATED = ROOT / "data" / "generated"
DATA_PROCESSED = ROOT / "data" / "processed"
CONFIG_PATH = ROOT / "configs" / "qlora_qwen3_4b.yaml"
EVAL_LOCK_PATH = ROOT / "artifacts" / "eval_protocol.lock.json"
RUNS_DIR = ROOT / "artifacts" / "runs" / EXPERIMENT_ID
MIN_FREE_DISK_GB = 8.0

__all__ = [
    "ADAPTER_PATH",
    "BASE_MODEL_ID",
    "CONFIG_PATH",
    "DATA_GENERATED",
    "DATA_PROCESSED",
    "EVAL_LOCK_PATH",
    "EXPERIMENT_ID",
    "GENERATOR_VERSION",
    "MAX_SEQ_LENGTH",
    "MAX_TOKENS",
    "MIN_FREE_DISK_GB",
    "MLX_MODEL_ID",
    "ROOT",
    "RUNS_DIR",
    "SCHEMA_VERSION",
    "SEED",
    "SMOKE_ADAPTER_PATH",
    "TEMPERATURE",
    "TEST_N",
    "TRAIN_N",
    "VALID_N",
]
