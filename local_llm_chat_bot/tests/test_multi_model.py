"""Several models in one turn: same evidence, each answer validated, one stored turn."""

from pathlib import Path
import sys

APP = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(APP), str(APP / "tests")]

import json  # noqa: E402
import unittest  # noqa: E402
from unittest.mock import patch  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
import chat_workbench as w  # noqa: E402
from fixture_support import FixtureEnvironment  # noqa: E402
from llm_connector_with_prompt_caching import LLMConnector  # noqa: E402
from request_runtime import proxy_idle_text  # noqa: E402

CLAUDE_CALL = LLMConnector._call_claude


def slow_unless_fast(connector, *args, **kwargs):
    """Claude runs into the proxy's time limit unless it is asked with less thinking."""
    if connector._fast:
        return CLAUDE_CALL(connector, *args, **kwargs)
    connector.last_status = None
    connector._begin_usage_attempt()
    return proxy_idle_text(31)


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

    def test_timeout_is_repeated_with_less_thinking_and_said_so(self):
        with patch.object(LLMConnector, '_call_claude', slow_unless_fast):
            body = {'question': 'classify', 'require_classification': True, 'models': ['gemini-2.5-pro', 'claude-sonnet-5-5']}
            events = self.stream(body)
            states = [e['state'] for e in events if e['type'] == 'model_status' and e['model'] == 'claude-sonnet-5-5']
            self.assertEqual(states, ['running', 'retrying', 'done'])
            results = next(e['data'] for e in events if e['type'] == 'result')['multi']['results']
            self.assertEqual([r.get('fast', False) for r in results], [False, True])
            self.assertEqual(results[1]['classification']['label'], 'Rotationseinheit')
            # Later in the same chat this model is asked with less thinking at once, also as the single model.
            events = self.stream(body)
            self.assertNotIn('retrying', [e.get('state') for e in events])
            self.post('/api/model', {'model': 'claude-sonnet-5-5'})
            events = self.stream({'question': 'classify', 'require_classification': True})
            result = next(e['data'] for e in events if e['type'] == 'result')
            self.assertTrue(result['fast'])
            self.assertNotIn('progress.timeout_retry', json.dumps(events))
            self.assertTrue(self.client.get('/api/history').json()['history'][-1]['card']['fast'])  # after a reload
            # A new chat starts with the normal setting again.
            self.post('/api/session/new', {})
            events = self.stream({'question': 'Explain a gripper', 'require_classification': False})
            self.assertIn('progress.timeout_retry', json.dumps(events))
        self.assertNotIn('fast', next(e['data'] for e in self.stream({'question': 'Explain', 'models': ['gemini-2.5-pro']})
                                      if e['type'] == 'result')['multi']['results'][0])


    def test_export_holds_everything_the_page_shows(self):
        self.post('/api/language', {'language': 'en'})
        with patch.object(LLMConnector, '_call_claude', slow_unless_fast):
            self.stream({'question': 'classify', 'require_classification': True, 'models': ['gemini-2.5-pro', 'claude-sonnet-5-5']})
        self.post('/api/chat', {'question': 'classify again'})
        shown = self.client.get('/api/history').json()['history']
        self.assertNotIn('answered', shown[3])  # only for the export
        text = self.post('/api/export/session', {})['content']
        self.assertIn('BG_A', text)
        self.assertIn('  - facts.txt', text)
        self.assertIn('| gemini-2.5-pro | Rotationseinheit |', text)
        self.assertIn('2 of 2 models: Rotationseinheit', text)
        first, second = text.split('#### claude-sonnet-5-5')[0], text.split('#### claude-sonnet-5-5')[1]
        results = [entry['classification'] for entry in shown[1]['multi']['results']] + [shown[3]['card']['classification']]
        for part, result in zip((first, second, text.split('classify again')[1]), results):
            self.assertRegex(part, r'\*.+ · [\d.]+ s · Token \d+ / \d+ · ')
            for value in (*(item['text'] for item in result.get('reasons') or []), *result['evidence_labels'],
                          *result['uncertainties'], *result['codebook_rule_ids']):
                self.assertIn(value, part)
        self.assertIn(w.ui_message({'language': 'en'}, 'answer.fast_note'), second)
        rules = text.split('## Rules cited, original text')[1]
        profile = self.client.get('/api/codebook').json()['draft']
        wording = {rule['id']: rule['text'] for rule in profile['global_rules']}
        for rule in {rule for result in results for rule in result['codebook_rule_ids']}:
            self.assertEqual(rules.count(f'**{rule}**'), 1)
            self.assertIn(wording[rule].splitlines()[0], rules)
        self.assertNotRegex(text, r'T\d\d:\d\d:\d\d\+00:00')  # local time

    def test_export_of_a_failed_model_and_of_a_chat_from_an_older_version(self):
        state = w.session()['state']
        failed = {'model': 'm-1', 'ok': False, 'error': 'no connection', 'seconds': 2.0, 'usage': {}}
        state.add_turn('assistant', 'short', multi={'kind': 'classification', 'results': [failed]})
        state.add_turn('user', 'old question')
        state.add_turn('assistant', 'old answer')
        text = self.post('/api/export/session', {})['content']
        self.assertIn('no connection', text)
        self.assertIn('old answer', text)


if __name__ == '__main__':
    unittest.main(verbosity=2)
