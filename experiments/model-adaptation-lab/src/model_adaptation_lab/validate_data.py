"""Standalone dataset validation. Critical failures exit non-zero."""

from __future__ import annotations

import json
import math
from pathlib import Path

from pydantic import ValidationError

from model_adaptation_lab.config import DATA_PROCESSED, MAX_SEQ_LENGTH, TEST_N, TRAIN_N, VALID_N
from model_adaptation_lab.manifest import sha256_file
from model_adaptation_lab.prompts import SYSTEM_PROMPT, user_prompt
from model_adaptation_lab.schema import validate_schema
from model_adaptation_lab.semantics import quotes_are_valid, validate_semantics
from model_adaptation_lab.splits import assert_no_duplicate_requests, assert_no_family_leakage
from model_adaptation_lab.vocab import STRATEGIES, WORKSTREAMS


def load_jsonl(path: Path) -> list[dict]:
    rows: list[dict] = []
    with path.open(encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_no}: malformed JSON: {exc}") from exc
    return rows


def approx_tokens(text: str) -> int:
    """Documented portable approximation: ceil(chars / 4)."""
    return math.ceil(len(text) / 4)


def validate_dataset(processed_dir: Path = DATA_PROCESSED) -> list[str]:
    """Return critical issues. Empty means the dataset passed."""
    issues: list[str] = []
    gold_splits: dict[str, list[dict]] = {}
    expected = {"train": TRAIN_N, "valid": VALID_N, "test": TEST_N}

    for split, count in expected.items():
        gold_path = processed_dir / f"{split}.gold.jsonl"
        chat_path = processed_dir / f"{split}.jsonl"
        if not gold_path.exists():
            issues.append(f"missing {gold_path}")
            continue
        if not chat_path.exists():
            issues.append(f"missing {chat_path}")
            continue
        try:
            gold_rows = load_jsonl(gold_path)
            chat_rows = load_jsonl(chat_path)
        except ValueError as exc:
            issues.append(str(exc))
            continue
        gold_splits[split] = gold_rows
        if len(gold_rows) != count:
            issues.append(f"{split} gold count {len(gold_rows)} != {count}")
        if len(chat_rows) != count:
            issues.append(f"{split} chat count {len(chat_rows)} != {count}")
        if len(gold_rows) != len(chat_rows):
            issues.append(f"{split} gold/chat length mismatch")
            continue
        for gold, chat in zip(gold_rows, chat_rows, strict=True):
            issues.extend(_validate_pair(split, gold, chat))

    if len(gold_splits) == 3:
        try:
            assert_no_family_leakage(gold_splits)
        except AssertionError as exc:
            issues.append(str(exc))
        try:
            assert_no_duplicate_requests(gold_splits)
        except AssertionError as exc:
            issues.append(str(exc))
        workstreams = {row["gold"]["workstream"] for rows in gold_splits.values() for row in rows}
        strategies = {
            row["gold"]["migration_strategy"] for rows in gold_splits.values() for row in rows
        }
        missing_ws = set(WORKSTREAMS) - workstreams
        missing_st = set(STRATEGIES) - strategies
        if missing_ws:
            issues.append(f"workstream coverage missing: {sorted(missing_ws)}")
        if missing_st:
            issues.append(f"strategy coverage missing: {sorted(missing_st)}")
        expected_families = {"train": 20, "valid": 4, "test": 4}
        for split, rows in gold_splits.items():
            family_count = len({row["scenario_family_id"] for row in rows})
            if family_count != expected_families[split]:
                issues.append(
                    f"{split} family count {family_count} != {expected_families[split]}"
                )
        issues.extend(_validate_manifest(processed_dir))
        issues.extend(_optional_tokenizer_check(gold_splits))
    return issues


