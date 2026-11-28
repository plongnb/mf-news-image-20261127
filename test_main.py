"""Gate validation tests for Friday 27 November 2026 world news image entry."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

from main import load_validated_image, read_image_dimensions


def test_entry_gate_and_determinism() -> None:
    src = Path(__file__).resolve().parent / "entry.png"
    data = load_validated_image(src)
    width, height = read_image_dimensions(data)
    assert 1 <= width <= 1024
    assert 1 <= height <= 1024

    with tempfile.TemporaryDirectory() as tmp1, tempfile.TemporaryDirectory() as tmp2:
        subprocess.run(
            [sys.executable, "main.py"],
            env={**os.environ, "MAKEFUN_OUTPUT_DIR": tmp1},
            check=True,
        )
        subprocess.run(
            [sys.executable, "main.py"],
            env={**os.environ, "MAKEFUN_OUTPUT_DIR": tmp2},
            check=True,
        )
        b1 = (Path(tmp1) / "entry.png").read_bytes()
        b2 = (Path(tmp2) / "entry.png").read_bytes()
        assert b1 == b2 == data


if __name__ == "__main__":
    test_entry_gate_and_determinism()
    print(f"ALL TESTS PASSED ({Path('entry.png').stat().st_size} bytes)")
