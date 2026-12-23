"""Host, disk, cache and MLX availability checks."""

from __future__ import annotations

import json
import platform
import shutil
from pathlib import Path

from model_adaptation_lab.config import MIN_FREE_DISK_GB, MLX_MODEL_ID, ROOT


def hf_cache_dir() -> Path:
    return Path.home() / ".cache" / "huggingface" / "hub"


def cached_model_path(model_id: str = MLX_MODEL_ID) -> Path | None:
    folder = hf_cache_dir() / ("models--" + model_id.replace("/", "--"))
    if folder.exists():
        return folder
    return None


def mlx_available() -> tuple[bool, str]:
    try:
        import mlx  # noqa: F401
        import mlx_lm

        version = getattr(mlx_lm, "__version__", "unknown")
        return True, str(version)
    except ImportError as exc:
        return False, str(exc)


def inspect_environment() -> dict:
    usage = shutil.disk_usage(ROOT)
    free_gb = usage.free / (1024**3)
    mlx_ok, mlx_detail = mlx_available()
    cache = cached_model_path()
    return {
        "system": platform.system(),
        "machine": platform.machine(),
        "platform": platform.platform(),
        "python": platform.python_version(),
        "darwin_arm64": platform.system() == "Darwin" and platform.machine() == "arm64",
        "free_disk_gb": round(free_gb, 2),
        "disk_ok": free_gb >= MIN_FREE_DISK_GB,
        "mlx_available": mlx_ok,
        "mlx_lm_version": mlx_detail if mlx_ok else None,
        "mlx_error": None if mlx_ok else mlx_detail,
        "model_id": MLX_MODEL_ID,
        "model_cached": cache is not None,
    }


def write_environment_report(path: Path) -> dict:
    payload = inspect_environment()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload
