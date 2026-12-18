"""Several models in one turn: same evidence, each answer validated, one stored turn."""

from pathlib import Path
import sys

APP = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(APP), str(APP / "tests")]

import json  # noqa: E402
import unittest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
import chat_workbench as w  # noqa: E402
from fixture_support import FixtureEnvironment  # noqa: E402


class MultiModel(unittest.TestCase):
    def setUp(self):
        self.f = FixtureEnvironment().__enter__()
        self.addCleanup(self.f.__exit__, None, None, None)
        self.client = TestClient(w.app, raise_server_exceptions=False)
        self.addCleanup(self.client.close)
        self.post('/api/setup', {'workspace': str(self.f.workspace), 'model': 'gemini-2.5-pro'})
        self.post('/api/codebook/prepare', {'path': str(self.f.rules)})
        self.post('/api/codebook/lock', {})
        self.post('/api/target', {'target': str(self.f.bg_a), 'selected_paths': ['facts.txt']})

    def post(self, path, body, status=200):
        response = self.client.post(path, json=body)
        self.assertEqual(response.status_code, status, response.text)
        return response.json()

    def stream(self, body):
        response = self.client.post('/api/chat/stream', json=body)
        self.assertEqual(response.status_code, 200, response.text)
        events = [json.loads(line[6:]) for line in response.text.splitlines() if line.startswith('data: ')]
        return events

    def test_classification_by_two_models_is_one_turn(self):
        events = self.stream({'question': 'classify', 'require_classification': True,
                              'models': ['gemini-2.5-pro', 'claude-haiku-5-5']})
        statuses = [(e['model'], e['state']) for e in events if e['type'] == 'model_status']
        self.assertIn(('gemini-2.5-pro', 'running'), statuses)
        self.assertIn(('claude-haiku-5-5', 'done'), statuses)
        result = next(e['data'] for e in events if e['type'] == 'result')
        payload = result['multi']
        self.assertEqual(payload['kind'], 'classification')
        self.assertEqual([r['requested_model'] for r in payload['results']], ['gemini-2.5-pro', 'claude-haiku-5-5'])
        for r in payload['results']:
            self.assertTrue(r['ok'], r)
            self.assertEqual(r['classification']['label'], 'Rotationseinheit')
            self.assertGreater(r['usage']['requests'], 0)
            self.assertIn('seconds', r)
        # The two answers are one stored turn; the history shows it as such.
        history = self.client.get('/api/history').json()['history']
        self.assertEqual([item['role'] for item in history], ['user', 'assistant'])
        self.assertEqual(history[1]['multi']['kind'], 'classification')
        self.assertIn('gemini-2.5-pro', history[1]['content'])
        self.assertIn('claude-haiku-5-5', history[1]['content'])
        self.assertFalse(w.MODEL_WORK_IN_PROGRESS.is_set())

    def test_retry_one_model_and_too_many_models(self):
        events = self.stream({'question': 'Explain the motor evidence', 'require_classification': False,
                              'models': ['gemini-2.5-pro']})
        result = next(e['data'] for e in events if e['type'] == 'result')
        self.assertEqual(result['multi']['kind'], 'answer')
        self.assertEqual(len(result['multi']['results']), 1)
        self.assertTrue(result['multi']['results'][0]['answer'])
        response = self.client.post('/api/chat/stream', json={'question': 'x', 'models': ['a', 'b', 'c', 'd', 'e']})
        self.assertEqual(response.status_code, 422)
        self.assertFalse(w.MODEL_WORK_IN_PROGRESS.is_set())


if __name__ == '__main__':
    unittest.main(verbosity=2)
