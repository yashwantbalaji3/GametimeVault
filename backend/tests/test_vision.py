from app.services.vision import HashEmbeddingBackend, EMBED_DIM, cosine
from PIL import Image
import io


def _image_bytes(color=(200, 30, 30)) -> bytes:
    img = Image.new("RGB", (400, 560), color)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=85)
    return buf.getvalue()


def test_hash_embedding_is_deterministic_and_sized():
    b = HashEmbeddingBackend()
    v1 = b.embed(_image_bytes())
    v2 = b.embed(_image_bytes())
    assert len(v1) == EMBED_DIM
    assert v1 == v2


def test_hash_embedding_changes_with_image():
    b = HashEmbeddingBackend()
    v_red = b.embed(_image_bytes((200, 30, 30)))
    v_blue = b.embed(_image_bytes((30, 30, 200)))
    # Cosine between two random-ish hash vectors should NOT be 1.
    assert cosine(v_red, v_blue) < 0.999
