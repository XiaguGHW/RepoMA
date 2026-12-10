"""Runtime log: console + file, one line per Farm request, full technical
causes of failures, and never keys or proxy passwords."""

from pathlib import Path
import sys

APP = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(APP), str(APP / "tests")]

import logging  # noqa: E402
import os  # noqa: E402
import tempfile  # noqa: E402
import unittest  # noqa: E402
from unittest.mock import patch  # noqa: E402

import requests  # noqa: E402

import llm_connector_with_prompt_caching as connector  # noqa: E402
from fixture_support import FixtureEnvironment  # noqa: E402
from request_runtime import RequestControl, RequestPolicy  # noqa: E402
from workbench_logging import LOG_FILE_NAME, log_level, network_summary, scrub, setup_logging  # noqa: E402

KEY = "secret-subscription-key-1234"


class RuntimeLog(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())
        root = logging.getLogger()
        self.saved = (list(root.handlers), root.level)
        self.addCleanup(self.restore)
        environment = patch.dict(os.environ, {"BOSCH_FARM_SUBSCRIPTION_KEY": KEY})
        environment.start()
        self.addCleanup(environment.stop)
        with patch("sys.stderr", new=open(os.devnull, "w")) as quiet:
            self.addCleanup(quiet.close)
            self.path = setup_logging(self.folder)

    def restore(self):
        root = logging.getLogger()
        for handler in list(root.handlers):
            if handler not in self.saved[0]:
                root.removeHandler(handler)
                handler.close()
        root.setLevel(self.saved[1])

    def text(self):
        for handler in logging.getLogger().handlers:
            handler.flush()
        return self.path.read_text(encoding="utf-8")

    def test_file_is_in_the_state_folder_and_setup_is_idempotent(self):
        self.assertEqual(self.path, self.folder / "logs" / LOG_FILE_NAME)
        setup_logging(self.folder)
        marked = [h for h in logging.getLogger().handlers if getattr(h, "_workbench_handler", False)]
        self.assertEqual(len(marked), 2)

    def test_keys_and_proxy_passwords_never_reach_the_log(self):
        logging.error("key %s via http://alice:pa55@proxy.example:3128 and Subscription-Key: abcdef123", KEY)
        text = self.text()
        self.assertNotIn(KEY, text)
        self.assertNotIn("pa55", text)
        self.assertNotIn("alice", text)
        self.assertIn("http://***@proxy.example:3128", text)
        self.assertEqual(scrub("https://u@host"), "https://***@host")

    def test_network_summary_and_level(self):
        summary = network_summary({"HTTPS_PROXY": "http://bob:pw@rb-proxy:8080", "no_proxy": "localhost"})
        self.assertEqual(summary, "WORKBENCH_PROXY=-, HTTPS_PROXY=http://***@rb-proxy:8080, HTTP_PROXY=-, ALL_PROXY=-, NO_PROXY=localhost")
        self.assertEqual((log_level({"WORKBENCH_LOG_LEVEL": "debug"}), log_level({"WORKBENCH_LOG_LEVEL": "x"})),
                         (logging.DEBUG, logging.INFO))

    def llm(self):
        llm = connector.LLMConnector("gemini-2.5-pro", KEY)
        llm.request_control = RequestControl(RequestPolicy(attempts=2, backoff=0))
        return llm

    def test_proxy_failure_is_logged_with_its_full_cause_per_attempt(self):
        cause = requests.exceptions.ProxyError(
            "HTTPSConnectionPool(host='farm', port=443): Max retries exceeded (Caused by ProxyError("
            "'Unable to connect to proxy', OSError('Tunnel connection failed: 407 Proxy Authentication Required')))")
        with patch.object(connector.requests, "post", side_effect=cause):
            answer = self.llm().ask_about_files([], "q")
        self.assertEqual(answer, "Error after 2 attempts: ProxyError")  # the page keeps its short message
        text = self.text()
        self.assertIn("Farm gemini-2.5-pro generateContent: attempt 1/2 failed: ProxyError", text)
        self.assertIn("attempt 2/2 failed", text)
        self.assertIn("407 Proxy Authentication Required", text)

    def test_success_and_http_errors_write_one_line_each(self):
        with FixtureEnvironment() as fixture:
            os.environ["BOSCH_FARM_SUBSCRIPTION_KEY"] = KEY
            self.assertTrue(self.llm().ask_about_files([], "Answer briefly"))
            fixture.refuse_stream = True
            os.environ["WORKBENCH_FARM_STREAMING"] = "1"
            try:
                self.llm().ask_about_files([], "Answer briefly", stream=True)
            finally:
                os.environ.pop("WORKBENCH_FARM_STREAMING")
        text = self.text()
        self.assertRegex(text, r"Farm gemini-2\.5-pro generateContent: OK after [\d.]+ s \(tokens in \d+, out \d+\)")
        self.assertIn("Farm gemini-2.5-pro streamGenerateContent: HTTP 404", text)
        self.assertIn("Streaming refused by gemini-2.5-pro", text)
        self.assertNotIn("Answer briefly", text)  # prompts are never logged


if __name__ == "__main__":
    unittest.main()
