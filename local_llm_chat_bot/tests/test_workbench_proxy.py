"""WORKBENCH_PROXY in .env replaces a proxy that Windows sets for every
program, for this program only, and is undone when the .env no longer sets it."""

from pathlib import Path
import sys

APP = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(APP), str(APP / "tests")]

import os  # noqa: E402
import tempfile  # noqa: E402
import unittest  # noqa: E402
from unittest.mock import patch  # noqa: E402

import requests  # noqa: E402
from dotenv import load_dotenv  # noqa: E402

from workbench_startup import FarmEnvironment, StartupError  # noqa: E402

COMPANY = "http://rb-proxy-de.bosch.com:8080"
LOCAL = "http://127.0.0.1:3128"
FARM = "https://aoai-farm.bosch-temp.com/api"


class WorkbenchProxy(unittest.TestCase):
    def setUp(self):
        environment = patch.dict(os.environ, {"HTTPS_PROXY": COMPANY}, clear=False)
        environment.start()
        self.addCleanup(environment.stop)
        for name in ("HTTP_PROXY", "http_proxy", "https_proxy", "WORKBENCH_PROXY", "BOSCH_FARM_SUBSCRIPTION_KEY",
                     "BOSCH_FARM_API_KEY", "NO_PROXY", "no_proxy"):
            os.environ.pop(name, None)
        self.folder = Path(tempfile.mkdtemp())
        self.farm = FarmEnvironment()

    def env(self, *lines):
        path = self.folder / ".env"
        path.write_text("\n".join(("BOSCH_FARM_SUBSCRIPTION_KEY=test-key-123456",) + lines) + "\n", encoding="utf-8")
        return path

    def apply(self, path):
        with self.farm.use(path, load_dotenv):
            pass

    def test_dotenv_proxy_replaces_the_windows_proxy_for_requests(self):
        self.apply(self.env(f"WORKBENCH_PROXY={LOCAL}"))
        self.assertEqual((os.environ["HTTPS_PROXY"], os.environ["HTTP_PROXY"]), (LOCAL, LOCAL))
        self.assertEqual(requests.utils.get_environ_proxies(FARM).get("https"), LOCAL)

    def test_without_the_setting_the_windows_proxy_is_used_and_restored(self):
        self.apply(self.env(f"WORKBENCH_PROXY={LOCAL}"))
        self.apply(self.env())
        self.assertEqual(os.environ["HTTPS_PROXY"], COMPANY)
        self.assertNotIn("HTTP_PROXY", os.environ)

    def test_plain_proxy_lines_in_dotenv_still_do_not_override_windows(self):
        self.apply(self.env(f"HTTPS_PROXY={LOCAL}"))
        self.assertEqual(os.environ["HTTPS_PROXY"], COMPANY)

    def test_a_rejected_dotenv_changes_nothing(self):
        self.apply(self.env(f"WORKBENCH_PROXY={LOCAL}"))
        broken = self.folder / "broken.env"
        broken.write_text("WORKBENCH_PROXY=http://other:1\n", encoding="utf-8")  # no key
        with self.assertRaises(StartupError):
            self.apply(broken)
        self.assertEqual((os.environ["HTTPS_PROXY"], os.environ["HTTP_PROXY"]), (LOCAL, LOCAL))

    def test_no_setting_no_change(self):
        self.apply(self.env())
        self.assertEqual(os.environ["HTTPS_PROXY"], COMPANY)
        self.assertNotIn("HTTP_PROXY", os.environ)


if __name__ == "__main__":
    unittest.main()
