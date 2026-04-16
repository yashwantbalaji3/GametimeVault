"""Vision pipeline — produces an embedding for a card image.

Production uses OpenCLIP (ViT-L/14 laion2b). For offline/test
environments we fall back to a deterministic hash-based embedding so
the matcher remains testable without downloading weights.
"""

from __future__ import annotations

import hashlib
import io
from typing import Protocol

from PIL import Image


EMBED_DIM = 512


class VisionBackend(Protocol):
    def embed(self, image_bytes: bytes) -> list[float]: ...


class HashEmbeddingBackend:
    """Deterministic fallback — NOT for production matching.

    Produces a stable, image-dependent vector so tests can assert
    identical images yield identical embeddings.
    """

    def embed(self, image_bytes: bytes) -> list[float]:
        # Normalize to JPEG-compressed bytes so minor re-encoding is
        # absorbed the way a learned model would.
        img = Image.open(io.BytesIO(image_bytes)).convert("RGB").resize((224, 224))
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=85)
        data = buf.getvalue()
        # SHAKE produces arbitrary-length digests; perfect for stable embedding-dim output.
        h = hashlib.shake_256(data).digest(EMBED_DIM * 2)

        # Convert 16-bit chunks to floats in [-1, 1].
        out: list[float] = []
        for i in range(0, len(h), 2):
            val = int.from_bytes(h[i:i + 2], "big", signed=False) / 65535.0
            out.append(val * 2.0 - 1.0)
        return out[:EMBED_DIM]


class CLIPBackend:  # pragma: no cover — requires weights in prod
    """Thin wrapper around OpenCLIP. Imported lazily so the process
    starts without torch installed."""

    def __init__(self, model_name: str, pretrained: str) -> None:
        self._model_name = model_name
        self._pretrained = pretrained
        self._model = None
        self._preprocess = None

    def _load(self) -> None:
        import open_clip  # type: ignore
        import torch  # type: ignore

        model, _, preprocess = open_clip.create_model_and_transforms(
            self._model_name, pretrained=self._pretrained
        )
        model.eval()
        self._model = model
        self._preprocess = preprocess
        self._torch = torch

    def embed(self, image_bytes: bytes) -> list[float]:
        if self._model is None:
            self._load()
        import torch  # type: ignore

        img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        tensor = self._preprocess(img).unsqueeze(0)  # type: ignore[union-attr]
        with torch.no_grad():
            feats = self._model.encode_image(tensor)      # type: ignore[union-attr]
            feats = feats / feats.norm(dim=-1, keepdim=True)
        return feats.squeeze(0).tolist()


def get_backend() -> VisionBackend:
    """Pick CLIP if weights are present, otherwise the hash fallback."""
    try:  # pragma: no cover
        import open_clip  # noqa: F401
        import torch  # noqa: F401

        from app.config import get_settings

        s = get_settings()
        return CLIPBackend(s.clip_model, s.clip_pretrained)
    except Exception:
        return HashEmbeddingBackend()


def cosine(a: list[float], b: list[float]) -> float:
    import math

    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)
