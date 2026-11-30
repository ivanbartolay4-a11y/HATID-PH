"""Bake a master food photo into (small 256px, big 448px) JPEG data-URI decls.

Usage: from bake2 import bake
       small_decl, big_decl, ns_bytes, nb_bytes = bake(key, src_path, opt_path)
"""
import base64
import io
import os

from PIL import Image


def _enc(img, size, quality):
    out = img.copy()
    out.thumbnail((size, size), Image.LANCZOS)
    buf = io.BytesIO()
    out.save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
    return buf.getvalue()


def bake(key, src_path, opt_path, zoom=1.0, focus=None):
    """Return (small_decl, big_decl, small_bytes, big_bytes)."""
    src = Image.open(src_path).convert("RGB")
    big = _enc(src, 448, 84)
    small = _enc(src, 256, 80)

    os.makedirs(os.path.dirname(opt_path) or ".", exist_ok=True)
    with open(opt_path, "wb") as f:
        f.write(small)

    s_b64 = base64.b64encode(small).decode()
    b_b64 = base64.b64encode(big).decode()
    small_decl = '\n  %s: "data:image/jpeg;base64,%s",' % (key, s_b64)
    big_decl = '\n  %s: "data:image/jpeg;base64,%s",' % (key, b_b64)
    return small_decl, big_decl, len(small), len(big)
