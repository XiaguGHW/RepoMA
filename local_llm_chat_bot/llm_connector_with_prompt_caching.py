"""Bosch Model Farm multimodal connector with optional sticky-session headers.

Reconstructed from the supplied working version.  Secrets belong in .env, never here.
"""
import base64
import io
import json
import time
import logging
import os
import re
import uuid
from pathlib import Path
from typing import Any

import socket
import urllib.request
from urllib.parse import urlsplit

import farm_models

import requests
import request_runtime
from request_runtime import RequestControl, RequestStopped, ResponseLimitExceeded, proxy_idle_seconds, proxy_idle_text
from workbench_i18n import UIMessage
from release_safety import PROMPT_CACHE_BREAK

try:
    from openai import OpenAI
    _OPENAI_AVAILABLE = True
except ImportError:
    _OPENAI_AVAILABLE = False

try:
    import fitz  # PyMuPDF
    _FITZ_AVAILABLE = True
except ImportError:
    _FITZ_AVAILABLE = False

DEFAULT_FARM_BASE = "https://aoai-farm.bosch-temp.com/api"


def farm_base_url(env: "dict[str, str] | None" = None) -> str:
    """Read the endpoint lazily so a local .env loaded by the GUI takes effect.

    The workbench imports this module before its setup endpoint calls
    ``load_dotenv``.  Resolving the value per request keeps custom Bosch Farm
    endpoints functional without requiring users to export an environment
    variable before launching Python.
    """
    source = os.environ if env is None else env
    value = source.get("BOSCH_FARM_BASE_URL", DEFAULT_FARM_BASE).strip().rstrip("/")
    from urllib.parse import urlsplit
    parsed = urlsplit(value)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("BOSCH_FARM_BASE_URL must be an HTTP(S) URL without embedded credentials")
    return value


MIME_MAP = {".pdf": "application/pdf", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}


FARM_STREAMING = "WORKBENCH_FARM_STREAMING"
STREAM_REFUSED = {400, 404, 405, 501}  # Streaming endpoint unknown or refused; nothing generated.


def farm_streaming_enabled(env: "dict[str, str] | None" = None) -> bool:
    """Gemini/Claude streaming (on by default; 0/false/no/off turns it off);
    read per request like the endpoint."""
    value = (os.environ if env is None else env).get(FARM_STREAMING, "")
    return value.strip().lower() not in {"0", "false", "no", "off"}


SCHEMA_TOOL = "submit_result"
# Raw bytes of a stream per allowed character: GPT wraps every token in about 400 bytes of JSON, so a
# normal long answer was refused as "too large".  The text itself has its own limit.
STREAM_RAW_FACTOR = 64
SCHEMA_REFUSED = {400, 422}  # The provider rejected the request before generating anything.


def gemini_schema(schema: dict) -> dict:
    """JSON Schema subset -> Vertex Gemini responseSchema (OpenAPI-style)."""
    out: dict[str, Any] = {}
    kind = schema.get("type")
    if isinstance(kind, list):
        if "null" in kind:
            out["nullable"] = True
        kind = next((item for item in kind if item != "null"), "string")
    if isinstance(kind, str):
        out["type"] = kind.upper()
    for key in ("description", "enum", "required"):
        if key in schema:
            out[key] = schema[key]
    if isinstance(schema.get("properties"), dict):
        out["properties"] = {name: gemini_schema(value) for name, value in schema["properties"].items()}
        # Gemini otherwise orders properties alphabetically; keep the schema's order.
        out["propertyOrdering"] = list(schema["properties"])
    if isinstance(schema.get("items"), dict):
        out["items"] = gemini_schema(schema["items"])
    return out


def connection_setup_timeout(error: BaseException, elapsed: float, connect_timeout: float, read_timeout: float) -> bool:
    """True only when a timeout provably fired before the request was sent.

    The socket uses the connect timeout until the connection (and any proxy
    tunnel) is established and the read timeout afterwards.  Through a proxy,
    urllib3 reports a slow tunnel as "Read timed out. (read timeout=<connect
    timeout>)".  Both the reported value and the elapsed time must point to
    the setup phase; otherwise the provider may already be generating (and
    billing), so the caller must not send the request again.
    """
    margin = 1.5
    match = re.search(r"read timeout=([0-9.]+)", str(error))
    if not match or read_timeout <= connect_timeout + margin:
        return False
    try:
        reported = float(match.group(1))
    except ValueError:
        return False
    return abs(reported - connect_timeout) < 0.01 and elapsed < connect_timeout + margin



# Bosch PCs: Windows often sets HTTPS_PROXY to the company proxy, which needs
# Windows authentication (HTTP 407 for Python), while the RB Local Proxy
# Manager runs Px on this address and authenticates for every program.
LOCAL_PX_ADDRESS = ("127.0.0.1", 3128)
_local_proxy: dict[str, str] = {}  # {"checked": "1", "url": LOCAL_PX}: decided once per run
DIRECT_WORDS = ("direct", "none", "off")
LOCAL_HOSTS = ("127.0.0.1", "localhost", "::1")


def farm_openai_base_url(base: str, model: str) -> str:
    """OpenAI-compatible Farm endpoint of a model (farm_models.json / Model Endpoint Reference)."""
    return farm_models.resolve(model).openai_base_url(base)


def proxy_setting() -> str:
    """WORKBENCH_PROXY from .env (or the environment), stripped."""
    return os.environ.get("WORKBENCH_PROXY", "").strip()


def proxy_is_direct(value: str | None = None) -> bool:
    """WORKBENCH_PROXY=direct: connect without any proxy."""
    return (proxy_setting() if value is None else value.strip()).lower() in DIRECT_WORDS


def system_proxy_url() -> str:
    """HTTPS/HTTP proxy from the environment or (Windows) the registry; '' if none."""
    configured = urllib.request.getproxies()
    return configured.get("https") or configured.get("http") or ""


def is_local_address(url: str) -> bool:
    host = urlsplit(url if "://" in url else "http://" + url).hostname or ""
    return host.lower() in LOCAL_HOSTS


