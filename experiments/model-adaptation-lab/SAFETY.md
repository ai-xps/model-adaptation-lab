# Safety

This lab uses synthetic enterprise migration requests only.

- No NHS, Kainos, BMC, patient, or other real organisational records are used.
- The assistant is an extraction aid for a portfolio experiment. It is not a production change-advisory system.
- Outputs can be wrong, incomplete, or over-confident in tone even when no confidence field is present. Human review rules exist because some requests are ambiguous or high risk.
- The benchmark is small and synthetic. Scores do not measure real migration quality, safety, or regulatory compliance.
- Model weights and adapters stay out of Git. Do not upload adapters or datasets to Hugging Face from this lab.
- Apple Silicon MLX is the only supported live runtime. There is no CUDA fallback.