def _validate_manifest(processed_dir: Path) -> list[str]:
    issues: list[str] = []
    manifest_path = processed_dir / "manifest.json"
    if not manifest_path.exists():
        return [f"missing {manifest_path}"]
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"malformed manifest: {exc}"]
    hashes = manifest.get("hashes", {})
    files = {
        "train": processed_dir / "train.jsonl",
        "valid": processed_dir / "valid.jsonl",
        "test": processed_dir / "test.jsonl",
        "train_gold": processed_dir / "train.gold.jsonl",
        "valid_gold": processed_dir / "valid.gold.jsonl",
        "test_gold": processed_dir / "test.gold.jsonl",
    }
    for name, path in files.items():
        if name not in hashes:
            issues.append(f"manifest missing hash for {name}")
            continue
        if path.exists() and hashes[name] != sha256_file(path):
            issues.append(f"manifest hash mismatch for {name}")
    return issues


def _optional_tokenizer_check(gold_splits: dict[str, list[dict]]) -> list[str]:
    """Live extra: count tokens with the MLX tokenizer when it is installed."""
    try:
        from mlx_lm import load
    except ImportError:
        return []
    from model_adaptation_lab.config import MLX_MODEL_ID
    from model_adaptation_lab.envcheck import cached_model_path

    if cached_model_path() is None:
        return []
    _, tokenizer = load(MLX_MODEL_ID)
    issues: list[str] = []
    for split, rows in gold_splits.items():
        chat_path = DATA_PROCESSED / f"{split}.jsonl"
        if not chat_path.exists():
            continue
        for gold, chat in zip(rows, load_jsonl(chat_path), strict=True):
            tokens = tokenizer.apply_chat_template(
                chat["messages"], tokenize=True, add_generation_prompt=False
            )
            if len(tokens) > MAX_SEQ_LENGTH:
                issues.append(
                    f"{gold['id']} tokenizer length {len(tokens)} exceeds {MAX_SEQ_LENGTH}"
                )
    return issues


def _validate_pair(split: str, gold: dict, chat: dict) -> list[str]:
    issues: list[str] = []
    required = {"id", "scenario_family_id", "request", "gold"}
    missing = required - set(gold)
    if missing:
        return [f"{split} record missing fields: {sorted(missing)}"]
    try:
        record = validate_schema(gold["gold"])
    except ValidationError as exc:
        return [f"{gold.get('id', '?')} invalid gold schema: {exc}"]
    if not quotes_are_valid(record, gold["request"]):
        issues.append(f"{gold['id']} gold evidence quote is not a substring")
    semantic = validate_semantics(record, gold["request"])
    if semantic:
        issues.append(f"{gold['id']} gold semantic issues: {semantic}")
    messages = chat.get("messages")
    if not isinstance(messages, list) or len(messages) != 3:
        issues.append(f"{gold['id']} chat messages must be system/user/assistant")
        return issues
    roles = [item.get("role") for item in messages]
    if roles != ["system", "user", "assistant"]:
        issues.append(f"{gold['id']} chat roles {roles} are invalid")
    if messages[0].get("content") != SYSTEM_PROMPT:
        issues.append(f"{gold['id']} system prompt drifted from the frozen prompt")
    if messages[1].get("content") != user_prompt(gold["request"]):
        issues.append(f"{gold['id']} user prompt does not match the request")
    try:
        assistant = json.loads(messages[2].get("content", ""))
    except json.JSONDecodeError:
        issues.append(f"{gold['id']} assistant content is not JSON")
        return issues
    if assistant != gold["gold"]:
        issues.append(f"{gold['id']} assistant JSON does not match gold")
    joined = "\n".join(str(item.get("content", "")) for item in messages)
    tokens = approx_tokens(joined)
    if tokens > MAX_SEQ_LENGTH:
        issues.append(
            f"{gold['id']} approximate length {tokens} exceeds max_seq_length {MAX_SEQ_LENGTH}"
        )
    return issues


def main() -> int:
    issues = validate_dataset()
    if issues:
        print("DATASET VALIDATION FAILED")
        for issue in issues:
            print(f"- {issue}")
        return 1
    print("DATASET VALIDATION PASSED")
    return 0