def local_proxy() -> str | None:
    """The local Px/cntlm proxy this run uses for Farm calls, or None.

    Decided on the first call: nothing in WORKBENCH_PROXY, no system proxy on
    this computer, but 127.0.0.1:3128 accepts connections -> use it from the
    start (a PAC-configured PC never sees HTTP 407, so waiting for one does
    not work).  A 407 later can still switch to it (switch_to_local_proxy).
    """
    if "checked" not in _local_proxy:
        _local_proxy["checked"] = "1"
        if not proxy_setting() and not is_local_address(system_proxy_url()) and local_px_listening():
            _local_proxy["url"] = local_px_url()
            logging.warning("Local proxy %s is running; using it for Farm calls. Set WORKBENCH_PROXY in .env "
                            "(an address, or 'direct') to choose yourself.", _local_proxy["url"])
    return _local_proxy.get("url")


def farm_proxy() -> str | None:
    """Proxy for Farm calls: '' = direct (WORKBENCH_PROXY=direct), an address, or None = environment/system."""
    setting = proxy_setting()
    if proxy_is_direct(setting):
        return ""
    return setting or local_proxy()


def requests_proxies() -> dict[str, str] | None:
    """``proxies=`` for requests; empty strings keep requests from adding the environment proxy."""
    proxy = farm_proxy()
    return None if proxy is None else {"http": proxy, "https": proxy}


def openai_transport() -> Any:
    """The HTTP module the installed OpenAI SDK uses: newer versions bring httpx2 instead of httpx."""
    from openai import _base_client
    return getattr(_base_client, "httpx2", None) or getattr(_base_client, "httpx")


def openai_http_client() -> Any | None:
    """A client for the OpenAI SDK when this program picks the proxy, else None (SDK default)."""
    proxy = farm_proxy()
    if proxy is None:
        return None
    transport = openai_transport()
    if proxy == "":
        return transport.Client(trust_env=False)
    try:
        return transport.Client(proxy=proxy)
    except TypeError:  # httpx before 0.26
        return transport.Client(proxies=proxy)


def active_proxy_is_local() -> bool:
    proxy = farm_proxy()
    return bool(proxy) and is_local_address(proxy or "") or (proxy is None and is_local_address(system_proxy_url()))


def local_proxy_hint(what: str) -> None:
    """Log what to check when a call through a local proxy fails (502/504, timeout, no connection)."""
    if active_proxy_is_local():
        logging.warning("%s through the local proxy %s. Check the VPN / company network and that the proxy "
                        "(Px / RB Local Proxy Manager) is running; on a network without proxy set "
                        "WORKBENCH_PROXY=direct in .env.", what, farm_proxy() or system_proxy_url())


CONNECTION_CLOSED = ("Connection aborted", "ConnectionResetError", "ConnectionAbortedError", "RemoteDisconnected",
                     "RemoteProtocolError", "ReadError", "IncompleteRead", "InvalidChunkLength", "EOF occurred")
NOT_IDLE = ("NewConnectionError", "ConnectError", "Timeout")  # never connected, or our own time limit


def closed_by_idle_proxy(exc: BaseException, silence: float) -> bool:
    """A local proxy (Px) closed an established connection after ``silence`` seconds without data."""
    if silence < request_runtime.PROXY_IDLE_SECONDS or not active_proxy_is_local():
        return False
    closed = False
    seen: BaseException | None = exc
    for _ in range(6):
        if seen is None:
            break
        if any(name in type(seen).__name__ for name in NOT_IDLE):
            return False
        text = f"{seen!r} {seen}"
        if any(name in text for name in NOT_IDLE[:2]):
            return False
        closed = closed or any(sign in text for sign in CONNECTION_CLOSED)
        seen = seen.__cause__ or seen.__context__
    return closed


def proxy_auth_refused(exc: BaseException) -> bool:
    seen: BaseException | None = exc
    for _ in range(6):  # requests/httpx/openai wrap the proxy error a few levels deep
        if seen is None:
            return False
        if "407" in str(seen):
            return True
        seen = seen.__cause__ or seen.__context__
    return False


def local_px_url() -> str:
    return "http://%s:%d" % LOCAL_PX_ADDRESS


def local_px_listening(timeout: float = 0.5) -> bool:
    try:
        with socket.create_connection(LOCAL_PX_ADDRESS, timeout=timeout):
            return True
    except OSError:
        return False


def switch_to_local_proxy(exc: BaseException) -> bool:
    """After HTTP 407 from the configured proxy, use the local Px proxy if it
    runs: not when WORKBENCH_PROXY was chosen or Px itself answered 407."""
    if local_proxy() or proxy_setting() or not proxy_auth_refused(exc):
        return False
    px = local_px_url()
    configured_url = system_proxy_url()
    host, port = LOCAL_PX_ADDRESS
    if f"{host}:{port}" in configured_url or not local_px_listening():
        return False
    _local_proxy["url"] = px
    logging.warning("Proxy %s needs authentication (HTTP 407); using the local Px proxy %s for the rest of this run. "
                    "Set WORKBENCH_PROXY in .env to choose a proxy yourself.", configured_url or "(system)", px)
    return True


