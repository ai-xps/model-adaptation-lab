# Architecture

```mermaid
flowchart TD
  request[SyntheticRequest] --> prompt[FrozenPrompt]
  prompt --> baseline[BaselineMLXGenerate]
  prompt --> train[QLoRATrain]
  train --> adapter[AdapterFiles]
  adapter --> adapted[AdaptedMLXGenerate]
  baseline --> parse[StrictParser]
  adapted --> parse
  parse --> metrics[DeterministicMetrics]
  metrics --> compare[AbsoluteComparison]
  gold[GoldJSON] --> metrics
```

## Data flow

1. The generator writes 28 scenario families and gold JSON without a remote LLM.
2. Family-level assignment keeps whole families in train, validation, or test.
3. Chat JSONL files feed MLX-LM. Gold JSONL files feed scoring.
4. Training and inference share a JSON-only chat template so the assistant turn is JSON rather than a think or tool wrapper.
5. The parser rejects Markdown fences and prose. Failed parses stay in the metric denominator.
6. Baseline and adapted runs share the eval lockfile: prompt hash, test-file hash, model ID, and decoding settings.

## Runtime split

- Portable path: schema, generator, validator, metrics, tests. No MLX import.
- Live path: macOS arm64, MLX-LM, cached or explicitly downloaded 4-bit checkpoint.
