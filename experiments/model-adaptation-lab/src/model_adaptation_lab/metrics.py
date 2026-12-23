"""Deterministic metrics. Failed parses stay in the denominator."""

from __future__ import annotations

from typing import Any

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    f1_score,
    precision_recall_fscore_support,
)
from sklearn.preprocessing import MultiLabelBinarizer

from model_adaptation_lab.parse import parse_prediction
from model_adaptation_lab.vocab import (
    ENVIRONMENTS,
    MISSING_INFORMATION,
    RISK_FLAGS,
    STRATEGIES,
    WORKSTREAMS,
)

FAIL_LABEL = "__parse_fail__"


def _safe_div(num: float, den: float) -> float:
    return float(num) / float(den) if den else 0.0


def _multilabel_scores(
    y_true: list[list[str]],
    y_pred: list[list[str]],
    labels: tuple[str, ...],
) -> dict[str, float]:
    encoder = MultiLabelBinarizer(classes=list(labels))
    true_bin = encoder.fit_transform(y_true)
    pred_bin = encoder.transform(y_pred)
    micro = precision_recall_fscore_support(
        true_bin, pred_bin, average="micro", zero_division=0
    )
    macro = precision_recall_fscore_support(
        true_bin, pred_bin, average="macro", zero_division=0
    )
    return {
        "micro_precision": float(micro[0]),
        "micro_recall": float(micro[1]),
        "micro_f1": float(micro[2]),
        "macro_precision": float(macro[0]),
        "macro_recall": float(macro[1]),
        "macro_f1": float(macro[2]),
    }


def score_run(gold_rows: list[dict], raw_predictions: list[str]) -> dict[str, Any]:
    """Score one evaluation run. Lengths must match; failures are not dropped."""
    if len(gold_rows) != len(raw_predictions):
        raise ValueError("gold rows and predictions must have the same length")
    n = len(gold_rows)
    json_ok = 0
    schema_ok = 0
    semantic_ok = 0
    quote_valid_records = 0
    exact = 0
    work_true: list[str] = []
    work_pred: list[str] = []
    strat_true: list[str] = []
    strat_pred: list[str] = []
    src_true: list[str] = []
    src_pred: list[str] = []
    tgt_true: list[str] = []
    tgt_pred: list[str] = []
    review_true: list[int] = []
    review_pred: list[int] = []
    risk_true: list[list[str]] = []
    risk_pred: list[list[str]] = []
    miss_true: list[list[str]] = []
    miss_pred: list[list[str]] = []
    per_record: list[dict[str, Any]] = []

    for gold, raw in zip(gold_rows, raw_predictions, strict=True):
        parsed = parse_prediction(raw, gold["request"])
        gold_obj = gold["gold"]
        json_ok += int(parsed.json_ok)
        schema_ok += int(parsed.schema_ok)
        semantic_ok += int(parsed.semantic_ok)
        pred = parsed.record
        if pred is not None and parsed.semantic_ok:
            quote_valid_records += 1
        work_true.append(gold_obj["workstream"])
        strat_true.append(gold_obj["migration_strategy"])
        src_true.append(gold_obj["source_environment"])
        tgt_true.append(gold_obj["target_environment"])
        review_true.append(int(gold_obj["human_review_required"]))
        risk_true.append(list(gold_obj["risk_flags"]))
        miss_true.append(list(gold_obj["missing_information"]))
        if pred is None:
            work_pred.append(FAIL_LABEL)
            strat_pred.append(FAIL_LABEL)
            src_pred.append(FAIL_LABEL)
            tgt_pred.append(FAIL_LABEL)
            review_pred.append(0)
            risk_pred.append([])
            miss_pred.append([])
        else:
            work_pred.append(pred.workstream)
            strat_pred.append(pred.migration_strategy)
            src_pred.append(pred.source_environment)
            tgt_pred.append(pred.target_environment)
            review_pred.append(int(pred.human_review_required))
            risk_pred.append(list(pred.risk_flags))
            miss_pred.append(list(pred.missing_information))
            if parsed.ok and pred.model_dump() == gold_obj:
                exact += 1
        per_record.append(
            {
                "id": gold["id"],
                "json_ok": parsed.json_ok,
                "schema_ok": parsed.schema_ok,
                "semantic_ok": parsed.semantic_ok,
                "errors": list(parsed.errors),
                "prediction": pred.model_dump() if pred is not None else None,
            }
        )

    work_labels = list(WORKSTREAMS) + [FAIL_LABEL]
    strat_labels = list(STRATEGIES) + [FAIL_LABEL]
    env_labels = list(ENVIRONMENTS) + [FAIL_LABEL]
    review_prf = precision_recall_fscore_support(
        review_true, review_pred, average="binary", zero_division=0
    )
    metrics = {
        "n": n,
        "json_parse_rate": _safe_div(json_ok, n),
        "strict_schema_pass_rate": _safe_div(schema_ok, n),
        "workstream_accuracy": float(accuracy_score(work_true, work_pred)),
        "workstream_macro_f1": float(
            f1_score(work_true, work_pred, labels=work_labels, average="macro", zero_division=0)
        ),
        "migration_strategy_accuracy": float(accuracy_score(strat_true, strat_pred)),
        "migration_strategy_macro_f1": float(
            f1_score(
                strat_true, strat_pred, labels=strat_labels, average="macro", zero_division=0
            )
        ),
        "source_environment_accuracy": float(accuracy_score(src_true, src_pred)),
        "target_environment_accuracy": float(accuracy_score(tgt_true, tgt_pred)),
        "risk_flags": _multilabel_scores(risk_true, risk_pred, RISK_FLAGS),
        "missing_information": _multilabel_scores(miss_true, miss_pred, MISSING_INFORMATION),
        "human_review_precision": float(review_prf[0]),
        "human_review_recall": float(review_prf[1]),
        "human_review_f1": float(review_prf[2]),
        "evidence_quote_validity_rate": _safe_div(quote_valid_records, n),
        "full_record_exact_match": _safe_div(exact, n),
        "invalid_malformed_output_rate": _safe_div(n - schema_ok, n),
        "semantic_pass_rate": _safe_div(semantic_ok, n),
    }
    reports = {
        "workstream": classification_report(
            work_true,
            work_pred,
            labels=work_labels,
            zero_division=0,
        ),
        "migration_strategy": classification_report(
            strat_true,
            strat_pred,
            labels=strat_labels,
            zero_division=0,
        ),
        "source_environment": classification_report(
            src_true,
            src_pred,
            labels=env_labels,
            zero_division=0,
        ),
        "target_environment": classification_report(
            tgt_true,
            tgt_pred,
            labels=env_labels,
            zero_division=0,
        ),
    }
    return {"metrics": metrics, "per_record": per_record, "classification_reports": reports}
