"""malab CLI: generate, validate, eval, train, compare, report."""

from __future__ import annotations

import argparse
import json
import os
import platform
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

from model_adaptation_lab.compare import compare_metrics
from model_adaptation_lab.config import (
    ADAPTER_PATH,
    BASE_MODEL_ID,
    CONFIG_PATH,
    DATA_PROCESSED,
    EVAL_LOCK_PATH,
    EXPERIMENT_ID,
    MAX_TOKENS,
    MLX_MODEL_ID,
    ROOT,
    RUNS_DIR,
    SEED,
    SMOKE_ADAPTER_PATH,
    TEMPERATURE,
)
from model_adaptation_lab.envcheck import inspect_environment, write_environment_report
from model_adaptation_lab.errors import analyse_errors, render_error_report
from model_adaptation_lab.generate import generate_dataset
from model_adaptation_lab.manifest import sha256_file, write_manifest
from model_adaptation_lab.metrics import score_run
from model_adaptation_lab.prompts import prompt_sha256
from model_adaptation_lab.train import adapter_files_exist, load_train_config, verify_adapter
from model_adaptation_lab.validate_data import load_jsonl, validate_dataset


def _write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def write_eval_lockfile() -> dict:
    test_path = DATA_PROCESSED / "test.jsonl"
    payload = {
        "experiment_id": EXPERIMENT_ID,
        "prompt_sha256": prompt_sha256(),
        "test_sha256": sha256_file(test_path),
        "model_id": MLX_MODEL_ID,
        "base_model_id": BASE_MODEL_ID,
        "temperature": TEMPERATURE,
        "max_tokens": MAX_TOKENS,
        "decoding": "greedy",
    }
    _write_json(EVAL_LOCK_PATH, payload)
    return payload


def cmd_generate(_: argparse.Namespace) -> int:
    splits = generate_dataset(SEED)
    write_manifest(splits, SEED)
    write_eval_lockfile()
    print(json.dumps({name: len(rows) for name, rows in splits.items()}, indent=2))
    return 0


def cmd_validate(_: argparse.Namespace) -> int:
    from model_adaptation_lab.validate_data import main as validate_main

    return validate_main()


def _ensure_lockfile() -> dict:
    test_path = DATA_PROCESSED / "test.jsonl"
    payload = {
        "experiment_id": EXPERIMENT_ID,
        "prompt_sha256": prompt_sha256(),
        "test_sha256": sha256_file(test_path),
        "model_id": MLX_MODEL_ID,
        "base_model_id": BASE_MODEL_ID,
        "temperature": TEMPERATURE,
        "max_tokens": MAX_TOKENS,
        "decoding": "greedy",
    }
    if EVAL_LOCK_PATH.exists():
        existing = json.loads(EVAL_LOCK_PATH.read_text(encoding="utf-8"))
        for key in ("prompt_sha256", "test_sha256", "model_id", "temperature", "max_tokens"):
            if existing.get(key) != payload[key]:
                raise SystemExit(f"eval lockfile mismatch on {key}")
        return existing
    _write_json(EVAL_LOCK_PATH, payload)
    return payload


def _package_version(name: str) -> str:
    from importlib.metadata import PackageNotFoundError, version

    try:
        return version(name)
    except PackageNotFoundError:
        return "not-installed"


def _software_versions() -> dict[str, str]:
    return {
        "python": platform.python_version(),
        "mlx_lm": _package_version("mlx-lm"),
        "mlx": _package_version("mlx"),
    }


