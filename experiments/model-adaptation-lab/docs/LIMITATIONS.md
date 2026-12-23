# Limitations

- The corpus is synthetic and templated.
- Test and validation each contain 90 rows from four families.
- Strategy coverage is uneven; `rehost` and `replatform` appear more often than `replace` or `retire`.
- The portable length check uses `ceil(chars/4)` and is an approximation.
- QLoRA keys are limited to `self_attn.q_proj` and `self_attn.v_proj`.
- Greedy decoding measures one output, not a distribution of outputs.
- No human adjudication of model errors beyond deterministic rules.
- Results apply to this checkpoint, prompt, seed, and JSON-only chat template. They are not a production claim.
- Macro F1 averages over the full label vocabulary, including labels with zero support in the four-family test split.
- Full-record exact match is strict: gold evidence quotes use short template spans, so a valid longer quote still fails exact match.
- The first unaligned adapter run is retained as a failure record. Published adapted metrics come from the later aligned run.
