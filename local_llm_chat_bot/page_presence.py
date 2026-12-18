"""Close the program when its web pages are gone.

Each open page says hello every ~30 s and sends "bye" when it is closed.
When no page is left, the program waits a short grace time (a reload sends
a new hello within it) and exits - never while a model request, rule job or
batch run is still working.  A page that vanished without "bye" (browser
crash) times out after HEARTBEAT_TIMEOUT.  Until the first page has
connected nothing happens, so --no-browser starts and scripts are not cut
short.  WORKBENCH_AUTO_EXIT=0 switches the whole mechanism off.
"""

from __future__ import annotations

import logging
import os
import threading
import time
from typing import Callable

GRACE_SECONDS = 30.0  # after the last page closed (reload, second tab, double-click on the launcher)
try:  # shorter only for tests
    GRACE_SECONDS = max(1.0, float(os.environ.get("WORKBENCH_EXIT_GRACE", GRACE_SECONDS)))
except ValueError:
    pass
HEARTBEAT_TIMEOUT = 180.0  # a page that stopped saying hello (browsers slow timers in background tabs)
TICK_SECONDS = 2.0
SLEEP_GAP = 30.0  # a longer pause between ticks means the computer slept: pages get a fresh start


def auto_exit_enabled() -> bool:
    return os.environ.get("WORKBENCH_AUTO_EXIT", "1").strip().lower() not in ("0", "false", "no", "off")


class Presence:
    def __init__(self, busy: Callable[[], bool] = lambda: False, clock: Callable[[], float] = time.monotonic,
                 grace: float = GRACE_SECONDS, heartbeat_timeout: float = HEARTBEAT_TIMEOUT) -> None:
        self.busy, self.clock = busy, clock
        self.grace, self.heartbeat_timeout = grace, heartbeat_timeout
        self.lock = threading.Lock()
        self.pages: dict[str, float] = {}
        self.seen_any = False
        self.closing = False
        self.last_gone: float | None = None  # when the last page left (bye or timeout)
        self.last_busy: float | None = None
        self.last_tick: float | None = None

    @staticmethod
    def _page_id(value: object) -> str:
        text = str(value or "").strip()
        return text[:80] if text.replace("-", "").isalnum() else ""

    def hello(self, page_id: object) -> None:
        page = self._page_id(page_id)
        if not page:
            return
        with self.lock:
            self.pages[page] = self.clock()
            self.seen_any = True

    def bye(self, page_id: object) -> None:
        page = self._page_id(page_id)
        with self.lock:
            if self.pages.pop(page, None) is not None and not self.pages:
                self.last_gone = self.clock()

    def should_exit(self) -> bool:
        """One watchdog tick: True when the program should close now."""
        now = self.clock()
        with self.lock:
            if self.closing:
                return True
            if self.last_tick is not None and now - self.last_tick > SLEEP_GAP:
                # The computer slept: no heartbeat could arrive; give open pages a fresh start.
                self.pages = {page: now for page in self.pages}
                if self.last_gone is not None:
                    self.last_gone = now
            self.last_tick = now
            for page, seen in list(self.pages.items()):
                if now - seen > self.heartbeat_timeout:
                    del self.pages[page]
                    if not self.pages:
                        self.last_gone = seen + self.heartbeat_timeout
            if self.pages or not self.seen_any:
                return False
        if self.busy():
            self.last_busy = now
            return False
        since = max(value for value in (self.last_gone, self.last_busy, 0.0) if value is not None)
        return now - since >= self.grace

    def page_count(self) -> int:
        with self.lock:
            return len(self.pages)


def watch(presence: Presence, stop: Callable[[], None]) -> threading.Thread:
    """Background check every TICK_SECONDS; calls ``stop`` once when the program should close."""
    def loop() -> None:
        while True:
            time.sleep(TICK_SECONDS)
            try:
                if presence.should_exit():
                    presence.closing = True
                    logging.info("All pages of the program are closed and nothing is running: closing.")
                    stop()
                    return
            except Exception:  # never let the watchdog take the program down
                logging.exception("Page watchdog failed")
    thread = threading.Thread(target=loop, name="page-watchdog", daemon=True)
    thread.start()
    return thread