def cmd_eval(args: argparse.Namespace) -> int:
    env = inspect_environment()
    if not env["darwin_arm64"]:
        print("Live evaluation requires macOS arm64.", file=sys.stderr)
        return 2
    if not env["mlx_available"]:
        print("mlx-lm is not installed in this environment.", file=sys.stderr)
        return 2
    if not env["model_cached"] and os.environ.get("MALAB_ALLOW_DOWNLOAD") != "1":
        print(
            "Model weights are not cached. Re-run with MALAB_ALLOW_DOWNLOAD=1 "
            "after reviewing disk requirements, or download explicitly.",
            file=sys.stderr,
        )
        return 2
    split = args.split
    gold_rows = load_jsonl(DATA_PROCESSED / f"{split}.gold.jsonl")
    adapter = None
    run_name = "baseline"
    if args.adapted:
        if not adapter_files_exist():
            print("Adapted evaluation requires a trained adapter.", file=sys.stderr)
            return 2
        adapter = str(ADAPTER_PATH)
        run_name = "adapted"
    lock = _ensure_lockfile()
    from model_adaptation_lab.infer import generate_split

    raw_outputs = generate_split(gold_rows, adapter_path=adapter)
    run_dir = RUNS_DIR / run_name
    run_dir.mkdir(parents=True, exist_ok=True)
    raw_path = run_dir / "raw.jsonl"
    with raw_path.open("w", encoding="utf-8") as handle:
        for row, raw in zip(gold_rows, raw_outputs, strict=True):
            handle.write(json.dumps({"id": row["id"], "raw": raw}, ensure_ascii=False) + "\n")
    scored = score_run(gold_rows, raw_outputs)
    parsed_path = run_dir / "parsed.jsonl"
    records_path = run_dir / "records.jsonl"
    with parsed_path.open("w", encoding="utf-8") as parsed_handle, records_path.open(
        "w", encoding="utf-8"
    ) as records_handle:
        for item in scored["per_record"]:
            parsed_handle.write(json.dumps(item, ensure_ascii=False) + "\n")
            records_handle.write(json.dumps(item, ensure_ascii=False) + "\n")
    metrics_name = "adapted_metrics.json" if args.adapted else "baseline_metrics.json"
    _write_json(ROOT / "artifacts" / metrics_name, scored["metrics"])
    report_name = (
        "classification_adapted.md" if args.adapted else "classification_baseline.md"
    )
    report_path = ROOT / "reports" / report_name
    report_path.write_text(
        "\n\n".join(
            f"# {name}\n\n```\n{text}\n```"
            for name, text in scored["classification_reports"].items()
        )
        + "\n",
        encoding="utf-8",
    )
    analysis = analyse_errors(gold_rows, raw_outputs)
    _write_json(run_dir / "error_analysis.json", analysis)
    manifest = {
        "experiment_id": EXPERIMENT_ID,
        "run": run_name,
        "split": split,
        "model_id": MLX_MODEL_ID,
        "adapter_path": adapter,
        "generation": lock,
        "software": _software_versions(),
        "utc": datetime.now(UTC).isoformat(),
        "n": len(gold_rows),
    }
    _write_json(run_dir / "run_manifest.json", manifest)
    print(json.dumps(scored["metrics"], indent=2))
    return 0


def cmd_train(args: argparse.Namespace) -> int:
    env = inspect_environment()
    write_environment_report(ROOT / "reports" / "environment.json")
    if not env["darwin_arm64"] or not env["mlx_available"] or not env["disk_ok"]:
        print(json.dumps(env, indent=2), file=sys.stderr)
        return 2
    if not env["model_cached"] and os.environ.get("MALAB_ALLOW_DOWNLOAD") != "1":
        print("Weights not cached. Set MALAB_ALLOW_DOWNLOAD=1 to download.", file=sys.stderr)
        return 2
    load_train_config()
    issues = validate_dataset()
    if issues:
        print("Dataset validation failed; refusing to train.", file=sys.stderr)
        return 1
    smoke = bool(args.smoke)
    if not smoke and os.environ.get("MALAB_RUN_FULL_TRAIN") != "1":
        print(
            "Full 300-iteration training is gated. Set MALAB_RUN_FULL_TRAIN=1 to start it.",
            file=sys.stderr,
        )
        return 2
    adapter_path = SMOKE_ADAPTER_PATH if smoke else ADAPTER_PATH
    adapter_path.mkdir(parents=True, exist_ok=True)
    cmd = [
        sys.executable,
        str(ROOT / "scripts" / "train_mlx.py"),
        "--config",
        str(CONFIG_PATH),
        "--adapter-path",
        str(adapter_path),
    ]
    if smoke:
        cmd.extend(["--iters", "2", "--steps-per-eval", "2", "--save-every", "2"])
    log_path = adapter_path / "train.log"
    with log_path.open("w", encoding="utf-8") as log_handle:
        proc = subprocess.run(cmd, cwd=ROOT, stdout=log_handle, stderr=subprocess.STDOUT)
    if proc.returncode != 0:
        print(f"Training failed; see {log_path}", file=sys.stderr)
        return proc.returncode
    verify_adapter(adapter_path)
    from model_adaptation_lab.train import verify_adapter_load

    probe = verify_adapter_load(adapter_path)
    print(
        json.dumps(
            {
                "status": "completed",
                "adapter_path": str(adapter_path),
                "load_check_chars": len(probe),
            },
            indent=2,
        )
    )
    return 0


