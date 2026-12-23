"""Live MLX checks. Skipped unless MALAB_LIVE=1 on macOS arm64."""

from __future__ import annotations

import os
import platform

import pytest

LIVE = os.environ.get("MALAB_LIVE") == "1"
ARM = platform.system() == "Darwin" and platform.machine() == "arm64"


@pytest.mark.skipif(not (LIVE and ARM), reason="live MLX path is opt-in on macOS arm64")
def test_cached_or_download_gate() -> None:
    from model_adaptation_lab.envcheck import inspect_environment

    env = inspect_environment()
    assert env["darwin_arm64"] is True
    assert env["mlx_available"] is True
