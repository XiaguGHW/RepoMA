"""Runtime log: the console window and a log file.

Every Farm request writes one line (model, endpoint, outcome, duration,
tokens); every failed attempt writes the full technical cause (for example
"ProxyError ... 407 Proxy Authentication Required").  The page keeps its
short messages; details for troubleshooting are here.

Never logged: prompts, document text, answers, keys.  Keys and proxy
credentials are removed from every line before it is written.

File: <state folder>/logs/assistant.log (rotates at 2 MB, keeps 5 older files).
Level: WORKBENCH_LOG_LEVEL (DEBUG, INFO = default, WARNING, ERROR).
"""

from __future__ import annotations

import logging
import os
import re
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

from release_safety import safe_error

LOG_FILE_NAME = "assistant.log"
_HANDLER_MARK = "_workbench_handler"
_PROXY_CREDENTIALS = re.compile(r"(?i)\b([a-z][a-z0-9+.-]*://)[^/\s@:]+(?::[^/\s@]*)?@")


def scrub(text: str) -> str:
    """Remove keys and user:password@ parts of URLs (proxy settings)."""
    return _PROXY_CREDENTIALS.sub(r"\1***@", safe_error(text))[:4000]


class SecretFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        try:
            message = record.getMessage()
        except Exception:  # A malformed call must not break logging.
            message = str(record.msg)
        record.msg, record.args = scrub(message), None
        if record.exc_info:
            record.exc_text = scrub(logging.Formatter().formatException(record.exc_info))
            record.exc_info = None
        return True


def log_level(environ: "os._Environ[str] | dict[str, str] | None" = None) -> int:
    name = str((os.environ if environ is None else environ).get("WORKBENCH_LOG_LEVEL", "INFO")).strip().upper()
    return getattr(logging, name, logging.INFO) if name in {"DEBUG", "INFO", "WARNING", "ERROR"} else logging.INFO


def setup_logging(state_home: Path, level: int | None = None) -> Path:
    """Console + rotating file on the root logger (idempotent); returns the log file."""
    folder = Path(state_home) / "logs"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / LOG_FILE_NAME
    root = logging.getLogger()
    for handler in [item for item in root.handlers if getattr(item, _HANDLER_MARK, False)]:
        root.removeHandler(handler)
        handler.close()
    console = logging.StreamHandler(sys.stderr)
    console.setFormatter(logging.Formatter("%(asctime)s %(levelname)-7s %(message)s", "%H:%M:%S"))
    file = RotatingFileHandler(path, maxBytes=2_000_000, backupCount=5, encoding="utf-8")
    file.setFormatter(logging.Formatter("%(asctime)s %(levelname)-7s %(name)s: %(message)s"))
    for handler in (console, file):
        setattr(handler, _HANDLER_MARK, True)
        handler.addFilter(SecretFilter())
        root.addHandler(handler)
    root.setLevel(log_level() if level is None else level)
    # Third-party request internals would repeat what the connector logs.
    for noisy in ("urllib3", "httpx", "openai", "httpcore"):
        logging.getLogger(noisy).setLevel(logging.WARNING)
    return path


def network_summary(environ: "os._Environ[str] | dict[str, str] | None" = None) -> str:
    """Proxy settings as the program sees them (credentials removed)."""
    environ = os.environ if environ is None else environ
    parts = []
    for name in ("WORKBENCH_PROXY", "HTTPS_PROXY", "HTTP_PROXY", "ALL_PROXY", "NO_PROXY"):
        value = environ.get(name) or environ.get(name.lower())
        parts.append(f"{name}={scrub(value) if value else '-'}")
    return ", ".join(parts)
