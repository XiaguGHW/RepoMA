"""The program closes itself after its last page: grace for reloads, never while busy."""

from pathlib import Path
import sys

APP = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(APP), str(APP / "tests")]

import unittest  # noqa: E402

import page_presence as pp  # noqa: E402


class Clock:
    def __init__(self):
        self.now = 1000.0

    def __call__(self):
        return self.now

    def tick(self, seconds, presence):
        """Advance in watchdog steps; return True as soon as the program would close."""
        end = self.now + seconds
        while self.now < end:
            self.now = min(end, self.now + pp.TICK_SECONDS)
            if presence.should_exit():
                return True
        return False


class Presence(unittest.TestCase):
    def setUp(self):
        self.clock, self.busy = Clock(), False
        self.p = pp.Presence(busy=lambda: self.busy, clock=self.clock)

    def test_nothing_happens_before_the_first_page(self):
        self.assertFalse(self.clock.tick(3600, self.p))

    def test_close_page_then_exit_after_grace(self):
        self.p.hello("a")
        self.p.bye("a")
        self.assertFalse(self.clock.tick(pp.GRACE_SECONDS - 4, self.p))
        self.assertTrue(self.clock.tick(6, self.p))

    def test_reload_or_second_start_within_grace_cancels(self):
        self.p.hello("a")
        self.p.bye("a")
        self.assertFalse(self.clock.tick(10, self.p))
        self.p.hello("b")  # reload, or the launcher opened the page again
        for _ in range(20):  # the page keeps saying hello
            self.assertFalse(self.clock.tick(30, self.p))
            self.p.hello("b")

    def test_two_tabs_only_the_last_one_counts(self):
        self.p.hello("a")
        self.p.hello("b")
        self.p.bye("a")
        for _ in range(5):
            self.assertFalse(self.clock.tick(30, self.p))
            self.p.hello("b")
        self.p.bye("b")
        self.assertTrue(self.clock.tick(pp.GRACE_SECONDS + 2, self.p))

    def test_busy_work_finishes_first(self):
        self.p.hello("a")
        self.busy = True
        self.p.bye("a")
        self.assertFalse(self.clock.tick(3600, self.p))
        self.busy = False
        self.assertFalse(self.clock.tick(pp.GRACE_SECONDS - 4, self.p))
        self.assertTrue(self.clock.tick(6, self.p))

    def test_crashed_browser_times_out(self):
        self.p.hello("a")
        self.assertFalse(self.clock.tick(pp.HEARTBEAT_TIMEOUT - 4, self.p))
        self.assertTrue(self.clock.tick(pp.GRACE_SECONDS + 8, self.p))

    def test_sleeping_computer_does_not_close_open_pages(self):
        self.p.hello("a")
        self.assertFalse(self.p.should_exit())
        self.clock.now += 3 * 3600  # laptop lid closed: no ticks, no heartbeats
        self.assertFalse(self.p.should_exit())
        self.assertEqual(self.p.page_count(), 1)

    def test_invalid_ids_and_switch(self):
        self.p.hello("<script>")
        self.assertEqual(self.p.page_count(), 0)
        self.assertFalse(self.clock.tick(3600, self.p))
        import os
        os.environ["WORKBENCH_AUTO_EXIT"] = "0"
        try:
            self.assertFalse(pp.auto_exit_enabled())
        finally:
            del os.environ["WORKBENCH_AUTO_EXIT"]
        self.assertTrue(pp.auto_exit_enabled())


if __name__ == "__main__":
    unittest.main(verbosity=2)
