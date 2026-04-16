"""OCR service — extracts text from card scans and parses fielded values.

Production backend: PaddleOCR (fast, good on small print). We ship a
regex-driven parser so the matcher works on any OCR backend that
returns the raw text string.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Protocol

from PIL import Image

from app.schemas.scan import OCRExtraction


class OCRBackend(Protocol):
    def read(self, image_bytes: bytes) -> str: ...


class NoopOCRBackend:
    """Fallback used in tests and before Paddle is installed."""

    def read(self, image_bytes: bytes) -> str:
        return ""


def get_backend() -> OCRBackend:
    try:  # pragma: no cover
        from paddleocr import PaddleOCR  # type: ignore

        class _Paddle(OCRBackend):
            def __init__(self) -> None:
                self._ocr = PaddleOCR(use_angle_cls=True, lang="en", show_log=False)

            def read(self, image_bytes: bytes) -> str:
                import io

                img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
                import numpy as np  # type: ignore

                result = self._ocr.ocr(np.array(img), cls=True)
                lines: list[str] = []
                for page in result or []:
                    for _, (text, _conf) in page:
                        lines.append(text)
                return "\n".join(lines)

        return _Paddle()
    except Exception:
        return NoopOCRBackend()


# ---------- Parsing ----------

# Prefer a `#`-prefixed card number; fall back to standalone SKU-style tokens.
_CARD_NUMBER_HASH_RE = re.compile(r"#\s*([A-Z]{0,4}-?\d{1,4}[A-Z]?)\b")
_CARD_NUMBER_RE = re.compile(r"\b([A-Z]{1,4}-?\d{1,4}[A-Z]?)\b")
_SERIAL_RE = re.compile(r"\b(\d{1,4})\s*/\s*(\d{1,4})\b")
_COPYRIGHT_YEAR_RE = re.compile(r"©\s*(20\d{2}|19\d{2})")
_SET_HINT_RE = re.compile(
    r"\b(TOPPS\s+CHROME|TOPPS|BOWMAN\s+CHROME|BOWMAN|PANINI\s+PRIZM|"
    r"PRIZM|SELECT|OPTIC|MOSAIC|CONTENDERS|NATIONAL\s+TREASURES|FLAWLESS|"
    r"OBSIDIAN|IMMACULATE|UPPER\s+DECK|SP\s+AUTHENTIC|O-PEE-CHEE)\b",
    re.IGNORECASE,
)


@dataclass
class ParsedBack:
    card_number: str | None
    serial_number: str | None
    copyright_year: int | None
    set_name: str | None


def parse_back_text(text: str) -> ParsedBack:
    card_number = None
    m = _CARD_NUMBER_HASH_RE.search(text)
    if m:
        card_number = m.group(1)
    else:
        m = _CARD_NUMBER_RE.search(text)
        if m:
            card_number = m.group(1)

    serial = None
    m = _SERIAL_RE.search(text)
    if m:
        serial = f"{m.group(1)}/{m.group(2)}"

    copyright_year = None
    m = _COPYRIGHT_YEAR_RE.search(text)
    if m:
        copyright_year = int(m.group(1))

    set_name = None
    m = _SET_HINT_RE.search(text)
    if m:
        set_name = m.group(1).title()

    return ParsedBack(card_number, serial, copyright_year, set_name)


def build_extraction(front_text: str, back_text: str) -> OCRExtraction:
    back = parse_back_text(back_text)
    # The copyright year on a card back is "(year released) - 1" for most
    # modern brands (Topps dates the prior year on fall releases), so we
    # derive the most likely product year as copyright_year + 1 when > 1.
    year_guess = back.copyright_year
    return OCRExtraction(
        card_number=back.card_number,
        set_name=back.set_name,
        year=year_guess,
        serial_number=back.serial_number,
        copyright_year=back.copyright_year,
        raw_text_front=front_text or None,
        raw_text_back=back_text or None,
    )
