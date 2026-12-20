"""Put a portable Tesseract OCR (German + English) into a folder, for the downloadable package.

Used by the packaging workflow: ``python tools/fetch_tesseract.py <package>/ocr``.
Nothing is installed: the program finds ``ocr/tesseract.exe`` next to itself.

Sources (pinned by SHA-256):
- the Tesseract 5.5.3 Windows installer of the Tesseract project (UB Mannheim build),
  unpacked with 7-Zip; only tesseract.exe and the DLLs it loads are kept (no
  training tools);
- deu and eng from tesseract-ocr/tessdata_best.
Tesseract and the language data are Apache-2.0 licensed; LICENSE_tesseract.txt is copied.
"""
from __future__ import annotations

import hashlib
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

INSTALLER = ("https://github.com/tesseract-ocr/tesseract/releases/download/5.5.3/"
             "tesseract-ocr-w64-setup-5.5.3.20260724.exe",
             "bee9e3434bd94fd65387d9be28cd467a41f61b1275383b55b0f59a1331270ae4")
LANGUAGES = {
    "deu": ("https://raw.githubusercontent.com/tesseract-ocr/tessdata_best/main/deu.traineddata",
            "8407331d6aa0229dc927685c01a7938fc5a641d1a9524f74838cdac599f0d06e"),
    "eng": ("https://raw.githubusercontent.com/tesseract-ocr/tessdata_best/main/eng.traineddata",
            "8280aed0782fe27257a68ea10fe7ef324ca0f8d85bd2fd145d1c2b560bcb66ba"),
}
# tesseract.exe and every DLL it loads (found once with objdump -p, recursively).
RUNTIME = """libLerc.dll libarchive-13.dll libb2-1.dll libbrotlicommon.dll libbrotlidec.dll libbz2-1.dll
libcurl-4.dll libdeflate.dll libexpat-1.dll libgcc_s_seh-1.dll libgif-7.dll libiconv-2.dll libidn2-0.dll
libintl-8.dll libjbig-0.dll libjpeg-8.dll libleptonica-6.dll liblz4.dll liblzma-5.dll libopenjp2-7.dll
libpng16-16.dll libpsl-5.dll libsharpyuv-0.dll libssh2-1.dll libstdc++-6.dll libtesseract-5.dll
libtiff-6.dll libunistring-5.dll libwebp-7.dll libwebpmux-3.dll libwinpthread-1.dll libzstd.dll
tesseract.exe zlib1.dll""".split()

README = """OCR for the Bosch Assembly Assistant: Tesseract 5.5.3 (portable, nothing to install)
with German (deu) and English (eng) from tessdata_best. The program uses this folder
by itself; delete the folder to switch OCR off. Licence: Apache-2.0 (LICENSE_tesseract.txt).
"""


def download(url: str, sha256: str, target: Path) -> Path:
    with urllib.request.urlopen(url, timeout=300) as response:
        data = response.read()
    digest = hashlib.sha256(data).hexdigest()
    if digest != sha256:
        raise SystemExit(f"{url}: SHA-256 {digest} is not the pinned {sha256}")
    target.write_bytes(data)
    return target


def main(out: Path) -> None:
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        setup = download(*INSTALLER, work / "setup.exe")
        unpacked = work / "x"
        subprocess.run(["7z", "x", "-y", f"-o{unpacked}", str(setup)], check=True, stdout=subprocess.DEVNULL)
        if out.exists():
            shutil.rmtree(out)
        (out / "tessdata").mkdir(parents=True)
        for name in RUNTIME:
            shutil.copy2(unpacked / name, out / name)
        for name in ("configs", "tessconfigs"):
            if (unpacked / "tessdata" / name).is_dir():
                shutil.copytree(unpacked / "tessdata" / name, out / "tessdata" / name)
        shutil.copy2(unpacked / "doc" / "LICENSE", out / "LICENSE_tesseract.txt")
        for language, (url, sha256) in LANGUAGES.items():
            download(url, sha256, out / "tessdata" / f"{language}.traineddata")
        (out / "README_OCR.txt").write_text(README, encoding="utf-8")
    size = sum(path.stat().st_size for path in out.rglob("*") if path.is_file())
    print(f"OCR bundle in {out}: {sum(1 for p in out.rglob('*') if p.is_file())} files, {size / 1e6:.1f} MB")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: fetch_tesseract.py <target folder>")
    main(Path(sys.argv[1]))
