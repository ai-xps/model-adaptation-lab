# Training summary

Aligned JSON-only chat template. Full 300-iteration QLoRA run.

| Item | Measured value |
| --- | --- |
| Checkpoint | `mlx-community/Qwen3-4B-Instruct-2507-4bit` |
| Trainable parameters | 0.016% (0.655M/4022.468M) |
| Iterations | 300 |
| Peak memory | 3.573 GB |
| Validation loss, iteration 1 | 0.713 |
| Validation loss, iteration 50 | 0.260 |
| Validation loss, iteration 100 | 0.112 |
| Validation loss, iteration 150 | 0.100 |
| Validation loss, iteration 200 | 0.096 |
| Validation loss, iteration 250 | 0.076 |
| Validation loss, iteration 300 | 0.074 |
| Train loss, iteration 300 | 0.043 |
| Load check | completed |

Adapter files stay local under `artifacts/qlora/` and are gitignored.
