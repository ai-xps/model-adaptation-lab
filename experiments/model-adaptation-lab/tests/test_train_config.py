"""Training YAML must match the inspected MLX-LM contract."""

from __future__ import annotations

from model_adaptation_lab.train import load_train_config


def test_train_config_loads() -> None:
    config = load_train_config()
    assert config["mask_prompt"] is True
    assert config["fine_tune_type"] == "lora"
    assert config["lora_parameters"]["keys"] == ["self_attn.q_proj", "self_attn.v_proj"]
    assert config["iters"] == 300
