"""Model requests for batch classification, first built like the thesis scripts.

Improved since then for daily use: white behind transparent pictures, pictures turned as the camera
stored them, up to 10 instead of 4 PDF pages for OpenAI-compatible models, temperature 0 also for
Claude, all text parts of an answer, and a note when a file was shortened or an answer cut off.

The thesis results were produced by three batch scripts and their connector
(``docs/batch_classification_spec.md``).  This module sends the same requests:
same endpoints, headers, attachment encoding and order, generation settings,
retries and error strings.  It deliberately does not use the workbench's
streaming or structured output, so a batch run here is comparable with the
thesis runs.
"""

from __future__ import annotations

import base64
import io
import json
import logging
import mimetypes
import os
import re
import time
import uuid
from pathlib import Path
from typing import Any

import requests

import farm_models
from llm_connector_with_prompt_caching import (closed_by_idle_proxy, farm_base_url, local_proxy_hint, openai_http_client,
                                               requests_proxies, switch_to_local_proxy)
from request_runtime import proxy_idle_text

IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".bmp", ".webp")
MIME_MAP = {".pdf": "application/pdf", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}
HTTP_TIMEOUT_SECONDS = 300
MAX_ATTEMPTS = 4
OPENAI_ATTEMPTS = 3
RETRYABLE_STATUS = {429, 500, 502, 503, 504}
IMAGE_MAX_SIDE = 2048
IMAGE_JPEG_QUALITY = 85
CLAUDE_RAW_PDF_LIMIT_MB = 4.0
CLAUDE_TRIMMED_PDF_BASE64_LIMIT = int(5.5 * 1024 * 1024)
CLAUDE_TRIMMED_PDF_MAX_PAGES = 100  # as many as fit into the size above; was 10
OPENAI_PDF_PAGES = (10, 4)  # PDF pages sent as pictures; the second number when the first is refused
OPENAI_MAX_IMAGES = 50  # Azure OpenAI: pictures per request (GPT-4o, GPT-4.1)
RENDER_DPI = 150
RENDER_JPEG_QUALITY = 85
# Smaller pictures, used only after a request was refused as too large.
COMPACT_MAX_SIDE, COMPACT_DPI, COMPACT_JPEG_QUALITY = 1536, 110, 70
# Above this a closed connection means "too large", not "no network".  The Farm took about 10 MB
# in the user's own tests (2026-12-22, not documented), so the line is well below that.
LARGE_REQUEST_BYTES = 5 * 1024 * 1024
CLAUDE_MAX_TOKENS_CAP = 32000
CLAUDE_FIXED_TEMPERATURE = (4, 7)  # from this version on Claude refuses every temperature but its default 1
NO_TEMPERATURE: set[str] = set()  # models that refused a temperature since the program was started
OPENAI_REASONING_PREFIXES = ("gpt-5", "gpt-6", "o1", "o3", "deepseek-r1")
OPENAI_API_VERSION = "2024-08-01-preview"


def detect_family(model_name: str) -> str:
    """gemini, claude or openai, from farm_models.json or the model name."""
    try:
        return farm_models.resolve(model_name).family
    except ValueError:
        raise ValueError(
            f"Cannot determine model family from '{model_name}'. "
            "Supported prefixes: gemini-, claude-, gpt-, o1-, o3-, llama-, glm-, deepseek-, qwen-, *-maas "
            "(or an entry in farm_models.json)") from None


def _proxies() -> dict[str, str] | None:
    """Same proxy choice as the chat: WORKBENCH_PROXY (or direct), local Px, else the environment."""
    return requests_proxies()


def _fitz() -> Any:
    try:
        import fitz  # type: ignore[import-not-found]
    except ImportError:
        return None
    return fitz


CLOSED_WHILE_SENDING = ("Connection aborted", "ConnectionResetError", "ConnectionAbortedError", "BrokenPipeError",
                        "RemoteDisconnected", "RemoteProtocolError", "WriteError", "ReadError", "EOF occurred")


