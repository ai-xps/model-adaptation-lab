# Portfolio review

Start here if you have about ten minutes.

1. Read the aim in [AIMS_AND_OBJECTIVES.md](AIMS_AND_OBJECTIVES.md).
2. Read the JSON contract in [OUTPUT_CONTRACT.md](OUTPUT_CONTRACT.md).
3. Read the frozen protocol in [PROTOCOL.md](PROTOCOL.md).
4. Open `data/processed/manifest.json` for split counts and hashes.
5. Open `reports/experiment_report.md` for the measured baseline, adapted, and comparison figures.
6. Run the portable commands in [REPRODUCIBILITY.md](REPRODUCIBILITY.md).

## What good looks like

- The validator fails closed on schema, quote, leakage, or hash errors.
- Baseline and adapted evals share one lockfile.
- Comparison tables show absolute deltas, not invented percentage wins.
- Safety notes stay visible: synthetic only, not production, not clinically validated.

## What this is not

This is not the Healthcare Intelligence Platform, and it is not the Northmere policy fine-tune lab. Those repositories stay separate.
