"""JSON-only chat template stays free of think wrappers."""

from __future__ import annotations

from model_adaptation_lab.chat_template import JSON_CHAT_TEMPLATE


def test_json_chat_template_omits_think_block() -> None:
    assert "<think>" not in JSON_CHAT_TEMPLATE
    assert "</think>" not in JSON_CHAT_TEMPLATE
    assert "<|im_start|>assistant" in JSON_CHAT_TEMPLATE
    assert "add_generation_prompt" in JSON_CHAT_TEMPLATE
