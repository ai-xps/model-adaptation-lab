# CV summary

Built an inspectable MLX QLoRA lab that adapts `Qwen3-4B-Instruct-2507` to emit a strict JSON migration-intake record from synthetic enterprise requests. The lab freezes the prompt, schema, family-level splits, and decoding settings, then compares baseline and adapted runs with deterministic metrics. Failed parses stay in the denominator. Weights and adapters stay out of Git.

On the frozen 90-row synthetic test split, aligned QLoRA raised strict schema pass rate from 0.767 to 0.944 and migration-strategy accuracy from 0.656 to 0.922. Full-record exact match rose from 0.000 to 0.056. JSON parse rate moved from 1.000 to 0.978. These figures come from the measured artefacts and describe this lab only.