def cmd_compare(_: argparse.Namespace) -> int:
    baseline_path = ROOT / "artifacts" / "baseline_metrics.json"
    adapted_path = ROOT / "artifacts" / "adapted_metrics.json"
    if not baseline_path.exists() or not adapted_path.exists():
        print("Comparison requires both baseline_metrics.json and adapted_metrics.json")
        return 2
    baseline = json.loads(baseline_path.read_text(encoding="utf-8"))
    adapted = json.loads(adapted_path.read_text(encoding="utf-8"))
    comparison = compare_metrics(baseline, adapted)
    _write_json(ROOT / "artifacts" / "comparison_metrics.json", comparison)
    print(json.dumps(comparison["absolute_delta_adapted_minus_baseline"], indent=2))
    return 0


def cmd_report(_: argparse.Namespace) -> int:
    baseline = ROOT / "artifacts" / "baseline_metrics.json"
    adapted = ROOT / "artifacts" / "adapted_metrics.json"
    comparison = ROOT / "artifacts" / "comparison_metrics.json"
    analysis_path = RUNS_DIR / "adapted" / "error_analysis.json"
    if not analysis_path.exists():
        analysis_path = RUNS_DIR / "baseline" / "error_analysis.json"
    analysis = (
        json.loads(analysis_path.read_text(encoding="utf-8")) if analysis_path.exists() else None
    )
    (ROOT / "reports" / "error_analysis.md").write_text(
        render_error_report("Error analysis", analysis), encoding="utf-8"
    )
    status = {
        "baseline": "RAN" if baseline.exists() else "NOT RUN",
        "adapted": "RAN" if adapted.exists() else "NOT RUN",
        "comparison": "RAN" if comparison.exists() else "NOT RUN",
        "training": "RAN" if adapter_files_exist() else "NOT RUN",
    }
    _write_json(ROOT / "reports" / "run_status.json", status)
    print(json.dumps(status, indent=2))
    return 0


def cmd_preflight(_: argparse.Namespace) -> int:
    env = inspect_environment()
    write_environment_report(ROOT / "reports" / "environment.json")
    print(json.dumps(env, indent=2))
    try:
        load_train_config()
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    issues = validate_dataset()
    if issues:
        print("Dataset validation failed", file=sys.stderr)
        return 1
    manifest_path = DATA_PROCESSED / "manifest.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        test_hash = manifest.get("hashes", {}).get("test")
        from model_adaptation_lab.manifest import sha256_file as _sha

        if test_hash and test_hash != _sha(DATA_PROCESSED / "test.jsonl"):
            print("Dataset hash mismatch against manifest.", file=sys.stderr)
            return 1
    if not env["darwin_arm64"]:
        return 2
    if not env["mlx_available"] or not env["disk_ok"]:
        return 2
    if not env["model_cached"]:
        print(
            "Download command:\n"
            f"  MALAB_ALLOW_DOWNLOAD=1 {sys.executable} -c "
            f"\"from mlx_lm import load; load('{MLX_MODEL_ID}')\"",
            file=sys.stderr,
        )
        return 2
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="malab")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("generate").set_defaults(func=cmd_generate)
    sub.add_parser("validate").set_defaults(func=cmd_validate)
    eval_parser = sub.add_parser("eval")
    eval_parser.add_argument("--split", default="test", choices=["valid", "test"])
    eval_parser.add_argument("--adapted", action="store_true")
    eval_parser.set_defaults(func=cmd_eval)
    train_parser = sub.add_parser("train")
    train_parser.add_argument("--smoke", action="store_true")
    train_parser.set_defaults(func=cmd_train)
    sub.add_parser("compare").set_defaults(func=cmd_compare)
    sub.add_parser("report").set_defaults(func=cmd_report)
    sub.add_parser("preflight").set_defaults(func=cmd_preflight)
    return parser


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    raise SystemExit(args.func(args))


if __name__ == "__main__":
    main()