class LLMConnector:
    """One small interface for Bosch Farm Gemini, Claude and OpenAI-style models."""

    def __init__(self, model_name: str, api_key: str, session_id: str | None = None,
                 base_url: str | None = None):
        model_name = str(model_name).strip()
        if not model_name or any(c.isspace() for c in model_name) or any(c in model_name for c in "?#\\"):
            raise ValueError("Enter one exact Bosch Farm model ID without spaces")
        self.model_name = model_name
        self.api_key = api_key
        self.session_id = session_id
        # A fixed endpoint (model test with a re-read .env); None: read it per request.
        self.base_url = base_url
        self.last_usage = None
        self.last_reasoning = ""
        self.last_response_model = None
        self.usage_attempts: list[dict] = []
        self.request_control = None
        self._stream_rejected = False
        self._proxy_switched = False  # This call switched to the local Px proxy and is sent once more.
        self._schema_rejected = False  # This model/endpoint refused a response schema once.
        self._eager_rejected = False  # Claude endpoint refused eager_input_streaming once.
        # Models that ran into the proxy's time limit; the chat shares one set between its connectors.
        self.slow_models: set[str] = set()
        self._fast: dict[str, Any] = {}  # request fields of the attempt that is running now
        self.last_status: int | None = None  # HTTP status of the last refused request
        self._farm = farm_models.resolve(model_name)  # endpoint, path and request name (farm_models.json)
        self._family = self._farm.family
        logging.info("LLMConnector ready: model=%s, family=%s, session_id=%s", model_name, self._family, session_id)

    @staticmethod
    def _detect_family(model_name: str) -> str:
        """gemini, claude or openai; ValueError for a model the Farm table and name rules cannot place."""
        return farm_models.resolve(model_name).family

    def analyze_documents(self, file_paths: list, user_prompt: str, system_prompt: str | None = None,
                          generation_config: dict | None = None, *, stream: bool = False,
                          event_handler=None, thinking: str = "auto", response_schema: dict | None = None) -> str:
        """``response_schema`` (optional JSON Schema subset) asks for the provider's
        native structured output.  If the endpoint refuses it (HTTP 400/422, so
        nothing was generated), the request is sent once more without it, and
        later requests of this connector skip it.

        A local proxy closes a connection that stays silent for 30 s, and models
        send nothing while they think.  Such a request is sent once more with as
        little thinking as the model allows; from then on this model is asked that
        way at once (``slow_models``).  Events: "retry", and "fast" for an answer
        given with less thinking."""
        self.last_usage = None
        self.last_reasoning = ""
        self.last_response_model = None
        self.usage_attempts = []
        self._control = self.request_control or RequestControl()
        self._control.check()
        if self._family != "claude":  # Only Claude needs an explicit cache mark.
            user_prompt = user_prompt.replace(PROMPT_CACHE_BREAK, "\n\n")
        schema = response_schema if response_schema and not self._schema_rejected else None
        if farm_models.refuses_forced_tool(self._farm):
            schema = None  # Refused every time; the prompt describes the same JSON.

        # Gemini/Claude stream only when WORKBENCH_FARM_STREAMING is on and this
        # connector's endpoint has not refused streaming before.
        farm_stream = bool(stream and self._family != "openai" and farm_streaming_enabled() and not self._stream_rejected)

        def send(schema_now: dict | None) -> str:
            self.last_status = None
            if self._family == "openai":
                return self._call_openai(file_paths, user_prompt, system_prompt, generation_config,
                                         stream=stream, event_handler=event_handler, thinking=thinking,
                                         schema=schema_now)
            handler = self._call_gemini if self._family == "gemini" else self._call_claude
            return handler(file_paths, user_prompt, system_prompt, generation_config, schema=schema_now,
                           stream=farm_stream, event_handler=event_handler)

        if stream and event_handler and self._family != "openai" and not farm_stream:
            event_handler("notice", UIMessage('notice.nonstream'))
        def request() -> str:
            answer = send(schema)
            if schema and self.last_status in SCHEMA_REFUSED:
                logging.warning("Response schema refused by %s (HTTP %s); sending without it", self.model_name, self.last_status)
                answer = send(None)
                if self.last_status not in SCHEMA_REFUSED:  # The schema, not the request, was the problem.
                    self._schema_rejected = True
                    if event_handler:
                        event_handler("notice", UIMessage('notice.schema_fallback'))
            return answer

        fast = farm_models.fast_setting(self._farm)
        self._fast = fast if self.model_name in self.slow_models else {}
        try:
            answer = request()
            # Never after text was shown already.
            if (fast and not self._fast and proxy_idle_seconds(answer) and not self._answer_started
                    and self._control.policy.attempts > 1):
                logging.warning("Farm %s: sending once more with less thinking (%s)", self.model_name, fast)
                if event_handler:
                    event_handler("retry", UIMessage('progress.timeout_retry'))
                self._fast = fast
                second = request()
                if self.last_status in SCHEMA_REFUSED:  # The Farm does not take this setting.
                    self._fast = {}
                else:
                    self.slow_models.add(self.model_name)
                    answer = second
            if self._fast and event_handler and not answer.startswith(("Error", "HTTP error", "(no text content")):
                event_handler("fast", UIMessage('answer.fast_note'))
            return answer
        finally:
            self._fast = {}

    def ask_about_files(self, file_paths: list, question: str, system_prompt: str | None = None,
                        generation_config: dict | None = None, *, stream: bool = False,
                        event_handler=None, thinking: str = "auto", response_schema: dict | None = None) -> str:
        return self.analyze_documents(file_paths, question, system_prompt, generation_config,
                                      stream=stream, event_handler=event_handler, thinking=thinking,
                                      response_schema=response_schema)

    def get_last_token_usage(self) -> dict | None:
        return self.last_usage

    def _begin_usage_attempt(self):
        """One ledger entry per dispatched request, even without returned usage."""
        self._control.check()
        self.last_usage = None
        self.last_response_model = None
        self._last_data = time.monotonic()
        self._answer_started = False
        self.usage_attempts.append({"usage": {}, "model": self.model_name})

    def _closed_while_silent(self, exc: BaseException) -> str:
        """The error text when a local proxy closed the connection because nothing arrived, else ''."""
        silence = time.monotonic() - self._last_data
        if not closed_by_idle_proxy(exc, silence):
            return ""
        logging.error("Farm %s: the local proxy closed the connection after %.0f s without data (Px: setting 'idle', "
                      "30 s by default). Not sent again unchanged.", self.model_name, silence)
        return proxy_idle_text(silence)

    def _record_usage(self, usage) -> None:
        """Store raw provider usage plus a common input/output/total schema."""
        if usage is None:
            return
        if hasattr(usage, "model_dump"):
            raw = usage.model_dump()
        elif hasattr(usage, "dict"):
            raw = usage.dict()
        elif isinstance(usage, dict):
            raw = dict(usage)
        else:
            raw = vars(usage) if hasattr(usage, "__dict__") else {}
        if not isinstance(raw, dict):
            return

        from release_safety import normalize_usage
        self.last_usage = normalize_usage(raw)
        if self.usage_attempts:
            self.usage_attempts[-1].update(usage=self.last_usage, model=self.last_response_model or self.model_name)

    def _record_error_usage(self, error):
        body = getattr(error, "body", None)
        response = getattr(error, "response", None)
        if response is not None:
            try:
                body = response.json()
            except (ValueError, AttributeError):
                pass
        if isinstance(body, dict) and isinstance(body.get("usage"), dict):
            self._record_usage(body["usage"])

    def _farm_base(self) -> str:
        return self.base_url or farm_base_url()

    def _get_common_headers(self) -> dict:
        return {"X-Session-ID": str(self.session_id)} if self.session_id else {}

    def _call_gemini(self, file_paths, user_prompt, system_prompt, generation_config, *, schema=None,
                     stream=False, event_handler=None):
        model_url = f"{self._farm_base()}/google/v1/publishers/google/models/{self._farm.path_id}"
        url = f"{model_url}:generateContent"
        headers = self._get_common_headers()
        headers.update({"genaiplatform-farm-subscription-key": self.api_key, "Content-Type": "application/json"})
        parts = [p for fp in file_paths for p in [self._file_to_gemini_part(fp)] if p]
        parts.append({"text": user_prompt})
        payload: dict[str, Any] = {"contents": [{"role": "user", "parts": parts}]}
        if system_prompt:
            payload["system_instruction"] = {"parts": [{"text": system_prompt}]}
        if schema:
            generation_config = {**(generation_config or {}), "responseMimeType": "application/json",
                                 "responseSchema": gemini_schema(schema)}
        if generation_config or self._fast:
            payload["generationConfig"] = {**(generation_config or {}), **self._fast}
        if stream:
            return self._stream_or_complete(f"{model_url}:streamGenerateContent?alt=sse", payload, url, payload, headers,
                                            self._extract_gemini_text, self._gemini_stream, event_handler)
        return self._http_post(url, headers, payload, self._extract_gemini_text)

    @staticmethod
    def _extract_gemini_text(reply: dict) -> str:
        candidates = reply.get("candidates", [])
        candidate = candidates[0] if candidates else {}
        reason = candidate.get("finishReason", "unknown")
        if reason not in {"STOP", "unknown"}:
            return f"Error: incomplete Gemini response ({reason})"
        texts = [p["text"] for p in candidate.get("content", {}).get("parts", []) if isinstance(p, dict) and isinstance(p.get("text"), str) and not p.get("thought")]
        return "".join(texts) or f"(no text content, finishReason={reason})"

    def _call_claude(self, file_paths, user_prompt, system_prompt, generation_config, *, schema=None,
                     stream=False, event_handler=None):
        model_url = f"{self._farm_base()}/google/v1/publishers/anthropic/models/{self._farm.path_id}"
        url = f"{model_url}:rawPredict"
        session = self.session_id or f"caching_session_{uuid.uuid4().hex[:12]}"
        self.session_id = session
        headers = self._get_common_headers()
        headers.update({"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"})
        content = []
        stable, marker, user_prompt = user_prompt.partition(PROMPT_CACHE_BREAK)
        if not marker:
            stable, user_prompt = "", stable
        if stable:  # Same in every turn: cached (read at the cache price later).
            content.append({"type": "text", "text": stable, "cache_control": {"type": "ephemeral"}})
        for fp in file_paths:
            block = self._file_to_claude_block(fp)
            if isinstance(block, list):
                content.extend(block)
            elif block:
                content.append(block)
        content.append({"type": "text", "text": user_prompt})
        config = generation_config or {}
        max_tokens = min(int(config.get("maxOutputTokens", 8192)), 32000)
        thinking = self.model_name.lower().startswith(("claude-opus-4", "claude-sonnet-4", "claude-sonnet-5"))
        payload = {"anthropic_version": "vertex-2023-10-16", "max_tokens": max_tokens,
                   "messages": [{"role": "user", "content": content}]}
        if system_prompt:
            payload["system"] = [{"type": "text", "text": system_prompt, "cache_control": {"type": "ephemeral"}}]
        temperature = config.get("temperature")
        if temperature is not None and not thinking:
            try:
                if float(temperature) > 0:
                    payload["temperature"] = float(temperature)
            except (TypeError, ValueError):
                pass
        if schema:
            # Claude's structured output: one forced tool call whose input is the result.
            result_tool = {"name": SCHEMA_TOOL, "description": "Return the complete result object.",
                           "input_schema": schema}
            payload["tools"] = [result_tool]
            payload["tool_choice"] = {"type": "tool", "name": SCHEMA_TOOL}
        payload.update(self._fast)
        if stream:
            stream_url = f"{model_url}:streamRawPredict"
            if schema and not self._eager_rejected:
                # Without eager_input_streaming Claude buffers each tool value
                # until it is complete, so the answer would arrive in one piece.
                eager = {**payload, "stream": True, "tools": [{**result_tool, "eager_input_streaming": True}]}
                answer = self._stream_once(stream_url, eager, headers, self._extract_claude_text,
                                           self._claude_stream, event_handler)
                if self.last_status != 400:
                    return self._complete_if_refused(answer, url, payload, headers, self._extract_claude_text,
                                                     event_handler)
                self.last_status = None
                answer = self._stream_or_complete(stream_url, {**payload, "stream": True}, url, payload,
                                                  headers, self._extract_claude_text, self._claude_stream, event_handler)
                if self.last_status != 400:  # The flag, not the request, was the problem.
                    logging.warning("eager_input_streaming refused by %s; streaming without it", self.model_name)
                    self._eager_rejected = True
                return answer
            return self._stream_or_complete(stream_url, {**payload, "stream": True}, url, payload,
                                            headers, self._extract_claude_text, self._claude_stream, event_handler)
        return self._http_post(url, headers, payload, self._extract_claude_text)

    def _extract_claude_text(self, reply: dict) -> str:
        usage = reply.get("usage", {})
        if usage:
            self._record_usage(usage)
            logging.info("BMF Claude cache: write=%s read=%s", usage.get("cache_creation_input_tokens", 0), usage.get("cache_read_input_tokens", 0))
        content = reply.get("content", [])
        if reply.get("stop_reason") == "tool_use":
            calls = [block for block in content if isinstance(block, dict) and block.get("type") == "tool_use"
                     and block.get("name") == SCHEMA_TOOL and isinstance(block.get("input"), dict)]
            if calls:
                return json.dumps(calls[0]["input"], ensure_ascii=False)
        if reply.get("stop_reason") not in {None, "end_turn", "stop_sequence"}:
            return f"Error: incomplete Claude response ({reply.get('stop_reason')})"
        return "".join(block["text"] for block in content if isinstance(block, dict) and isinstance(block.get("text"), str) and block.get("type", "text") == "text") or "(no text content)"

    def _call_openai(self, file_paths, user_prompt, system_prompt, generation_config, *,
                     stream=False, event_handler=None, thinking="auto", schema=None):
        self._proxy_switched = False
        call = lambda: self._call_openai_once(  # noqa: E731
            file_paths, user_prompt, system_prompt, generation_config, stream=stream, event_handler=event_handler,
            thinking=thinking, schema=schema)
        answer = call()
        if self._proxy_switched:
            self._proxy_switched = False
            answer = call()
        return answer

    def _call_openai_once(self, file_paths, user_prompt, system_prompt, generation_config, *,
                          stream=False, event_handler=None, thinking="auto", schema=None):
        if not _OPENAI_AVAILABLE:
            return "Error: openai package must be installed — run: pip install openai"
        name = self.model_name.lower()
        base = self._farm_base()
        base_url = self._farm.openai_base_url(base)
        headers = self._get_common_headers()
        headers["genaiplatform-farm-subscription-key"] = self.api_key
        # SDK-hidden retries cannot be reconciled with the request ledger.
        transport = openai_transport()
        extra: dict[str, Any] = {}
        http_client = openai_http_client()
        if http_client is not None:
            extra["http_client"] = http_client
        client = OpenAI(api_key="dummy-key", base_url=base_url, default_headers=headers, max_retries=0, **extra)
        content = [{"type": "text", "text": user_prompt}]
        for fp in file_paths:
            for b64 in self._file_to_openai_images(fp):
                content.append({"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}})
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": content})
        config = generation_config or {}
        reasoning = name.startswith(("gpt-5", "gpt-6", "o1", "o3", "deepseek-r1"))
        tokens = int(config.get("maxOutputTokens", 8192))
        control = self._control
        connector = self

        def bound_response(response):
            original = response.stream
            stream_base: Any = transport.SyncByteStream

            class BoundedStream(stream_base):
                def __iter__(self):
                    size = 0
                    for chunk in original:
                        control.check()
                        connector._last_data = time.monotonic()
                        size += len(chunk)
                        if size > control.policy.max_response_chars * STREAM_RAW_FACTOR:
                            control.cancel('limit')
                            control.check()
                        yield chunk

                def close(self):
                    original.close()

            # Bound raw bytes before the SDK's SSE line decoder: a provider
            # dripping an unfinished event must not bypass the whole deadline.
            response.stream = BoundedStream()

        client._client.event_hooks.setdefault('response', []).append(bound_response)
        use_stream = bool(stream and not self._stream_rejected)
        # Streams are bounded by chunk silence; a full response by its total wait.
        connect, read = self._control.timeouts(complete=not use_stream)
        kwargs = {"model": self._farm.request_model, "messages": messages,
                  "timeout": transport.Timeout(read, connect=connect),
                  "extra_query": {"api-version": "2024-08-01-preview"} if self._farm.wants_api_version else {}}
        kwargs["max_completion_tokens" if reasoning else "max_tokens"] = tokens
        if config.get("temperature") is not None and not reasoning:
            kwargs["temperature"] = config["temperature"]
        if thinking not in {"auto", "enabled", "disabled"}:
            client.close()
            raise ValueError("thinking must be auto, enabled or disabled")
        # Bosch Farm may not forward this DeepSeek-specific extension.  Only
        # send it when explicitly requested; auto preserves deployment defaults.
        if name.startswith("deepseek") and thinking != "auto":
            kwargs["extra_body"] = {"thinking": {"type": thinking}}
        if "reasoning_effort" in self._fast:
            kwargs.update(self._fast)
        elif self._fast:  # not a field of the OpenAI SDK
            kwargs["extra_body"] = {**kwargs.get("extra_body", {}), **self._fast}
        if name.startswith("deepseek") and thinking != "disabled":
            kwargs.pop("temperature", None)
        if schema:
            kwargs["response_format"] = {"type": "json_schema",
                                         "json_schema": {"name": SCHEMA_TOOL, "schema": schema, "strict": False}}
        if use_stream:
            # OpenAI-compatible Chat Completions only sends final token usage
            # in streaming mode when this option is requested.
            kwargs["stream"] = True
            kwargs["stream_options"] = {"include_usage": True}

        def emit(kind, text):
            self._control.check()
            if event_handler and text:
                event_handler(kind, text)

        def capture_metadata(response):
            model = getattr(response, "model", None)
            if model:
                self.last_response_model = model
            usage = getattr(response, "usage", None)
            if usage is not None:
                self._record_usage(usage)

        response_stream = None
        try:
            try:
                self._begin_usage_attempt()
                result = client.chat.completions.create(**kwargs)
            except Exception as exc:
                # Fall back only for an explicit rejection of streaming, before
                # receiving any content. Never replay a partially received answer.
                self._record_error_usage(exc)
                error = str(exc).lower()
                unsupported = getattr(exc, "status_code", None) in {400, 422, 501} and "stream" in error and any(
                    term in error for term in ("not supported", "unsupported", "not allowed", "unknown", "unrecognized", "not implemented", "unexpected", "extra inputs")
                )
                if not use_stream or not unsupported or self._control.policy.attempts < 2:
                    raise
                self._stream_rejected = True
                use_stream = False
                kwargs.pop("stream", None)
                kwargs.pop("stream_options", None)
                emit("notice", UIMessage('notice.stream_fallback'))
                connect, read = self._control.timeouts(complete=True)
                kwargs["timeout"] = transport.Timeout(read, connect=connect)
                self._begin_usage_attempt()
                result = client.chat.completions.create(**kwargs)
            if not use_stream:
                capture_metadata(result)
                if not result.choices or result.choices[0].finish_reason not in {None, "stop"}:
                    reason = result.choices[0].finish_reason if result.choices else "no choices"
                    raise ValueError(f"Incomplete or blocked model response ({reason})")
                message = result.choices[0].message
                self.last_reasoning = getattr(message, "reasoning_content", None) or ""
                emit("reasoning", self.last_reasoning)
                text = message.content or ""
                self._control.limit(len(text) + len(self.last_reasoning))
                if not text.strip():
                    raise ValueError("接口未返回最终正文；可能只返回了思考文本或输出预算耗尽。")
                emit("content", text)
                return text.strip()
            response_stream = result
            texts, thoughts = [], []
            received_chars = 0
            finish_reason = None
            for chunk in result:
                self._control.check()
                capture_metadata(chunk)
                if not chunk.choices:
                    continue
                choice = chunk.choices[0]
                finish_reason = choice.finish_reason or finish_reason
                delta = choice.delta
                thought = getattr(delta, "reasoning_content", None) or ""
                content_delta = getattr(delta, "content", None) or ""
                received_chars += len(thought) + len(content_delta)
                self._control.limit(received_chars)
                if thought:
                    thoughts.append(thought)
                    emit("reasoning", thought)
                if content_delta:
                    self._answer_started = True
                    texts.append(content_delta)
                    emit("content", content_delta)
            self.last_reasoning = "".join(thoughts)
            if finish_reason not in {None, "stop"}:
                raise ValueError(f"Incomplete stream ({finish_reason})")
            if finish_reason is None:
                raise ValueError("流式连接提前结束，未收到完成标记；本轮不执行工具。")
            text = "".join(texts).strip()
            if not text:
                raise ValueError(f"接口未返回最终正文（finish_reason={finish_reason}）；可能输出预算耗尽。")
            return text
        except RequestStopped:
            raise
        except Exception as exc:
            from release_safety import safe_error
            self._record_error_usage(exc)
            if switch_to_local_proxy(exc):
                self._proxy_switched = True
                return "Error: proxy authentication"
            status = getattr(exc, "status_code", None)
            self.last_status = status if isinstance(status, int) else None
            self._control.check()
            idle = self._closed_while_silent(exc)
            if idle:
                return idle
            logging.error("Farm %s (OpenAI-compatible) failed: %s: %s", self.model_name, type(exc).__name__,
                          safe_error(exc, self.api_key))
            return "Error: " + safe_error(exc, self.api_key)
        finally:
            if response_stream is not None:
                response_stream.close()
            client.close()

    def _stream_once(self, stream_url, stream_payload, headers, extractor, parser, event_handler):
        """One streaming request.  Logs when the text arrived, so a stream
        that delivers everything at the end is visible in the log."""
        started = time.monotonic()
        seen: dict[str, float] = {"pieces": 0, "first": -1.0, "last": -1.0}

        def emit(kind: str, text: str) -> None:
            self._control.check()
            if kind == "content" and text:
                self._answer_started = True
                now = time.monotonic() - started
                seen["pieces"] += 1
                seen["first"] = now if seen["first"] < 0 else seen["first"]
                seen["last"] = now
            if event_handler and text:
                event_handler(kind, text)

        answer = self._http_post(stream_url, {**headers, "Accept": "text/event-stream"}, stream_payload, extractor,
                                 stream_parser=lambda events: parser(events, emit))
        if seen["pieces"]:
            logging.info("Farm %s stream: %d text pieces, first after %.1f s, last after %.1f s",
                         self.model_name, int(seen["pieces"]), seen["first"], seen["last"])
        return answer

    def _stream_or_complete(self, stream_url, stream_payload, url, payload, headers, extractor, parser, event_handler):
        """Stream; if the endpoint refuses streaming before generating anything,
        send the same request once as a complete one (and keep doing so)."""
        answer = self._stream_once(stream_url, stream_payload, headers, extractor, parser, event_handler)
        return self._complete_if_refused(answer, url, payload, headers, extractor, event_handler)

    def _complete_if_refused(self, answer, url, payload, headers, extractor, event_handler):
        """After a streaming request: if the endpoint refused streaming,
        send the request once as a complete one."""
        if self.last_status not in STREAM_REFUSED:
            return answer
        refused = self.last_status
        self.last_status = None
        answer = self._http_post(url, headers, payload, extractor)
        if self.last_status is None:  # Only streaming was the problem.
            logging.warning("Streaming refused by %s (HTTP %s); using complete responses", self.model_name, refused)
            self._stream_rejected = True
            if event_handler:
                event_handler("notice", UIMessage('notice.stream_fallback'))
        return answer

    def _sse_events(self, response):
        """The data of each server-sent event, bounded and cancellable per chunk."""
        reader = getattr(getattr(response, "raw", None), "read1", None)
        chunks = iter(lambda: reader(8192, decode_content=True), b"") if reader else response.iter_content(8192)
        buffer, size = b"", 0
        data: list[bytes] = []
        for chunk in chunks:
            self._control.check()
            self._last_data = time.monotonic()
            size += len(chunk)
            if size > self._control.policy.max_response_chars * STREAM_RAW_FACTOR:
                raise ResponseLimitExceeded('Provider response exceeds the configured size limit')
            buffer += chunk
            while b"\n" in buffer:
                line, buffer = buffer.split(b"\n", 1)
                line = line.rstrip(b"\r")
                if not line:
                    if data:
                        yield b"\n".join(data).decode("utf-8")
                        data = []
                elif line.startswith(b"data:"):
                    data.append(line[5:].lstrip(b" "))
        if buffer.strip().startswith(b"data:"):
            data.append(buffer.strip()[5:].lstrip(b" "))
        if data:
            yield b"\n".join(data).decode("utf-8")

    def _gemini_stream(self, events, emit) -> dict:
        """Gemini SSE chunks -> one generateContent-shaped reply."""
        texts: list[str] = []
        reply: dict[str, Any] = {}
        finish, received = None, 0
        for data in events:
            chunk = json.loads(data)
            if not isinstance(chunk, dict):
                continue
            if isinstance(chunk.get("error"), dict):
                raise ValueError(f"Gemini stream error {chunk['error'].get('code', '')} {chunk['error'].get('status', '')}".strip())
            for key in ("modelVersion", "usageMetadata"):
                if key in chunk:
                    reply[key] = chunk[key]
            candidate = (chunk.get("candidates") or [{}])[0]
            finish = candidate.get("finishReason") or finish
            for part in candidate.get("content", {}).get("parts", []):
                text = part.get("text") if isinstance(part, dict) else None
                if not isinstance(text, str):
                    continue
                received += len(text)
                self._control.limit(received)
                if part.get("thought"):
                    emit("reasoning", text)
                else:
                    texts.append(text)
                    emit("content", text)
        # A stream that ends without a finish reason was cut off: never a complete answer.
        reply["candidates"] = [{"content": {"parts": [{"text": "".join(texts)}]},
                                "finishReason": finish or "STREAM_ENDED_EARLY"}]
        return reply

    def _claude_stream(self, events, emit) -> dict:
        """Claude (Vertex streamRawPredict) SSE events -> one rawPredict-shaped reply."""
        blocks: dict[int, dict] = {}
        usage: dict[str, Any] = {}
        reply: dict[str, Any] = {}
        stop, finished, received = None, False, 0
        for data in events:
            event = json.loads(data)
            kind = event.get("type") if isinstance(event, dict) else None
            if kind == "message_start":
                message = event.get("message", {})
                usage.update(message.get("usage") or {})
                if message.get("model"):
                    reply["model"] = message["model"]
            elif kind == "content_block_start":
                block = dict(event.get("content_block") or {})
                block.setdefault("text", "") if block.get("type") == "text" else block.setdefault("partial", "")
                blocks[int(event.get("index", len(blocks)))] = block
            elif kind == "content_block_delta":
                block = blocks.setdefault(int(event.get("index", 0)), {"type": "text", "text": ""})
                delta = event.get("delta") or {}
                piece = delta.get("text") or delta.get("partial_json") or delta.get("thinking") or ""
                received += len(piece)
                self._control.limit(received)
                if delta.get("type") == "text_delta":
                    block["text"] = block.get("text", "") + piece
                    emit("content", piece)
                elif delta.get("type") == "input_json_delta":
                    # The forced result tool streams the result JSON: the same preview applies.
                    block["partial"] = block.get("partial", "") + piece
                    emit("content", piece)
                elif delta.get("type") == "thinking_delta":
                    emit("reasoning", piece)
            elif kind == "message_delta":
                stop = (event.get("delta") or {}).get("stop_reason") or stop
                usage.update(event.get("usage") or {})
            elif kind == "message_stop":
                finished = True
            elif kind == "error":
                error = event.get("error") or {}
                raise ValueError(f"Claude stream error ({error.get('type', 'unknown')})")
        content = []
        for _, block in sorted(blocks.items()):
            if block.get("type") == "tool_use":
                try:
                    block["input"] = json.loads(block.pop("partial", "") or "{}")
                except ValueError:
                    block.pop("input", None)
            content.append(block)
        reply.update(content=content, usage=usage,
                     stop_reason=stop if finished else "stream_ended_early")
        return reply

    @staticmethod
    def _mime(path: str) -> str:
        return MIME_MAP.get(Path(path).suffix.lower(), "")

    def _read_and_optimize_file(self, file_path: str) -> tuple[bytes, str]:
        path = Path(file_path)
        if not path.exists():
            logging.error("File not found: %s", path)
            return b"", ""
        try:
            if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".bmp", ".webp"}:
                try:
                    from PIL import Image
                    with Image.open(path) as image:
                        if image.mode != "RGB":
                            image = image.convert("RGB")
                        image.thumbnail((2048, 2048), Image.Resampling.LANCZOS)
                        buffer = io.BytesIO()
                        image.save(buffer, format="JPEG", quality=85)
                        return buffer.getvalue(), "image/jpeg"
                except Exception as exc:
                    logging.warning("Image compression failed for %s: %s", path.name, exc)
            return path.read_bytes(), self._mime(str(path))
        except OSError as exc:
            logging.error("Cannot read %s: %s", path, exc)
            return b"", ""

    def _file_to_gemini_part(self, file_path: str) -> dict | None:
        data, mime = self._read_and_optimize_file(file_path)
        return {"inlineData": {"mimeType": mime, "data": base64.b64encode(data).decode("utf-8")}} if data and mime else None

    def _file_to_claude_block(self, file_path: str) -> dict | None:
        path = Path(file_path)
        if not path.exists():
            return None
        ext = path.suffix.lower()
        if ext == ".pdf":
            data = path.read_bytes()
            if len(data) > 4 * 1024 * 1024 and _FITZ_AVAILABLE:
                try:
                    doc = fitz.open(path)
                    clipped = fitz.open()
                    limit = int(5.5 * 1024 * 1024)
                    for page in doc:
                        if clipped.page_count >= 4:
                            break
                        clipped.insert_pdf(doc, from_page=page.number, to_page=page.number)
                        if len(base64.b64encode(clipped.write())) > limit:
                            if clipped.page_count > 1:
                                clipped.delete_page(clipped.page_count - 1)
                            else:
                                clipped.close()
                                doc.close()
                                return self._fallback_single_page_to_image(str(path))
                            break
                    data = clipped.write()
                    clipped.close()
                    doc.close()
                except Exception as exc:
                    logging.warning("PDF clipping failed: %s", exc)
            return {"type": "document", "source": {"type": "base64", "media_type": "application/pdf", "data": base64.b64encode(data).decode()}}
        data, mime = self._read_and_optimize_file(str(path))
        return {"type": "image", "source": {"type": "base64", "media_type": mime, "data": base64.b64encode(data).decode()}} if data and mime else None

    def _fallback_single_page_to_image(self, file_path: str, page_idx: int = 0) -> dict | None:
        try:
            doc = fitz.open(file_path)
            pix = doc[page_idx].get_pixmap(matrix=fitz.Matrix(150 / 72, 150 / 72))
            doc.close()
            return {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": base64.b64encode(pix.tobytes("jpeg")).decode()}}
        except Exception as exc:
            logging.error("PDF image fallback failed: %s", exc)
            return None

    def _file_to_openai_images(self, file_path: str) -> list[str]:
        path = Path(file_path)
        if path.suffix.lower() == ".pdf":
            if not _FITZ_AVAILABLE:
                logging.warning("PyMuPDF is required to send PDFs to GPT.")
                return []
            try:
                doc = fitz.open(path)
                images = []
                for i, page in enumerate(doc):
                    if i >= 4:
                        break
                    pix = page.get_pixmap(matrix=fitz.Matrix(150 / 72, 150 / 72))
                    images.append(base64.b64encode(pix.tobytes("jpeg")).decode())
                doc.close()
                return images
            except Exception as exc:
                logging.error("PDF-to-image conversion failed: %s", exc)
                return []
        data, _ = self._read_and_optimize_file(str(path))
        return [base64.b64encode(data).decode()] if data else []

    def _log_outcome(self, endpoint: str, started: float, answer: str) -> None:
        usage: dict = self.last_usage if isinstance(self.last_usage, dict) else {}
        level = logging.WARNING if str(answer).startswith(("Error", "(no text content")) else logging.INFO
        logging.log(level, "Farm %s %s: %s after %.1f s (tokens in %s, out %s)", self.model_name, endpoint,
                    "incomplete: " + str(answer)[:200] if level == logging.WARNING else "OK",
                    time.monotonic() - started, usage.get("input_tokens", "?"), usage.get("output_tokens", "?"))

    def _http_post(self, url: str, headers: dict, payload: dict, extractor, *, stream_parser=None) -> str:
        """POST; after a 407 from the configured proxy that switched to the
        local Px proxy, the request is sent once more through it."""
        self._proxy_switched = False
        answer = self._http_post_attempts(url, headers, payload, extractor, stream_parser=stream_parser)
        if self._proxy_switched:
            self._proxy_switched = False
            answer = self._http_post_attempts(url, headers, payload, extractor, stream_parser=stream_parser)
        return answer

    def _http_post_attempts(self, url: str, headers: dict, payload: dict, extractor, *, stream_parser=None) -> str:
        """POST with retries before generation.  ``stream_parser`` turns the
        server-sent events of a successful streamed response into the reply
        shape ``extractor`` expects (errors keep the complete-response path)."""
        retryable = {429, 500, 502, 503, 504}
        attempts = self._control.policy.attempts
        endpoint = url.rsplit(":", 1)[-1].split("?")[0]
        for attempt in range(1, attempts + 1):
            response = None
            started = time.monotonic()
            connect_timeout, read_timeout = 0.0, 0.0
            try:
                self._begin_usage_attempt()
                # Gemini/Claude return nothing until generation has finished:
                # wait for a complete response, not for a streaming chunk gap.
                connect_timeout, read_timeout = self._control.timeouts(complete=True)
                response = requests.post(url, headers=headers, data=json.dumps(payload),
                                         timeout=(connect_timeout, read_timeout), stream=True,
                                         proxies=requests_proxies())
                if stream_parser is not None and response.ok:
                    reply = stream_parser(self._sse_events(response))
                    self.last_response_model = reply.get("modelVersion") or reply.get("model")
                    if "usageMetadata" in reply:  # Claude usage is recorded by its extractor.
                        self._record_usage(reply["usageMetadata"])
                    answer = extractor(reply)
                    self._control.limit(len(answer))
                    self._log_outcome(endpoint, started, answer)
                    return answer
                try:
                    if hasattr(response, 'raw') and hasattr(response.raw, 'read1'):
                        chunks, size = [], 0
                        while True:
                            self._control.check()
                            chunk = response.raw.read1(8192, decode_content=True)
                            if not chunk:
                                break
                            size += len(chunk)
                            if size > self._control.policy.max_response_chars * 4:
                                raise ResponseLimitExceeded('Provider response exceeds the configured size limit')
                            chunks.append(chunk)
                        reply = json.loads(b''.join(chunks))
                    else:
                        reply = response.json()  # Small custom/mock transports.
                except (ValueError, AttributeError):
                    reply = {}
                self._control.check()
                if isinstance(reply, dict):
                    self.last_response_model = reply.get("modelVersion") or reply.get("model")
                    if "usageMetadata" in reply or "usage" in reply:
                        self._record_usage(reply.get("usageMetadata", reply.get("usage")))
                if response.ok:
                    answer = extractor(reply)
                    self._control.limit(len(answer))
                    self._log_outcome(endpoint, started, answer)
                    return answer
                detail = reply.get("error", reply) if isinstance(reply, dict) else reply
                if response.status_code == 407 and switch_to_local_proxy(RuntimeError("HTTP 407")):
                    self._proxy_switched = True
                    return "Error: HTTP 407 (proxy authentication)"
                if response.status_code in retryable and attempt < attempts:
                    logging.warning("Farm %s %s: HTTP %s on attempt %d/%d, retrying: %s", self.model_name, endpoint,
                                    response.status_code, attempt, attempts, str(detail)[:500])
                    self._control.pause(self._control.policy.backoff * 2 ** (attempt - 1))
                    continue
                logging.error("Farm %s %s: HTTP %s after %.1f s: %s", self.model_name, endpoint, response.status_code,
                              time.monotonic() - started, str(detail)[:500])
                self.last_status = response.status_code
                if response.status_code in (502, 504):
                    local_proxy_hint(f"HTTP {response.status_code}")
                return f"HTTP error {response.status_code}"
            except requests.exceptions.ConnectionError as exc:
                # Includes ConnectTimeout: the provider never received the request.
                if switch_to_local_proxy(exc):
                    self._proxy_switched = True
                    return f"Error: {type(exc).__name__} (proxy authentication)"
                idle = self._closed_while_silent(exc)
                if idle:  # the same request would be cut (and may be billed) again
                    return idle
                logging.warning("Farm %s %s: attempt %d/%d failed: %s: %s", self.model_name, endpoint, attempt, attempts,
                                type(exc).__name__, exc)
                self._control.check()
                if attempt == attempts:
                    local_proxy_hint(f"No connection ({type(exc).__name__})")
                    return f"Error after {attempts} attempts: {type(exc).__name__}"
                self._control.pause(self._control.policy.backoff * 2 ** (attempt - 1))
            except requests.exceptions.Timeout as exc:
                logging.warning("Farm %s %s: attempt %d/%d timed out after %.1f s: %s: %s", self.model_name, endpoint,
                                attempt, attempts, time.monotonic() - started, type(exc).__name__, exc)
                self._control.check()
                elapsed = time.monotonic() - started
                if connection_setup_timeout(exc, elapsed, connect_timeout, read_timeout):
                    # Through an HTTP(S) proxy, a slow CONNECT tunnel is raised
                    # as ReadTimeout after the *connect* timeout.  The request
                    # was never sent, so it is retried like a connection error.
                    if attempt == attempts:
                        local_proxy_hint("Connection setup timed out")
                        return (f"Error after {attempts} attempts: ConnectTimeout (connection or proxy tunnel "
                                f"setup took longer than {connect_timeout:g} s). Increase "
                                "WORKBENCH_CONNECT_TIMEOUT_SECONDS if the network proxy is slow.")
                    self._control.pause(self._control.policy.backoff * 2 ** (attempt - 1))
                    continue
                # A read timeout means the provider may still be generating and
                # billing this request. Never start a second paid generation.
                return (f"Error: no complete response within {read_timeout:g} s "
                        f"({type(exc).__name__}); not retried automatically. Increase "
                        "WORKBENCH_RESPONSE_TIMEOUT_SECONDS if this model needs longer.")
            except RequestStopped:
                raise
            except Exception as exc:
                idle = self._closed_while_silent(exc)  # closed while waiting for the next part of a stream
                if idle:
                    return idle
                logging.error("Farm %s %s: unexpected error: %s: %s", self.model_name, endpoint, type(exc).__name__, exc)
                return f"Error: invalid provider response ({type(exc).__name__})"
            finally:
                if response is not None and hasattr(response, 'close'):
                    response.close()
        return "Error: retries exhausted"
