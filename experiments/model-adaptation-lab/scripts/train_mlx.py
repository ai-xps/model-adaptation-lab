"""Run mlx_lm LoRA with the lab JSON-only chat template."""

from __future__ import annotations

import sys

from model_adaptation_lab.chat_template import bind_json_chat_template


def main() -> None:
    import mlx_lm.lora as lora

    original_load = lora.load

    def load_with_json_template(*args, **kwargs):
        model, tokenizer = original_load(*args, **kwargs)
        bind_json_chat_template(tokenizer)
        return model, tokenizer

    lora.load = load_with_json_template
    sys.argv = ["mlx_lm.lora", *sys.argv[1:]]
    lora.main()


if __name__ == "__main__":
    main()
