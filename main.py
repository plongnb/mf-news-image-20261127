"""Deterministic entrypoint copying the 27 November 2026 world news digest image to /output/entry.png."""

from __future__ import annotations

import os
import struct
from pathlib import Path

MAX_BYTES = 1_048_576
MAX_DIM = 1024
JPEG_SOI = b"\xff\xd8"
JPEG_EOI = b"\xff\xd9"
PNG_SIG = b"\x89PNG\r\n\x1a\n"


def read_image_dimensions(data: bytes) -> tuple[int, int]:
    """Parse (width, height) from whole PNG or JPEG bytes using stdlib only."""
    if data.startswith(PNG_SIG) and len(data) >= 24 and data[12:16] == b"IHDR":
        return struct.unpack(">II", data[16:24])
    if data.startswith(JPEG_SOI):
        idx = 2
        while idx + 4 < len(data):
            if data[idx] != 0xFF:
                idx += 1
                continue
            marker = data[idx + 1]
            if marker == 0xD9 or marker == 0xDA:
                break
            if marker in (0x00, 0x01) or 0xD0 <= marker <= 0xD7:
                idx += 2
                continue
            seg_len = struct.unpack(">H", data[idx + 2 : idx + 4])[0]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3) and idx + 9 <= len(data):
                h, w = struct.unpack(">HH", data[idx + 5 : idx + 9])
                return w, h
            idx += 2 + seg_len
    raise ValueError("Unable to read PNG/JPEG dimensions.")


def load_validated_image(image_path: Path) -> bytes:
    """Read entry.png bytes and verify image format, dimensions <=1024, and 1 MiB cap."""
    data = image_path.read_bytes()
    if not data or len(data) > MAX_BYTES:
        raise ValueError(f"Image size {len(data)} exceeds 1..{MAX_BYTES} byte limit.")
    is_png = data.startswith(PNG_SIG) and b"IEND" in data[-16:]
    is_jpeg = data.startswith(JPEG_SOI) and data.endswith(JPEG_EOI)
    if not (is_png or is_jpeg):
        raise ValueError("Unsupported or truncated image payload; expected whole PNG or JPEG.")
    width, height = read_image_dimensions(data)
    if not (1 <= width <= MAX_DIM and 1 <= height <= MAX_DIM):
        raise ValueError(f"Dimensions {width}x{height} exceed {MAX_DIM}x{MAX_DIM}.")
    return data


def main() -> None:
    src = Path(__file__).resolve().parent / "entry.png"
    payload = load_validated_image(src)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "entry.png").write_bytes(payload)


if __name__ == "__main__":
    main()
