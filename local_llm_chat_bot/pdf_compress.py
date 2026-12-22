"""Smaller copies of large PDFs, so that more pages fit into one model request.

1. Large pictures inside the PDF are reduced to 150 dpi JPEG; text and lines stay as they are.
2. A page that is still heavy (large scans, CAD drawings with very many lines) becomes one
   picture of at most 3072 px, the size to which the models reduce pages themselves.  Its text
   is kept invisibly, so it can still be read as text.

Runs as its own process (``python pdf_compress.py in.pdf out.pdf``): PDF work on many pages would
otherwise stop the page of the program for seconds.
"""
from __future__ import annotations

import io
import logging
import os
import subprocess
import sys
from pathlib import Path

IMAGE_DPI, IMAGE_QUALITY = 150, 75
PICTURE_FROM_BYTES = 60_000
HEAVY_PAGE_BYTES = 400_000
PAGE_DPI, PAGE_MAX_SIDE = 170, 3072
TIMEOUT_SECONDS = 300


def _reduce_pictures(document) -> None:  # type: ignore[no-untyped-def]
    """Every large picture inside the PDF once, for the largest place where it is shown."""
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = 300_000_000
    places: dict[int, tuple[int, float]] = {}  # picture -> (page, inches of its longer side)
    for index in range(len(document)):
        for xref, smask, *_rest in document[index].get_images(full=True):
            if smask:  # partly transparent: left as it is
                continue
            for rect in document[index].get_image_rects(xref):
                inches = max(rect.width, rect.height) / 72
                if inches > places.get(xref, (0, 0.0))[1]:
                    places[xref] = (index, inches)
    for xref, (index, inches) in places.items():
        try:
            old = document.extract_image(xref)["image"]
            if len(old) < PICTURE_FROM_BYTES:
                continue
            with Image.open(io.BytesIO(old)) as opened:
                side = max(1, min(PAGE_MAX_SIDE, round(inches * IMAGE_DPI)))
                opened.draft("RGB", (side, side))  # JPEG: decode at a smaller size, much faster
                picture = opened.convert("RGB")
            picture.thumbnail((side, side), Image.Resampling.LANCZOS)
            buffer = io.BytesIO()
            picture.save(buffer, "JPEG", quality=IMAGE_QUALITY)
            if buffer.tell() < len(old) * 0.8:
                document[index].replace_image(xref, stream=buffer.getvalue())
        except Exception as exc:  # an unusual picture stays; heavy pages are handled below
            print(f"picture {xref} not reduced: {exc}", file=sys.stderr)


def _page_picture(page) -> bytes:  # type: ignore[no-untyped-def]
    import fitz
    scale = min(PAGE_DPI / 72, PAGE_MAX_SIDE / max(page.rect.width, page.rect.height))
    return page.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False).tobytes("jpeg", jpg_quality=IMAGE_QUALITY)


def _keep_text(source, target) -> None:  # type: ignore[no-untyped-def]
    """The words of the page, invisible, at their places."""
    for x0, y0, _x1, y1, word, *_rest in source.get_text("words"):
        try:
            target.insert_text((x0, y1), word + " ", fontsize=max(1.0, (y1 - y0) * 0.8), render_mode=3)
        except Exception:  # one odd word is not worth the page
            continue


def compress(source: str, target: str) -> None:
    """Write a smaller copy with the same pages; raises when the PDF cannot be read."""
    import fitz
    with fitz.open(source) as document:
        _reduce_pictures(document)
        plain = document.tobytes(garbage=4, deflate=True)
        with fitz.open() as out:
            replaced = False
            for index in range(len(document)):
                page = document[index]
                with fitz.open() as single:
                    single.insert_pdf(document, from_page=index, to_page=index)
                    size = len(single.tobytes(garbage=3, deflate=True))
                picture = _page_picture(page) if size > HEAVY_PAGE_BYTES else b""
                if picture and len(picture) < size * 0.8:
                    new = out.new_page(width=page.rect.width, height=page.rect.height)
                    new.insert_image(new.rect, stream=picture)
                    _keep_text(page, new)
                    replaced = True
                else:
                    out.insert_pdf(document, from_page=index, to_page=index)
            # Pages can share one picture (a background): then page pictures would add up to more.
            pages = out.tobytes(garbage=4, deflate=True) if replaced else plain
        Path(target).write_bytes(min(plain, pages, key=len))


def smaller_copy(source: str, target: str) -> bool:
    """True when target is a clearly smaller copy; the original is to be used otherwise."""
    try:
        done = subprocess.run([sys.executable, str(Path(__file__).resolve()), source, target], capture_output=True,
                              text=True, errors="replace", timeout=TIMEOUT_SECONDS, stdin=subprocess.DEVNULL,
                              creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except (OSError, subprocess.SubprocessError) as exc:
        logging.warning("%s could not be compressed: %s", Path(source).name, exc)
        return False
    if done.returncode or not os.path.isfile(target):
        logging.warning("%s could not be compressed: %s", Path(source).name, done.stderr.strip()[-300:])
        return False
    return os.path.getsize(target) < os.path.getsize(source) * 0.9


if __name__ == "__main__":
    compress(sys.argv[1], sys.argv[2])
