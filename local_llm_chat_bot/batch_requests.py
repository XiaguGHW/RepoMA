"""Model requests for batch classification, identical to the thesis scripts.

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
import time
import uuid
from pathlib import Path
from typing import Any

import requests

from llm_connector_with_prompt_caching import farm_base_url, local_proxy, switch_to_local_proxy

IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".bmp", ".webp")
MIME_MAP = {".pdf": "application/pdf", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}
HTTP_TIMEOUT_SECONDS = 300
MAX_ATTEMPTS = 4
RETRYABLE_STATUS = {429, 500, 502, 503, 504}
IMAGE_MAX_SIDE = 2048
IMAGE_JPEG_QUALITY = 85
CLAUDE_RAW_PDF_LIMIT_MB = 4.0
CLAUDE_TRIMMED_PDF_BASE64_LIMIT = int(5.5 * 1024 * 1024)
CLAUDE_TRIMMED_PDF_MAX_PAGES = 10
OPENAI_PDF_PAGES = 4
RENDER_DPI = 150
CLAUDE_MAX_TOKENS_CAP = 32000
CLAUDE_THINKING_PREFIXES = ("claude-opus-4", "claude-sonnet-4", "claude-sonnet-5")
OPENAI_REASONING_PREFIXES = ("gpt-5", "o1", "o3", "deepseek-r1")
OPENAI_API_VERSION = "2024-08-01-preview"


def detect_family(model_name: str) -> str:
    name = model_name.lower()
    if name.startswith("gemini") or "gemini" in name:
        return "gemini"
    if name.startswith("claude") or "claude" in name:
        return "claude"
    if (name.startswith("gpt") or name.startswith("o1") or name.startswith("o3") or "openai-" in name
            or "llama" in name or "glm" in name or "deepseek" in name):
        return "openai"
    raise ValueError(
        f"Cannot determine model family from '{model_name}'. "
        "Supported prefixes: gemini-, claude-, gpt-, o1-, o3-, llama-, glm-, deepseek-")


def _proxies() -> dict[str, str] | None:
    """WORKBENCH_PROXY, or the local Px proxy after a 407; else the environment."""
    proxy = os.environ.get("WORKBENCH_PROXY", "").strip() or local_proxy()
    return {"http": proxy, "https": proxy} if proxy else None


def _fitz() -> Any:
    try:
        import fitz  # type: ignore[import-not-found]
    except ImportError:
        return None
    return fitz


class BatchConnector:
    """One connector per row, like the thesis scripts (separate usage and image cache)."""

    def __init__(self, model_name: str, api_key: str, session_id: str | None = None,
                 base_url: str | None = None):
        self.model_name = model_name
        self.api_key = api_key
        self.session_id = session_id
        self.base_url = (base_url or farm_base_url()).rstrip("/")
        self.family = detect_family(model_name)
        self.last_usage: dict[str, Any] | None = None
        self._optimized_cache: dict[str, tuple[bytes, str]] = {}

    # -- public -----------------------------------------------------------
    def ask_about_files(self, file_paths: list[str], question: str, system_prompt: str | None = None,
                        generation_config: dict[str, Any] | None = None) -> str:
        self.last_usage = None
        if self.family == "gemini":
            return self._call_gemini(file_paths, question, system_prompt, generation_config)
        if self.family == "claude":
            return self._call_claude(file_paths, question, system_prompt, generation_config)
        return self._call_openai(file_paths, question, system_prompt, generation_config)

    def get_last_token_usage(self) -> dict[str, Any] | None:
        return self.last_usage

    # -- attachments --------------------------------------------------------
    def _read_and_optimize_file(self, file_path: str) -> tuple[bytes, str]:
        """Images: RGB, longest side at most 2048 px, always JPEG quality 85."""
        if file_path in self._optimized_cache:
            return self._optimized_cache[file_path]
        try:
            from PIL import Image
            Image.MAX_IMAGE_PIXELS = 300_000_000
            with Image.open(file_path) as opened:
                img = opened.convert("RGB") if opened.mode != "RGB" else opened.copy()
            if img.width > IMAGE_MAX_SIDE or img.height > IMAGE_MAX_SIDE:
                img.thumbnail((IMAGE_MAX_SIDE, IMAGE_MAX_SIDE), Image.Resampling.LANCZOS)
            buffer = io.BytesIO()
            img.save(buffer, format="JPEG", quality=IMAGE_JPEG_QUALITY)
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

    @staticmethod
    def _render_page_jpeg(fitz: Any, document: Any, page_index: int) -> bytes:
        pix = document[page_index].get_pixmap(matrix=fitz.Matrix(RENDER_DPI / 72, RENDER_DPI / 72))
        return pix.tobytes("jpeg")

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
                        return {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",
                                                             "data": base64.b64encode(jpeg).decode("utf-8")}}
                trimmed = out.tobytes()
                logging.info("Claude: %s trimmed to %d pages", Path(file_path).name, out.page_count)
            return {"type": "document", "source": {"type": "base64", "media_type": "application/pdf",
                                                    "data": base64.b64encode(trimmed).decode("utf-8")}}
        except Exception as exc:
            logging.warning("Claude PDF trimming failed for %s (%s); sending it unchanged", file_path, exc)
            return document

    def _file_to_openai_images(self, file_path: str) -> list[str]:
        """JPEG base64 strings: an image file, or the first 4 pages of a PDF at 150 DPI."""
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
                if index >= OPENAI_PDF_PAGES:
                    break
                images.append(base64.b64encode(self._render_page_jpeg(fitz, document, index)).decode("utf-8"))
        return images

    # -- families -----------------------------------------------------------
    def _common_headers(self) -> dict[str, str]:
        return {"X-SESSION-ID": str(self.session_id)} if self.session_id else {}

    def _call_gemini(self, file_paths, user_prompt, system_prompt, generation_config) -> str:
        url = f"{self.base_url}/google/v1/publishers/google/models/{self.model_name}:generateContent"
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
        url = f"{self.base_url}/google/v1/publishers/anthropic/models/{self.model_name}:rawPredict"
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
        thinking_model = self.model_name.lower().startswith(CLAUDE_THINKING_PREFIXES)
        if temperature is not None and not thinking_model:
            try:
                temp_val = float(temperature)
            except (TypeError, ValueError):
                temp_val = 0.0
            if temp_val > 0.0:
                payload["temperature"] = temp_val
        return self._http_post(url, headers, payload, self._extract_claude_text)

    def _call_openai(self, file_paths, user_prompt, system_prompt, generation_config) -> str:
        try:
            from openai import OpenAI
        except ImportError:
            return "Error: 'openai' package not installed - run: pip install openai"
        name = self.model_name.lower()
        if "glm" in name or "-maas" in name:
            model_id = self.model_name.split("/")[-1] if "/" in self.model_name else self.model_name
            base_url = f"{self.base_url}/google/v1/endpoints/{model_id}/openapi"
        else:
            base_url = f"{self.base_url}/openai/deployments/{self.model_name}"
        headers = self._common_headers()
        headers["genaiplatform-farm-subscription-key"] = self.api_key
        config = generation_config or {}
        reasoning = name.startswith(OPENAI_REASONING_PREFIXES)
        max_tokens = int(config.get("maxOutputTokens", 4096))
        temperature = config.get("temperature")
        content: list[dict[str, Any]] = [{"type": "text", "text": user_prompt}]
        for path in file_paths:
            for image in self._file_to_openai_images(path):
                content.append({"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image}"}})
        messages: list[dict[str, Any]] = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": content})
        kwargs: dict[str, Any] = {"model": self.model_name, "messages": messages, "timeout": HTTP_TIMEOUT_SECONDS,
                                  "extra_query": {"api-version": OPENAI_API_VERSION} if "openai" in base_url else {}}
        kwargs["max_completion_tokens" if reasoning else "max_tokens"] = max_tokens
        if temperature is not None and not reasoning:
            kwargs["temperature"] = temperature
        for _ in range(2):  # the second pass only after switching to the local Px proxy
            proxy = os.environ.get("WORKBENCH_PROXY", "").strip() or local_proxy()
            extra: dict[str, Any] = {}
            if proxy:
                import httpx
                try:
                    extra["http_client"] = httpx.Client(proxy=proxy)
                except TypeError:  # httpx before 0.26
                    extra["http_client"] = httpx.Client(proxies=proxy)
            client = OpenAI(api_key="dummy-key", base_url=base_url, default_headers=headers, **extra)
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
                return (result.choices[0].message.content or "").strip()
            except Exception as exc:
                if switch_to_local_proxy(exc):
                    continue
                logging.error("%s failed: %s", self.model_name, exc)
                return f"Error: {exc}"
            finally:
                client.close()
        return "Error: proxy authentication"

    # -- HTTP ---------------------------------------------------------------
    def _http_post(self, url: str, headers: dict[str, str], payload: dict[str, Any], extractor) -> str:
        attempt = 1
        while attempt <= MAX_ATTEMPTS:
            try:
                response = requests.post(url, headers=headers, json=payload, timeout=HTTP_TIMEOUT_SECONDS,
                                         proxies=_proxies())
            except (requests.exceptions.ConnectionError, requests.exceptions.Timeout) as exc:
                if switch_to_local_proxy(exc):
                    continue  # same attempt again, now through Px
                if attempt < MAX_ATTEMPTS:
                    logging.warning("%s: %s (attempt %d/%d); retrying in %d s", self.model_name,
                                    type(exc).__name__, attempt, MAX_ATTEMPTS, 2 ** attempt)
                    time.sleep(2 ** attempt)
                    attempt += 1
                    continue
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
        for part in (candidates[0].get("content") or {}).get("parts", []) or []:
            if isinstance(part, dict) and "text" in part:
                return part["text"]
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
        for block in rj.get("content", []) or []:
            if isinstance(block, dict) and "text" in block:
                return block["text"]
        return "(no text content)"