def closed_while_sending(exc: BaseException) -> bool:
    """The connection stood and was closed: some proxies do that instead of answering 413."""
    current: BaseException | None = exc
    for _ in range(6):
        if current is None:
            break
        if any(sign in f"{current!r} {current}" for sign in CLOSED_WHILE_SENDING):
            return True
        current = current.__cause__ or current.__context__
    return False


def openai_retry_wait(exc: BaseException, attempt: int) -> float | None:
    """Seconds to wait before sending again, or None.  Same cases and number as the OpenAI SDK, which
    did this itself before; here a connection closed by the local proxy can be told apart first."""
    status = getattr(exc, "status_code", None)
    passing = type(exc).__name__ in ("APIConnectionError", "APITimeoutError") or (
        isinstance(status, int) and (status in (408, 409, 429) or status >= 500))
    if not passing or attempt >= OPENAI_ATTEMPTS:
        return None
    try:
        asked = float(getattr(exc, "response").headers.get("retry-after", ""))
    except (AttributeError, TypeError, ValueError):
        asked = 0.0
    return asked if 0 < asked <= 60 else float(2 ** (attempt - 1))


def too_large_text(size: int, reason: str) -> str:
    return f"HTTP error 413: request of {size / 1024 / 1024:.1f} MB {reason}"


def takes_temperature(model: str) -> bool:
    """False when no temperature is sent: the model refuses it (or did so in this program run)."""
    name = model.strip().lower()
    if name in NO_TEMPERATURE or name.startswith(OPENAI_REASONING_PREFIXES):
        return False
    # claude-haiku-5-5, claude-opus-4-7, claude-sonnet-4-20250514 (a date, no minor version), claude-3-5-sonnet
    version = re.match(r"claude-(?:[a-z]+-)?(\d{1,2})(?:-(\d{1,2}))?(?!\d)", name)
    return not version or (int(version[1]), int(version[2] or 0)) < CLAUDE_FIXED_TEMPERATURE


