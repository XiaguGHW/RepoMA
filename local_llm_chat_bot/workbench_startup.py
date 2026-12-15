"""Standard-library bootstrap; help and dependency recovery work before app imports."""
from __future__ import annotations

import argparse
from collections.abc import Callable, Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, field
import importlib.util
import json
import os
from pathlib import Path
import shlex
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
import webbrowser


APP_DIRECTORY = Path(__file__).resolve().parent
HOST = '127.0.0.1'
RECOVERY = {
    'startup.env_missing': 'Configuration file not found: {path}. Create it or restart with --env-file "PATH". Keep credentials out of command arguments.',
    'startup.env_unreadable': 'Cannot read configuration: {path}. Check file permissions and UTF-8 encoding, then retry.',
    'startup.key_missing': 'No Farm key was loaded from {path} or the process environment. Set BOSCH_FARM_SUBSCRIPTION_KEY (or BOSCH_FARM_API_KEY) in that file, then retry.',
    'startup.state_unwritable': 'Cannot write application state in {path}. Check permissions, free disk space and file locks, or move the complete program folder to a writable location and restart. Do not use the BG source folder.',
    'startup.state_fixed': 'The GUI stores state in {path}. Remove state_dir from the request; move the complete program folder if that location is not writable.',
    'startup.port_busy': 'Cannot listen on 127.0.0.1:{port}. If Workbench is already running, open http://127.0.0.1:{port}. Otherwise choose another port with --port 8877. Keep the existing instance running unless you intend to close it.',
    'startup.server_failed': 'Workbench could not start on 127.0.0.1:{port}. Check the server error above, reuse an existing Workbench instance, or restart with another --port.',
    'startup.endpoint_invalid': 'BOSCH_FARM_BASE_URL in {path} or the process environment is invalid. Use an HTTP(S) URL without embedded credentials, then retry.',
}


class StartupError(RuntimeError):
    def __init__(self, code: str, **params: object):
        self.code = code
        self.params = params
        super().__init__(RECOVERY[code].format(**params))


@dataclass(frozen=True)
class StartupConfig:
    env_file: Path = field(default_factory=lambda: APP_DIRECTORY / '.env')
    env_explicit: bool = False
    port: int = 8765
    # Only the command line turns this on, so tests and embedded use never open a browser.
    open_browser: bool = False


def port_number(value: str) -> int:
    try:
        port = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError('port must be an integer from 1 to 65535') from exc
    if not 1 <= port <= 65535:
        raise argparse.ArgumentTypeError('port must be an integer from 1 to 65535')
    return port


def parse_options(argv: Sequence[str] | None = None) -> StartupConfig:
    parser = argparse.ArgumentParser(description='Local Bosch Workbench (127.0.0.1 only). Python 3.10+ is required.')
    parser.add_argument('--env-file', metavar='PATH', help='UTF-8 Farm configuration; default: .env beside the program. Relative paths use the launch directory.')
    parser.add_argument('--port', type=port_number, default=8765, help='local TCP port, default: 8765')
    parser.add_argument('--no-browser', action='store_true', help='do not open the browser automatically')
    args = parser.parse_args(argv)
    if args.env_file is not None and not args.env_file.strip():
        parser.error('--env-file must not be empty')
    try:
        path = Path(args.env_file).expanduser().resolve() if args.env_file is not None else APP_DIRECTORY / '.env'
    except (OSError, ValueError):
        parser.error('cannot resolve --env-file; use a valid file path')
    return StartupConfig(env_file=path, env_explicit=args.env_file is not None, port=args.port,
                         open_browser=not args.no_browser)


def install_command() -> str:
    args = [sys.executable, '-m', 'pip', 'install', '-r', str(APP_DIRECTORY / 'requirements.txt')]
    return '& ' + subprocess.list2cmdline(args) if os.name == 'nt' else shlex.join(args)


