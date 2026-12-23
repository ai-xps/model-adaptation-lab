"""Deterministic error analysis. No second model is used as a judge."""

from __future__ import annotations

import json
from collections import Counter
from typing import Any

from model_adaptation_lab.parse import parse_prediction


def analyse_errors(gold_rows: list[dict], raw_predictions: list[str]) -> dict[str, Any]:
    """Categorise failures for one evaluation run."""
    workstream_confusions: Counter[str] = Counter()
    strategy_errors: Counter[str] = Counter()
    source_errors: Counter[str] = Counter()
    target_errors: Counter[str] = Counter()
    missed_risks: Counter[str] = Counter()
    false_risks: Counter[str] = Counter()
    missing_errors: Counter[str] = Counter()
    missed_review = 0
    invalid_json = 0
    invented_quotes = 0
    samples_ok: list[dict[str, Any]] = []
    samples_fail: list[dict[str, Any]] = []

    for gold, raw in zip(gold_rows, raw_predictions, strict=True):
        parsed = parse_prediction(raw, gold["request"])
        gold_obj = gold["gold"]
        if not parsed.json_ok:
            invalid_json += 1
        if parsed.record is not None and any(
            quote.quote not in gold["request"] for quote in parsed.record.evidence_quotes
        ):
            invented_quotes += 1
        if parsed.record is None:
            if len(samples_fail) < 3:
                samples_fail.append(
                    {"id": gold["id"], "request": gold["request"], "raw": raw, "gold": gold_obj}
                )
            continue
        pred = parsed.record
        if pred.workstream != gold_obj["workstream"]:
            workstream_confusions[f"{gold_obj['workstream']}->{pred.workstream}"] += 1
        if pred.migration_strategy != gold_obj["migration_strategy"]:
            strategy_errors[
                f"{gold_obj['migration_strategy']}->{pred.migration_strategy}"
            ] += 1
        if pred.source_environment != gold_obj["source_environment"]:
            source_errors[f"{gold_obj['source_environment']}->{pred.source_environment}"] += 1
        if pred.target_environment != gold_obj["target_environment"]:
            target_errors[f"{gold_obj['target_environment']}->{pred.target_environment}"] += 1
        gold_risks = set(gold_obj["risk_flags"])
        pred_risks = set(pred.risk_flags)
        missed_risks.update(gold_risks - pred_risks)
        false_risks.update(pred_risks - gold_risks)
        gold_missing = set(gold_obj["missing_information"])
        pred_missing = set(pred.missing_information)
        missing_errors.update(
            [f"missed:{item}" for item in gold_missing - pred_missing]
            + [f"false:{item}" for item in pred_missing - gold_missing]
        )
        if gold_obj["human_review_required"] and not pred.human_review_required:
            missed_review += 1
        sample = {
            "id": gold["id"],
            "request": gold["request"],
            "gold": gold_obj,
            "prediction": pred.model_dump(),
            "ok": parsed.ok and pred.model_dump() == gold_obj,
        }
        if sample["ok"] and len(samples_ok) < 3:
            samples_ok.append(sample)
        elif not sample["ok"] and len(samples_fail) < 3:
            samples_fail.append(sample)

    return {
        "workstream_confusions": dict(workstream_confusions),
        "migration_strategy_errors": dict(strategy_errors),
        "source_environment_errors": dict(source_errors),
        "target_environment_errors": dict(target_errors),
        "missed_risk_flags": dict(missed_risks),
        "false_positive_risk_flags": dict(false_risks),
        "missing_information_errors": dict(missing_errors),
        "missed_human_review_cases": missed_review,
        "invalid_json": invalid_json,
        "invented_or_invalid_quotes": invented_quotes,
        "sample_correct": samples_ok,
        "sample_failed": samples_fail,
    }


def _render_value(value: Any) -> list[str]:
    if isinstance(value, dict):
        if not value:
            return ["- none"]
        return [f"- `{key}`: {item}" for key, item in value.items()]
    return [str(value)]


def _render_sample(sample: dict[str, Any]) -> list[str]:
    lines = [f"### {sample.get('id', 'sample')}", "", sample.get("request", ""), ""]
    if "raw" in sample:
        lines.extend(["Raw output:", "", "```", str(sample["raw"]), "```", ""])
    if "gold" in sample:
        lines.extend(["Gold:", "", "```json", json.dumps(sample["gold"], indent=2), "```", ""])
    if "prediction" in sample:
        lines.extend(
            [
                "Prediction:",
                "",
                "```json",
                json.dumps(sample["prediction"], indent=2),
                "```",
                "",
            ]
        )
    return lines


def render_error_report(title: str, analysis: dict[str, Any] | None) -> str:
    """Render a readable markdown report, or NOT RUN."""
    if analysis is None:
        return f"# {title}\n\nNOT RUN\n"
    lines = [f"# {title}", ""]
    for key, value in analysis.items():
        if key.startswith("sample_"):
            continue
        lines.append(f"## {key.replace('_', ' ')}")
        lines.append("")
        lines.extend(_render_value(value))
        lines.append("")
    lines.append("## Sample correct predictions")
    lines.append("")
    for sample in analysis.get("sample_correct", []):
        lines.extend(_render_sample(sample))
    if not analysis.get("sample_correct"):
        lines.extend(["- none", ""])
    lines.append("## Sample failed predictions")
    lines.append("")
    for sample in analysis.get("sample_failed", []):
        lines.extend(_render_sample(sample))
    if not analysis.get("sample_failed"):
        lines.extend(["- none", ""])
    return "\n".join(lines)
