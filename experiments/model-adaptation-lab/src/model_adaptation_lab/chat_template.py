"""JSON-only chat template for Qwen3-4B-Instruct-2507.

The stock Qwen3 template inserts an empty think block into the training
target while the generation prompt stops at `<|im_start|>assistant`.
Baseline instruct decoding still emits JSON. After QLoRA, the adapted
model copied a wrapper and the strict parser rejected every row. This
template keeps the same generation prompt and trains assistant turns as
JSON only. The lab never supplies tools.
"""

from __future__ import annotations

from typing import Any

JSON_CHAT_TEMPLATE = """{%- if messages[0].role == 'system' %}
    {{- '<|im_start|>system\n' + messages[0].content + '<|im_end|>\n' }}
{%- endif %}
{%- for message in messages %}
    {%- if message.content is string %}
        {%- set content = message.content %}
    {%- else %}
        {%- set content = '' %}
    {%- endif %}
    {%- if (message.role == "user") or (message.role == "system" and not loop.first) %}
        {{- '<|im_start|>' + message.role + '\n' + content + '<|im_end|>' + '\n' }}
    {%- elif message.role == "assistant" %}
        {{- '<|im_start|>assistant\n' + content + '<|im_end|>\n' }}
    {%- endif %}
{%- endfor %}
{%- if add_generation_prompt %}
    {{- '<|im_start|>assistant\n' }}
{%- endif %}
"""


def bind_json_chat_template(tokenizer: Any) -> Any:
    """Attach the JSON-only template to an MLX or Hugging Face tokenizer."""
    tokenizer.chat_template = JSON_CHAT_TEMPLATE
    return tokenizer