def check_dependencies() -> None:
    if sys.version_info < (3, 10):
        raise RuntimeError('Python 3.10 or newer is required. Install and select that interpreter, then run:\n'
                           'python -m pip install -r "' + str(APP_DIRECTORY / 'requirements.txt') + '"')
    packages = {'fastapi': 'fastapi', 'uvicorn': 'uvicorn', 'pydantic': 'pydantic', 'dotenv': 'python-dotenv',
                'requests': 'requests', 'openai': 'openai', 'fitz': 'PyMuPDF', 'PIL': 'Pillow',
                'pytesseract': 'pytesseract', 'openpyxl': 'openpyxl', 'docx': 'python-docx'}
    missing = [package for module, package in packages.items() if importlib.util.find_spec(module) is None]
    if missing:
        raise RuntimeError('Missing Python packages: ' + ', '.join(missing) + '\nInstall into this Python environment:\n' + install_command())
    broken = []
    for module, package in packages.items():
        try:
            importlib.import_module(module)
        except Exception as exc:
            broken.append(f'{package} ({type(exc).__name__})')
    if broken:
        raise RuntimeError('Cannot load Python packages: ' + ', '.join(broken) +
                           '\nRepair this Python environment:\n' + install_command())


def bootstrap() -> StartupConfig:
    config = parse_options()  # Unknown options/help must work even without dependencies.
    try:
        check_dependencies()
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(1) from None
    return config


@dataclass(frozen=True)
class FarmSettings:
    """Bosch Farm settings read without changing the process environment."""
    key: str
    # Process variables plus .env values the process does not set itself
    # (process variables keep precedence, as with load_dotenv(override=False)).
    values: dict[str, str]


PROXY_SETTING = 'WORKBENCH_PROXY'
PROXY_VARIABLES = ('HTTPS_PROXY', 'HTTP_PROXY', 'https_proxy', 'http_proxy')


class FarmEnvironment:
    """Track only dotenv-added values; external process variables keep precedence.

    One deliberate exception: ``WORKBENCH_PROXY`` (in .env or the process)
    replaces HTTPS_PROXY/HTTP_PROXY for this program, also when Windows sets
    them for every program (e.g. a company proxy that needs authentication,
    while a local authenticating proxy such as http://127.0.0.1:3128 works).
    The replaced values are restored before the next .env is applied.
    """
    def __init__(self) -> None:
        self._loaded: dict[str, str] = {}
        self._replaced: dict[str, str | None] = {}  # proxy variable -> value before WORKBENCH_PROXY

    @staticmethod
    def _restore(replaced: dict[str, str | None]) -> None:
        for name, original in replaced.items():
            if original is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = original

    @staticmethod
    def _apply_proxy() -> dict[str, str | None]:
        proxy = (os.environ.get(PROXY_SETTING) or '').strip()
        if not proxy:
            return {}
        replaced: dict[str, str | None] = {}
        if proxy.lower() in ('direct', 'none', 'off'):
            # No proxy at all, also not the one Windows sets for every program.
            for name in PROXY_VARIABLES:
                if name in os.environ:
                    replaced[name] = os.environ.pop(name)
            for name in ('NO_PROXY', 'no_proxy'):
                replaced.setdefault(name, os.environ.get(name))
                os.environ[name] = '*'
            return replaced
        for name in PROXY_VARIABLES:
            if name.isupper() or name in os.environ:  # lower-case only where already used
                replaced[name] = os.environ.get(name)
                os.environ[name] = proxy
        return replaced

    def peek(self, path: Path, reader: Callable[..., dict[str, str | None]], *,
             explicit: bool = False) -> FarmSettings:
        """What a fresh use() of this .env would see, without touching os.environ.

        Safe while a model call runs: that call reads the Farm URL and proxy
        settings from os.environ, which use() rewrites temporarily.  Same checks
        and errors as use().
        """
        external = {name: value for name, value in os.environ.items() if self._loaded.get(name) != value}
        if explicit and not path.is_file():
            raise StartupError('startup.env_missing', path=path)
        if path.exists() and not path.is_file():
            raise StartupError('startup.env_unreadable', path=path)
        try:
            from_file = reader(path, encoding='utf-8-sig') if path.is_file() else {}
        except (OSError, UnicodeError):
            raise StartupError('startup.env_unreadable', path=path) from None
        values = {name: value for name, value in from_file.items() if value is not None and name not in external}
        values.update(external)
        key = values.get('BOSCH_FARM_SUBSCRIPTION_KEY') or values.get('BOSCH_FARM_API_KEY')
        if not key or not key.strip():
            raise StartupError('startup.key_missing', path=path)
        return FarmSettings(key, values)

    @contextmanager
    def use(self, path: Path, loader: Callable[..., object], *, explicit: bool = False,
            commit: bool = True) -> Iterator[str]:
        # The app holds its shared lock while this context is active. A rejected
        # setup/probe cannot change the endpoint/key of an existing session.
        snapshot = dict(os.environ)
        previous = self._loaded.copy()
        previous_replaced = self._replaced.copy()
        succeeded = False
        try:
            self._restore(previous_replaced)
            for name, value in previous.items():
                if os.environ.get(name) == value:
                    os.environ.pop(name, None)
            before = dict(os.environ)
            try:
                if explicit and not path.is_file():
                    raise StartupError('startup.env_missing', path=path)
                if path.exists() and not path.is_file():
                    raise StartupError('startup.env_unreadable', path=path)
                loader(path, override=False, encoding='utf-8-sig')
            except (OSError, UnicodeError):
                raise StartupError('startup.env_unreadable', path=path) from None
            key = os.getenv('BOSCH_FARM_SUBSCRIPTION_KEY') or os.getenv('BOSCH_FARM_API_KEY')
            if not key or not key.strip():
                raise StartupError('startup.key_missing', path=path)
            replaced = self._apply_proxy()
            yield key
            if commit:
                self._loaded = {name: value for name, value in os.environ.items()
                                if name not in before and name not in replaced}
                self._replaced = {name: original for name, original in replaced.items() if original is not None}
                # A variable that only WORKBENCH_PROXY created is removed like a .env value.
                self._loaded.update({name: os.environ[name] for name, original in replaced.items() if original is None})
                succeeded = True
        finally:
            if not succeeded:
                os.environ.clear()
                os.environ.update(snapshot)
                self._loaded = previous
                self._replaced = previous_replaced


