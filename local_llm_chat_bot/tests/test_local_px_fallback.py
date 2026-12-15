"""When the configured proxy answers HTTP 407 (company proxy that needs Windows
authentication) and the local Px proxy of the RB Local Proxy Manager runs,
the connector switches to Px for the rest of the run and sends the request
once more.  It never overrides WORKBENCH_PROXY and does nothing without Px."""

from pathlib import Path
import sys

APP = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(APP), str(APP / "tests")]

import http.client  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
import threading  # noqa: E402
import unittest  # noqa: E402
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer  # noqa: E402
from unittest import mock  # noqa: E402
from urllib.parse import urlsplit  # noqa: E402

import llm_connector_with_prompt_caching as connector_module  # noqa: E402
from llm_connector_with_prompt_caching import LLMConnector  # noqa: E402

GEMINI_REPLY = {"candidates": [{"content": {"parts": [{"text": "pong"}]}, "finishReason": "STOP"}],
                "usageMetadata": {"promptTokenCount": 3, "candidatesTokenCount": 1, "totalTokenCount": 4}}
OPENAI_REPLY = {"id": "x", "object": "chat.completion", "created": 0, "model": "gpt-4o",
                "choices": [{"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": "pong"}}],
                "usage": {"prompt_tokens": 3, "completion_tokens": 1, "total_tokens": 4}}


def serve(handler):
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


class Farm(BaseHTTPRequestHandler):
    calls: list = []

    def do_POST(self):
        self.rfile.read(int(self.headers.get("Content-Length", 0)))
        Farm.calls.append(self.path)
        body = json.dumps(OPENAI_REPLY if "/chat/completions" in self.path else GEMINI_REPLY).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


class CompanyProxy(BaseHTTPRequestHandler):
    """Answers every request with 407, like rb-proxy for Python programs."""
    hits = 0

    def do_POST(self):
        CompanyProxy.hits += 1
        self.rfile.read(int(self.headers.get("Content-Length", 0)))
        body = b"Proxy Authentication Required"
        self.send_response(407)
        self.send_header("Proxy-Authenticate", "Negotiate")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


class Px(BaseHTTPRequestHandler):
    """A forwarding proxy for absolute-form http:// requests."""
    hits = 0

    def do_POST(self):
        Px.hits += 1
        target = urlsplit(self.path)
        data = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        headers = {name: value for name, value in self.headers.items()
                   if name.lower() not in {"proxy-connection", "connection", "host"}}
        upstream = http.client.HTTPConnection(target.hostname, target.port, timeout=10)
        upstream.request("POST", target.path + ("?" + target.query if target.query else ""), data, headers)
        reply = upstream.getresponse()
        body = reply.read()
        self.send_response(reply.status)
        self.send_header("Content-Type", reply.getheader("Content-Type", "application/json"))
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
        upstream.close()

    def log_message(self, *args):
        pass


class LocalPxFallback(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.farm, cls.company, cls.px = serve(Farm), serve(CompanyProxy), serve(Px)
        cls.base = f"http://127.0.0.1:{cls.farm.server_port}/api"

    @classmethod
    def tearDownClass(cls):
        for server in (cls.farm, cls.company, cls.px):
            server.shutdown()
            server.server_close()

    def setUp(self):
        Farm.calls, CompanyProxy.hits, Px.hits = [], 0, 0
        company = f"http://127.0.0.1:{self.company.server_port}"
        env = {name: "" for name in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy",
                                     "NO_PROXY", "no_proxy", "ALL_PROXY", "all_proxy", "WORKBENCH_PROXY")}
        env.update({"HTTP_PROXY": company, "HTTPS_PROXY": company, "WORKBENCH_FARM_STREAMING": "0"})
        patcher = mock.patch.dict(os.environ, env)
        patcher.start()
        self.addCleanup(patcher.stop)
        for name in [name for name, value in env.items() if not value]:
            os.environ.pop(name, None)
        address = mock.patch.object(connector_module, "LOCAL_PX_ADDRESS", ("127.0.0.1", self.px.server_port))
        address.start()
        self.addCleanup(address.stop)
        connector_module._local_proxy.clear()
        self.addCleanup(connector_module._local_proxy.clear)

    def ask(self, model="gemini-2.5-flash"):
        return LLMConnector(model, "test-key", base_url=self.base).analyze_documents([], "ping")

    def test_407_switches_to_px_once_and_stays_there(self):
        with self.assertLogs(level="WARNING") as logs:
            self.assertEqual(self.ask(), "pong")
        self.assertEqual((CompanyProxy.hits, Px.hits, len(Farm.calls)), (1, 1, 1))
        self.assertTrue(any("using the local Px proxy" in line for line in logs.output))
        self.assertEqual(self.ask(), "pong")
        self.assertEqual((CompanyProxy.hits, Px.hits, len(Farm.calls)), (1, 2, 2))

    def test_openai_compatible_models_switch_too(self):
        self.assertEqual(self.ask("gpt-4o"), "pong")
        self.assertEqual((CompanyProxy.hits, Px.hits), (1, 1))
        self.assertIn("/openai/deployments/gpt-4o/chat/completions", Farm.calls[0])

    def test_endpoint_per_model_family(self):
        for model, path in (("llama-3.3-70b-instruct-maas", "/google/v1/endpoints/llama-3.3-70b-instruct-maas/openapi"),
                            ("meta/llama-3.3-70b-instruct-maas", "/google/v1/endpoints/llama-3.3-70b-instruct-maas/openapi"),
                            ("glm-5.2", "/providers/bosch/msp/glm-5.2/v1"),
                            ("qwen3.8-27b", "/providers/bosch/msp/qwen3.8-27b/v1"),
                            ("gpt-5-mini", "/openai/deployments/gpt-5-mini")):
            Farm.calls = []
            self.assertEqual(self.ask(model), "pong")
            self.assertTrue(Farm.calls[0].startswith(f"/api{path}/chat/completions"), (model, Farm.calls[0]))
            self.assertEqual("api-version=" in Farm.calls[0], path.startswith("/openai/"), Farm.calls[0])

    def test_no_switch_without_px(self):
        connector_module.LOCAL_PX_ADDRESS = ("127.0.0.1", 9)  # nothing listens; restored by the patcher
        answer = self.ask()
        self.assertIn("407", answer)
        self.assertEqual((Px.hits, len(Farm.calls)), (0, 0))
        self.assertIsNone(connector_module.local_proxy())

    def test_workbench_proxy_is_never_overridden(self):
        os.environ["WORKBENCH_PROXY"] = os.environ["HTTPS_PROXY"]
        self.assertIn("407", self.ask())
        self.assertEqual(Px.hits, 0)

    def test_px_itself_answering_407_is_not_retried(self):
        px = f"http://127.0.0.1:{self.company.server_port}"
        connector_module.LOCAL_PX_ADDRESS = ("127.0.0.1", self.company.server_port)
        os.environ.update({"HTTP_PROXY": px, "HTTPS_PROXY": px})
        self.assertIn("407", self.ask())
        self.assertEqual(CompanyProxy.hits, 1)

    def test_proxy_error_chain_is_recognised(self):
        try:
            try:
                raise OSError("Tunnel connection failed: 407 Proxy Authentication Required")
            except OSError as inner:
                raise ConnectionError("Unable to connect to proxy") from inner
        except ConnectionError as exc:
            self.assertTrue(connector_module.proxy_auth_refused(exc))
        self.assertFalse(connector_module.proxy_auth_refused(ConnectionError("Connection refused")))


if __name__ == "__main__":
    unittest.main(verbosity=2)