class BatchConnector:
    """One connector per row, like the thesis scripts (separate usage and image cache)."""

    # Per address: the smallest request it refused as too large (HTTP 413) since the program started.
    refused_sizes: dict[str, int] = {}

    def __init__(self, model_name: str, api_key: str, session_id: str | None = None,
                 base_url: str | None = None):
        self.model_name = model_name
        self.api_key = api_key
        self.session_id = session_id
        self.base_url = (base_url or farm_base_url()).rstrip("/")
        self.family = detect_family(model_name)
        self.farm = farm_models.resolve(model_name)
        self.last_usage: dict[str, Any] | None = None
        self._optimized_cache: dict[str, tuple[bytes, str]] = {}
        self.shortened: dict[str, tuple[int, int]] = {}  # file -> (pages sent, pages) in the last request
        self.cut_off = False  # the last answer ended at the output limit
        self._refused = self._refused_size = False
        self.compact = False  # smaller pictures from now on, see use_smaller_pictures
        self.temperature_left_out = False  # of the last request: the model used its own default

    # -- public -----------------------------------------------------------
    def ask_about_files(self, file_paths: list[str], question: str, system_prompt: str | None = None,
                        generation_config: dict[str, Any] | None = None) -> str:
        self.last_usage = None
        self.shortened, self.cut_off = {}, False
        if self.family == "gemini":
            return self._call_gemini(file_paths, question, system_prompt, generation_config)
        if self.family == "claude":
            return self._call_claude(file_paths, question, system_prompt, generation_config)
        return self._call_openai(file_paths, question, system_prompt, generation_config)

    def get_last_token_usage(self) -> dict[str, Any] | None:
        return self.last_usage

    def use_smaller_pictures(self) -> None:
        """After a request was refused as too large: send all pictures of this BG smaller."""
        self.compact = True
        self._optimized_cache.clear()

    # -- attachments --------------------------------------------------------
    def _read_and_optimize_file(self, file_path: str) -> tuple[bytes, str]:
        """Images: RGB, longest side at most 2048 px, always JPEG quality 85."""
        if file_path in self._optimized_cache:
            return self._optimized_cache[file_path]
        try:
            from PIL import Image, ImageOps
            Image.MAX_IMAGE_PIXELS = 300_000_000
            with Image.open(file_path) as opened:
                img = ImageOps.exif_transpose(opened)
                if img.mode in ("RGBA", "LA", "PA") or "transparency" in img.info:
                    img = img.convert("RGBA")  # a plain conversion makes the background black
                    img = Image.alpha_composite(Image.new("RGBA", img.size, "white"), img)
                img = img.convert("RGB")
            side = COMPACT_MAX_SIDE if self.compact else IMAGE_MAX_SIDE
            if img.width > side or img.height > side:
                img.thumbnail((side, side), Image.Resampling.LANCZOS)
            buffer = io.BytesIO()
            img.save(buffer, format="JPEG", quality=COMPACT_JPEG_QUALITY if self.compact else IMAGE_JPEG_QUALITY)
            result = (buffer.getvalue(), "image/jpeg")
            logging.info("Image %s: %.0f KB -> %.0f KB", Path(file_path).name,
                         os.path.getsize(file_path) / 1024, len(result[0]) / 1024)
        except Exception as exc:
            logging.warning("Image %s could not be optimised (%s); sending it unchanged", file_path, exc)
            suffix = Path(file_path).suffix.lower()
            mime = MIME_MAP.get(suffix) or mimetypes.guess_type(file_path)[0] or "application/octet-stream"
            result = (Path(file_path).read_bytes(), mime)
        self._optimized_cache[file_path] = result
        return result

    @staticmethod
    def _usable(file_path: str) -> bool:
        return os.path.isfile(file_path) and os.path.getsize(file_path) > 0

    @staticmethod
    def _is_image(file_path: str) -> bool:
        return Path(file_path).suffix.lower() in IMAGE_EXTENSIONS

    def _file_to_gemini_part(self, file_path: str) -> dict[str, Any] | None:
        if not self._usable(file_path):
            return None
        if self._is_image(file_path):
            data, mime = self._read_and_optimize_file(file_path)
        else:
            data = Path(file_path).read_bytes()
            mime = MIME_MAP.get(Path(file_path).suffix.lower()) or mimetypes.guess_type(file_path)[0] \
                or "application/octet-stream"
        return {"inlineData": {"mimeType": mime, "data": base64.b64encode(data).decode("utf-8")}}

    def _render_page_jpeg(self, fitz: Any, document: Any, page_index: int) -> bytes:
        page = document[page_index]
        scale = min((COMPACT_DPI if self.compact else RENDER_DPI) / 72, 4096 / max(page.rect.width, page.rect.height))
        pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale))
        return pix.tobytes("jpeg", jpg_quality=COMPACT_JPEG_QUALITY if self.compact else RENDER_JPEG_QUALITY)

    def _file_to_claude_block(self, file_path: str) -> dict[str, Any] | None:
        if not self._usable(file_path):
            return None
        if self._is_image(file_path):
            data, mime = self._read_and_optimize_file(file_path)
            return {"type": "image", "source": {"type": "base64", "media_type": mime,
                                                 "data": base64.b64encode(data).decode("utf-8")}}
        raw = Path(file_path).read_bytes()
        document = {"type": "document", "source": {"type": "base64", "media_type": "application/pdf",
                                                    "data": base64.b64encode(raw).decode("utf-8")}}
        if len(raw) / (1024 * 1024) < CLAUDE_RAW_PDF_LIMIT_MB:
            return document
        fitz = _fitz()
        if fitz is None:
            return document
        try:
            with fitz.open(file_path) as source, fitz.open() as out:
                for index in range(len(source)):
                    if out.page_count >= CLAUDE_TRIMMED_PDF_MAX_PAGES:
                        break
                    out.insert_pdf(source, from_page=index, to_page=index)
                    if len(base64.b64encode(out.tobytes())) > CLAUDE_TRIMMED_PDF_BASE64_LIMIT:
                        if out.page_count > 1:
                            out.delete_page(-1)
                            break
                        jpeg = self._render_page_jpeg(fitz, source, 0)
                        logging.info("Claude: first page of %s alone is too large; sent as image", file_path)
                        self.shortened[file_path] = (1, len(source))
                        return {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",
                                                             "data": base64.b64encode(jpeg).decode("utf-8")}}
                trimmed = out.tobytes()
                if out.page_count < len(source):
                    self.shortened[file_path] = (out.page_count, len(source))
                logging.info("Claude: %s trimmed to %d pages", Path(file_path).name, out.page_count)
            return {"type": "document", "source": {"type": "base64", "media_type": "application/pdf",
                                                    "data": base64.b64encode(trimmed).decode("utf-8")}}
        except Exception as exc:
            logging.warning("Claude PDF trimming failed for %s (%s); sending it unchanged", file_path, exc)
            return document

    def _file_to_openai_images(self, file_path: str, max_pages: int = OPENAI_PDF_PAGES[0]) -> list[str]:
        """JPEG base64 strings: an image file, or the first pages of a PDF at 150 DPI."""
        if not self._usable(file_path):
            return []
        if self._is_image(file_path):
            data, _ = self._read_and_optimize_file(file_path)
            return [base64.b64encode(data).decode("utf-8")]
        if Path(file_path).suffix.lower() != ".pdf":
            return []
        fitz = _fitz()
        if fitz is None:
            logging.warning("PyMuPDF is missing; %s is not sent to %s", file_path, self.model_name)
            return []
        images = []
        with fitz.open(file_path) as document:
            for index in range(len(document)):
                if index >= max_pages:
                    self.shortened[file_path] = (max_pages, len(document))
                    break
                images.append(base64.b64encode(self._render_page_jpeg(fitz, document, index)).decode("utf-8"))
        return images

    # -- families -----------------------------------------------------------
    def _common_headers(self) -> dict[str, str]:
        return {"X-SESSION-ID": str(self.session_id)} if self.session_id else {}

    def _call_gemini(self, file_paths, user_prompt, system_prompt, generation_config) -> str:
        url = f"{self.base_url}/google/v1/publishers/google/models/{self.farm.path_id}:generateContent"
        headers = self._common_headers()
        headers.update({"genaiplatform-farm-subscription-key": self.api_key, "Content-Type": "application/json"})
        parts = [part for part in (self._file_to_gemini_part(path) for path in file_paths) if part]
        parts.append({"text": user_prompt})
        payload: dict[str, Any] = {"contents": [{"role": "user", "parts": parts}]}
        if system_prompt:
            payload["system_instruction"] = {"parts": [{"text": system_prompt}]}
        if generation_config:
            payload["generationConfig"] = generation_config
        return self._http_post(url, headers, payload, self._extract_gemini_text)

    def _call_claude(self, file_paths, user_prompt, system_prompt, generation_config) -> str:
        url = f"{self.base_url}/google/v1/publishers/anthropic/models/{self.farm.path_id}:rawPredict"
        headers = self._common_headers()
        current_session = self.session_id
        if not current_session or current_session == "None":
            current_session = f"caching_session_{uuid.uuid4().hex[:12]}"
            self.session_id = current_session
        headers.update({"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json",
                        "X-Session-ID": str(current_session)})
        max_tokens = 8192
        temperature = None
        if generation_config:
            max_tokens = min(int(generation_config.get("maxOutputTokens", 8192)), CLAUDE_MAX_TOKENS_CAP)
            temperature = generation_config.get("temperature")
        content = [block for block in (self._file_to_claude_block(path) for path in file_paths) if block]
        content.append({"type": "text", "text": user_prompt})
        payload: dict[str, Any] = {"anthropic_version": "vertex-2023-10-16", "max_tokens": max_tokens,
                                   "messages": [{"role": "user", "content": content}]}
        if system_prompt:
            payload["system"] = [{"type": "text", "text": system_prompt, "cache_control": {"type": "ephemeral"}}]
        no_temperature = not takes_temperature(self.model_name)
        self.temperature_left_out = temperature is not None and no_temperature
        if temperature is not None and not no_temperature:
            try:
                temp_val = float(temperature)
            except (TypeError, ValueError):
                temp_val = 0.0
            payload["temperature"] = min(temp_val, 1.0)  # also 0: without it Claude uses 1, its maximum
        reply = self._http_post(url, headers, payload, self._extract_claude_text)
        if "temperature" in payload and reply.startswith("HTTP error 400") and "temperature" in reply.casefold():
            self._refuses_temperature()
            del payload["temperature"]
            reply = self._http_post(url, headers, payload, self._extract_claude_text)
        return reply

    def _refuses_temperature(self) -> None:
        name = self.model_name.lower()
        if name not in NO_TEMPERATURE:
            logging.info("%s has a fixed temperature: sent again without one, and left out from now on. "
                         "This is not an error.", self.model_name)
        NO_TEMPERATURE.add(name)
        self.temperature_left_out = True

    def _call_openai(self, file_paths, user_prompt, system_prompt, generation_config) -> str:
        answer = ""
        pages = [self._pdf_pages(path) for path in file_paths]
        pictures = sum(1 for path in file_paths if self._is_image(path))
        most = OPENAI_PDF_PAGES[0]  # fewer pages of every PDF when there are many, so no PDF is left out
        while most > 1 and pictures + sum(min(count, most) for count in pages) > OPENAI_MAX_IMAGES:
            most -= 1
        for max_pages in dict.fromkeys((most, min(most, OPENAI_PDF_PAGES[-1]))):
            self.shortened = {}
            answer = self._openai_request(file_paths, user_prompt, system_prompt, generation_config, max_pages)
            if self._refused_size and not self.compact:  # first smaller pictures, then fewer pages
                self.use_smaller_pictures()
                answer = self._openai_request(file_paths, user_prompt, system_prompt, generation_config, max_pages)
            # Models differ in the pictures they take: refused with many pages, try the few.
            fewer = max(pages, default=0) > OPENAI_PDF_PAGES[-1]
            if not (fewer and self._refused):
                break
            logging.warning("%s refused the request with up to %d pages per PDF", self.model_name, max_pages)
        return answer

    @staticmethod
    def _pdf_pages(path: str) -> int:
        fitz = _fitz()
        if fitz is None or Path(path).suffix.lower() != ".pdf":
            return 0
        with fitz.open(path) as document:
            return len(document)

    def _openai_request(self, file_paths, user_prompt, system_prompt, generation_config, max_pages: int) -> str:
        self._refused = self._refused_size = False
        try:
            from openai import OpenAI
        except ImportError:
            return "Error: 'openai' package not installed - run: pip install openai"
        name = self.model_name.lower()
        # Same routing as the chat (farm_models.json); the thesis scripts sent glm to the Vertex
        # openapi endpoint, which the Farm no longer offers for GLM.
        base_url = self.farm.openai_base_url(self.base_url)
        headers = self._common_headers()
        headers["genaiplatform-farm-subscription-key"] = self.api_key
        config = generation_config or {}
        reasoning = name.startswith(OPENAI_REASONING_PREFIXES)
        max_tokens = int(config.get("maxOutputTokens", 4096))
        temperature = config.get("temperature")
        content: list[dict[str, Any]] = [{"type": "text", "text": user_prompt}]
        for path in file_paths:
            for image in self._file_to_openai_images(path, max_pages):
                content.append({"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image}"}})
        messages: list[dict[str, Any]] = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": content})
        kwargs: dict[str, Any] = {"model": self.farm.request_model, "messages": messages,
                                  "timeout": HTTP_TIMEOUT_SECONDS,
                                  "extra_query": {"api-version": OPENAI_API_VERSION} if self.farm.wants_api_version else {}}
        kwargs["max_completion_tokens" if reasoning else "max_tokens"] = max_tokens
        self.temperature_left_out = temperature is not None and not takes_temperature(name)
        if temperature is not None and not self.temperature_left_out:
            kwargs["temperature"] = temperature
        attempt = 1
        while True:  # again after switching to the local Px proxy, without the temperature, or after a passing error
            extra: dict[str, Any] = {}
            http_client = openai_http_client()
            if http_client is not None:  # this program picks the proxy (or none); else the SDK default
                extra["http_client"] = http_client
            client = OpenAI(api_key="dummy-key", base_url=base_url, default_headers=headers, max_retries=0, **extra)
            started = time.monotonic()
            try:
                result = client.chat.completions.create(**kwargs)
                usage = getattr(result, "usage", None)
                if usage is not None:
                    usage_dict = usage.model_dump() if hasattr(usage, "model_dump") else dict(usage)
                    prompt_details = usage_dict.get("prompt_tokens_details") or {}
                    completion_details = usage_dict.get("completion_tokens_details") or {}
                    self.last_usage = {
                        "provider": "openai_compatible",
                        "input_tokens": usage_dict.get("prompt_tokens", 0),
                        "output_tokens": usage_dict.get("completion_tokens", 0),
                        "cached_tokens": prompt_details.get("cached_tokens") or 0,
                        "reasoning_tokens": completion_details.get("reasoning_tokens") or 0,
                        "total_tokens": usage_dict.get("total_tokens", 0),
                        "raw_usage": usage_dict,
                    }
                self.cut_off = getattr(result.choices[0], "finish_reason", "") == "length"
                return (result.choices[0].message.content or "").strip()
            except Exception as exc:
                if switch_to_local_proxy(exc):
                    continue
                if "temperature" in kwargs and getattr(exc, "status_code", None) == 400 and "temperature" in str(exc).casefold():
                    self._refuses_temperature()
                    del kwargs["temperature"]
                    continue
                self._refused = getattr(exc, "status_code", None) in (400, 413, 422)
                self._refused_size = getattr(exc, "status_code", None) == 413
                size = sum(len(item["image_url"]["url"]) for item in content if "image_url" in item)
                if type(exc).__name__ == "APIConnectionError" and size > LARGE_REQUEST_BYTES and closed_while_sending(exc):
                    self._refused = self._refused_size = True
                    return too_large_text(size, "refused: the connection was closed while sending")
                silence = time.monotonic() - started
                if closed_by_idle_proxy(exc, silence):  # the same request would be cut (and may be billed) again
                    logging.error("%s: the local proxy closed the connection after %.0f s without data", self.model_name, silence)
                    return proxy_idle_text(silence)
                wait = openai_retry_wait(exc, attempt)
                if wait is not None:
                    logging.warning("%s: %s (attempt %d/%d); retrying in %.0f s", self.model_name,
                                    type(exc).__name__, attempt, OPENAI_ATTEMPTS, wait)
                    time.sleep(wait)
                    attempt += 1
                    continue
                logging.error("%s failed: %s", self.model_name, exc)
                return f"Error: {exc}"
            finally:
                client.close()

    # -- HTTP ---------------------------------------------------------------
    def _http_post(self, url: str, headers: dict[str, str], payload: dict[str, Any], extractor) -> str:
        body = json.dumps(payload).encode("utf-8")
        size = len(body)
        if size >= self.refused_sizes.get(url, size + 1):  # do not upload again what was refused before
            return too_large_text(size, "not sent: a smaller one was refused as too large")
        attempt = 1
        while attempt <= MAX_ATTEMPTS:
            started = time.monotonic()
            try:
                response = requests.post(url, headers=headers, data=body, timeout=HTTP_TIMEOUT_SECONDS,
                                         proxies=_proxies())
            except (requests.exceptions.ConnectionError, requests.exceptions.Timeout) as exc:
                if switch_to_local_proxy(exc):
                    continue  # same attempt again, now through Px
                if (attempt > 1 and size > LARGE_REQUEST_BYTES and closed_while_sending(exc)
                        and not isinstance(exc, requests.exceptions.Timeout)):
                    logging.warning("%s: connection closed twice with %.1f MB; trying fewer pages", self.model_name,
                                    size / 1024 / 1024)
                    return too_large_text(size, "refused: the connection was closed while sending")
                silence = time.monotonic() - started
                if size <= LARGE_REQUEST_BYTES and closed_by_idle_proxy(exc, silence):
                    logging.error("%s: the local proxy closed the connection after %.0f s without data", self.model_name, silence)
                    return proxy_idle_text(silence)  # the same request would be cut (and may be billed) again
                if attempt < MAX_ATTEMPTS:
                    logging.warning("%s: %s (attempt %d/%d); retrying in %d s", self.model_name,
                                    type(exc).__name__, attempt, MAX_ATTEMPTS, 2 ** attempt)
                    time.sleep(2 ** attempt)
                    attempt += 1
                    continue
                local_proxy_hint(f"No connection ({type(exc).__name__})")
                return f"Error after {MAX_ATTEMPTS} attempts: {exc}"
            except Exception as exc:
                return f"Error: {exc}"
            if response.status_code == 407 and switch_to_local_proxy(RuntimeError("HTTP 407")):
                continue
            if response.ok:
                try:
                    reply = response.json()
                except ValueError as exc:
                    return f"Error: {exc}"
                return extractor(reply)
            if response.status_code in RETRYABLE_STATUS and attempt < MAX_ATTEMPTS:
                logging.warning("%s: HTTP %d (attempt %d/%d); retrying in %d s", self.model_name,
                                response.status_code, attempt, MAX_ATTEMPTS, 2 ** attempt)
                time.sleep(2 ** attempt)
                attempt += 1
                continue
            if response.status_code == 413:
                self.refused_sizes[url] = min(size, self.refused_sizes.get(url, size))
            if response.status_code in (502, 504):
                local_proxy_hint(f"HTTP {response.status_code}")
            try:
                error_details = response.json()
                return f"HTTP error {response.status_code}: {json.dumps(error_details, ensure_ascii=False)}"
            except ValueError:
                text = response.text
                return f"HTTP error {response.status_code}: {text}" if text else f"HTTP error {response.status_code}"
        return f"Error after {MAX_ATTEMPTS} attempts"

    def _extract_gemini_text(self, rj: dict[str, Any]) -> str:
        usage = rj.get("usageMetadata")
        if isinstance(usage, dict):
            self.last_usage = {
                "provider": "gemini",
                "input_tokens": usage.get("promptTokenCount", 0),
                "output_tokens": usage.get("candidatesTokenCount", 0),
                "cached_tokens": usage.get("cachedContentTokenCount", 0),
                "thoughts_tokens": usage.get("thoughtsTokenCount", 0),
                "total_tokens": usage.get("totalTokenCount", 0),
                "raw_usage": usage,
            }
        candidates = rj.get("candidates") or [{}]
        self.cut_off = candidates[0].get("finishReason") == "MAX_TOKENS"
        texts = [part["text"] for part in (candidates[0].get("content") or {}).get("parts", []) or []
                 if isinstance(part, dict) and isinstance(part.get("text"), str) and not part.get("thought")]
        if texts:  # a long answer can arrive in several parts
            return "".join(texts)
        reason = (rj.get("candidates") or [{}])[0].get("finishReason", "unknown")
        return f"(no text content, finishReason={reason})"

    def _extract_claude_text(self, rj: dict[str, Any]) -> str:
        usage = rj.get("usage")
        if isinstance(usage, dict):
            input_t = usage.get("input_tokens", usage.get("prompt_tokens", 0)) or 0
            output_t = usage.get("output_tokens", usage.get("completion_tokens", 0)) or 0
            cache_write = usage.get("cache_creation_input_tokens", 0) or 0
            cache_read = usage.get("cache_read_input_tokens", 0) or 0
            self.last_usage = {
                "provider": "claude",
                "input_tokens": input_t,
                "output_tokens": output_t,
                "cache_creation_input_tokens": cache_write,
                "cached_tokens": cache_read,
                "total_tokens": usage.get("total_tokens", input_t + output_t + cache_write + cache_read),
                "raw_usage": usage,
            }
            logging.info("Claude cache: Input Tokens %s | Output Tokens %s | New Write %s | Cache Hit %s",
                         input_t, output_t, cache_write, cache_read)
        self.cut_off = rj.get("stop_reason") == "max_tokens"
        texts = [block["text"] for block in rj.get("content", []) or []
                 if isinstance(block, dict) and isinstance(block.get("text"), str)]
        if texts:
            return "".join(texts)
        return "(no text content)"