def check_state_directory(path: Path) -> None:
    probe: Path | None = None
    replaced: Path | None = None
    try:
        path.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=path, prefix='.write-check-', delete=False) as handle:
            probe = Path(handle.name)
            handle.write(b'workbench')
            handle.flush()
        replaced = probe.with_suffix('.replace')
        os.replace(probe, replaced)
        replaced.unlink()
    except OSError:
        raise StartupError('startup.state_unwritable', path=path) from None
    finally:
        for temporary in (probe, replaced):
            if temporary is not None:
                try:
                    temporary.unlink(missing_ok=True)
                except OSError:
                    pass


def check_port(port: int) -> None:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
            if os.name == 'nt' and hasattr(socket, 'SO_EXCLUSIVEADDRUSE'):
                listener.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            else:
                listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            listener.bind((HOST, port))
    except OSError:
        raise StartupError('startup.port_busy', port=port) from None


def workbench_url(port: int) -> str:
    return f'http://{HOST}:{port}'


def running_workbench(port: int, timeout: float = 1.5) -> bool:
    """True when a Workbench (not another program) already answers on this port."""
    try:
        with urllib.request.urlopen(workbench_url(port) + '/api/settings', timeout=timeout) as response:
            data = json.loads(response.read().decode('utf-8'))
        return isinstance(data, dict) and {'workspace', 'session', 'model'} <= set(data)
    except Exception:
        return False


def open_browser_when_ready(port: int, timeout: float = 30.0, opener=webbrowser.open) -> threading.Thread:
    """Open the page once the local server accepts connections (one-click start)."""
    def wait_and_open() -> None:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            try:
                with socket.create_connection((HOST, port), timeout=0.5):
                    break
            except OSError:
                time.sleep(0.2)
        else:
            return
        opener(workbench_url(port))
    thread = threading.Thread(target=wait_and_open, name='open-browser', daemon=True)
    thread.start()
    return thread
