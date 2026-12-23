# Data

All records are synthetic. No external enterprise corpus is used.

| File | Role |
| --- | --- |
| `generated/scenarios.jsonl` | 672 family variants with request text and gold JSON |
| `processed/train.jsonl` | 420 MLX-LM chat rows |
| `processed/valid.jsonl` | 90 MLX-LM chat rows |
| `processed/test.jsonl` | 90 MLX-LM chat rows |
| `processed/*.gold.jsonl` | Gold records used by metrics |
| `processed/manifest.json` | Seed, counts, distributions, SHA-256 hashes |
| `processed/family_assignment.json` | Family IDs for each split |

Split rule: whole families stay in one split. Seed 42 assigns 20 / 4 / 4 families, then variants fill 420 / 90 / 90.

The portable length check uses `ceil(chars / 4)` against `max_seq_length=1024`. That is an approximation. A tokenizer check runs only when MLX is installed and the checkpoint is cached.
