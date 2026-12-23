"""MLX-LM inference wrapper. Import this module only on the live path."""

from __future__ import annotations

from typing import Any

from model_adaptation_lab.chat_template import bind_json_chat_template
from model_adaptation_lab.config import MAX_TOKENS, MLX_MODEL_ID, TEMPERATURE
from model_adaptation_lab.prompts import SYSTEM_PROMPT, user_prompt


def load_model(adapter_path: str | None = None) -> tuple[Any, Any]:
    """Load the quantised MLX checkpoint, optionally with a trained adapter."""
    from mlx_lm import load

    kwargs: dict[str, Any] = {}
    if adapter_path:
        kwargs["adapter_path"] = adapter_path
    model, tokenizer = load(MLX_MODEL_ID, **kwargs)
    bind_json_chat_template(tokenizer)
    return model, tokenizer


def generate_one(model: Any, tokenizer: Any, request_text: str) -> str:
    """Greedy decode one request with the frozen prompt and max token limit."""
    from mlx_lm import generate
    from mlx_lm.sample_utils import make_sampler

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt(request_text)},
    ]
    prompt = tokenizer.apply_chat_template(
        messages, tokenize=False, add_generation_prompt=True
    )
    sampler = make_sampler(temp=TEMPERATURE)
    return generate(
        model,
        tokenizer,
        prompt=prompt,
        max_tokens=MAX_TOKENS,
        sampler=sampler,
        verbose=False,
    )


def generate_split(
    gold_rows: list[dict],
    adapter_path: str | None = None,
) -> list[str]:
    """Run greedy inference over a gold split."""
    model, tokenizer = load_model(adapter_path)
    outputs: list[str] = []
    for row in gold_rows:
        outputs.append(generate_one(model, tokenizer, row["request"]))
    return outputs
