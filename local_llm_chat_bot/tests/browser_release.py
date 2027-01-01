"""Strict synthetic browser regressions. Run directly; failures exit nonzero."""

import json
import os
from pathlib import Path
import socket
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import uvicorn
import chat_workbench as w
from fixture_support import FixtureEnvironment
from playwright.sync_api import sync_playwright


OUTPUT = Path(
    os.getenv("WORKBENCH_TEST_OUTPUT") or tempfile.mkdtemp(prefix="workbench-browser-")
)
CHECKS = []


# The page asks with in-page dialogs (#appconfirm), never native ones. Like the
# native handler, tests answer them automatically: window.__appDialogAuto is
# 'accept' (default), 'dismiss', or '' to answer by hand.
AUTO_APP_DIALOGS = """
window.__appDialogAuto = 'accept';
new MutationObserver(() => {
  const box = document.getElementById('appconfirm');
  if (!box || !window.__appDialogAuto || box.dataset.answered) return;
  box.dataset.answered = '1';
  const button = box.querySelector(window.__appDialogAuto === 'accept' ? '#appconfirmok' : '#appconfirmcancel')
    || box.querySelector('#appconfirmok');
  setTimeout(() => button && button.click(), 0);
}).observe(document, {childList: true, subtree: true});
"""


def auto_app_dialogs(page):
    page.add_init_script(AUTO_APP_DIALOGS)


class BrowserRelease(unittest.TestCase):
    def setUp(self):
        self.stage = self._testMethodName
        self.f = FixtureEnvironment().__enter__()
        self.addCleanup(self.f.__exit__, None, None, None)
        sock = socket.socket()
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        self.addCleanup(sock.close)
        self.server = uvicorn.Server(uvicorn.Config(w.app, log_level="error"))
        self.thread = threading.Thread(
            target=self.server.run, kwargs={"sockets": [sock]}, daemon=True
        )
        self.thread.start()
        self.addCleanup(self.stop_server)
        deadline = time.monotonic() + 10
        while not self.server.started and time.monotonic() < deadline:
            time.sleep(0.05)
        self.assertTrue(self.server.started, "fixture server did not start")
        runtime = sync_playwright().start()
        self.addCleanup(runtime.stop)
        options = {"headless": True}
        if os.getenv("WORKBENCH_CHROMIUM_EXECUTABLE"):
            options["executable_path"] = os.environ["WORKBENCH_CHROMIUM_EXECUTABLE"]
        self.browser = runtime.chromium.launch(**options)
        self.addCleanup(self.browser.close)
        self.page = self.browser.new_page(viewport={"width": 1440, "height": 1000})
        self.page.set_default_timeout(8000)
        self.page.set_default_navigation_timeout(10000)
        self.errors, self.warnings = [], []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))
        self.page.on(
            "console",
            lambda msg: (
                self.warnings.append(msg.text) if msg.type == "warning" else None
            ),
        )
        self.handle_dialog = lambda dialog: (
                dialog.accept("gemini-2.5-pro")
                if dialog.type == "prompt"
                else dialog.accept()
            )
        self.page.on('dialog', self.handle_dialog)
        auto_app_dialogs(self.page)
        self.page.goto(f"http://127.0.0.1:{port}")
        self.page.wait_for_function('typeof materialDraftDirty !== "undefined"')
        self.open_workspace()

    def stop_server(self):
        self.server.should_exit = True
        self.thread.join(timeout=10)

    def tearDown(self):
        self.assertEqual(self.errors, [], "browser page errors")
        self.assertEqual(
            [v for v in self.warnings if "Unknown UI translation key" in v], []
        )

    def completed(self, stage):
        CHECKS.append(
            {"test": self._testMethodName, "stage": stage, "status": "passed"}
        )

    def button(self, handler, root=""):
        return self.page.locator(f'{root} button[onclick="{handler}"]')

    def close_drawer(self):
        self.button("dismissContextDrawer()", ".context-drawer-head").click()

    def open_drawer(self, kind):
        if kind == "workspace":
            # No visible chooser any more: the session folder is automatic.
            self.page.evaluate("openContextDrawer('workspace')")
        elif self.page.viewport_size['width'] < 1180 and kind in {'materials', 'rules'}:
            self.page.locator('#contextshortcut-' + kind).click()
        else:
            self.page.locator(
                f".context-card[onclick=\"openContextDrawer('{kind}')\"]"
            ).click()

    def open_workspace(self):
        """The page opens its automatic session by itself; (re)open it deterministically."""
        try:
            self.page.wait_for_function(
                "document.getElementById('setupmsg').textContent === t('workspace.opened')", timeout=8000)
        except Exception:
            pass
        self.page.evaluate("() => setup()")
        self.page.wait_for_function(
            "document.getElementById('setupmsg').textContent === t('workspace.opened')"
        )
        self.auto_workspace = Path(self.page.evaluate("lastStatusSnapshot.workspace"))

    def language(self, language):
        self.page.select_option("#language", language)
        self.page.evaluate("languageSave")
        self.page.wait_for_function(
            "(l)=>document.documentElement.lang===l", arg=language
        )

    def rule_model(self, model):
        """Pick a listed model, or "other" and type the ID."""
        listed = self.page.eval_on_selector_all("#rulemodelselect option", "els => els.map(e => e.value)")
        if model in listed:
            self.page.select_option("#rulemodelselect", model)
            return
        self.page.select_option("#rulemodelselect", "__custom__")
        self.page.locator("#rulemodel").fill(model)
        self.page.locator("#rulemodelconfirm").click()

    def prepare_rules(self, path=None, model="gemini-2.5-pro"):
        self.open_drawer("rules")
        self.page.locator("#contextcodebookpath").fill(str(path or self.f.rules))
        # The rule-parsing model is an in-page list with "other" for a typed ID.
        self.rule_model(model)
        self.button("contextSyncRule();prepareCodebook()").click()
        # The review opens beside the rules drawer, which stays open.
        self.page.wait_for_function('lastCodebookWorkspaceProfile?.status === "draft"')

    def lock_rules(self):
        label = self.page.evaluate("t('rulews.lock_action')")
        self.page.get_by_role("button", name=label, exact=True).click()
        # Locking asks for confirmation in the page itself, not a browser dialog;
        # the test watcher answers it (see AUTO_APP_DIALOGS).
        # The review closes after locking; the rules drawer stays.
        self.page.wait_for_function('lastCodebookProfile?.status === "locked" && !document.getElementById("chat").classList.contains("codebook-workspace")')
        self.close_drawer()

    def select_bg(self, folder):
        self.open_drawer("materials")
        self.page.locator("#contexttargetpath").fill(str(folder))
        # The folder tree loads by itself once the path is entered.
        self.page.locator("#contexttargetpath").press("Enter")
        self.page.wait_for_function(
            "(path)=>lastTargetTreePayload?.tree?.path===path", arg=str(folder)
        )
        self.page.locator("input.tree-file").first.wait_for(state="attached")
        self.page.locator("#confirmmaterials").click()
        self.page.wait_for_function(
            "(path)=>lastStatusSnapshot.bg_context?.folder===path", arg=str(folder)
        )
        self.materials_done()

    def materials_done(self):
        """Every file was read: the window closes by itself and says so; no report to close as well."""
        self.page.wait_for_function("!$('contextbackdrop').classList.contains('open') && $('notice-toast')?.className.includes('ok')")
        self.assertFalse(self.page.evaluate("$('scanbackdrop').classList.contains('open')"))

    def ask(self, question):
        self.page.locator("#question").fill(question)
        self.button("chat()", "#composer").click()
        self.page.wait_for_function(
            "!busy && document.getElementById('question').value === ''"
        )
        self.assertEqual(
            self.page.locator("#chat .message.error").count(),
            0,
            self.page.locator("#chat").inner_text(),
        )

    def test_batch_temperature_hint(self):
        """The temperature field is greyed out with a line below for models that take none."""
        self.stage = "batch temperature hint"
        self.page.goto(self.page.url.split("#")[0].rstrip("/") + "/evaluation")
        self.page.wait_for_function("window.evaluationReady === true")
        self.page.click("#tab_batch")
        hint, field = self.page.locator("#b_temp_hint"), self.page.locator("#b_temp")
        def choose(model):
            self.page.select_option("#b_modelsel", "__custom__")
            self.page.fill("#b_model", model)
        choose("claude-opus-4-6")
        self.page.wait_for_function("tempModel === 'claude-opus-4-6' && !tempFixed")
        field.fill("0.3")
        choose("claude-haiku-5-5")
        self.page.wait_for_function("tempFixed")
        self.assertTrue(field.is_disabled())
        for language in ("en", "de", "zh"):
            self.page.select_option("#lang", language)
            self.assertEqual(hint.inner_text(), self.page.evaluate("t('b_temp_fixed')"))
            hint.scroll_into_view_if_needed()
            # The six settings: boxes of one width, one row, equal gaps - also with long labels.
            boxes = [self.page.locator("#" + name).bounding_box() for name in
                     ("b_runs", "b_temp", "b_tokens", "b_workers", "b_retry", "b_maxrows")]
            steps = [right["x"] - left["x"] for left, right in zip(boxes, boxes[1:])]
            for values in (steps, [box["width"] for box in boxes], [box["y"] for box in boxes]):
                self.assertLess(max(values) - min(values), 1.5, (language, values))
            self.page.screenshot(path=str(OUTPUT / f"batch-temperature-{language}.png"))
        choose("claude-opus-4-6")
        self.page.wait_for_function("!tempFixed")
        self.assertTrue(field.is_enabled())
        self.assertFalse(hint.is_visible())
        self.assertEqual(field.input_value(), "0.3")
        # Refused only during the run: the status says it and the field follows.
        self.page.evaluate("batch={status:'running',model:'claude-opus-4-6',mode:'pdf',temperature_ignored:true};renderBatch()")
        self.assertIn(self.page.evaluate("t('b_temp_fixed')"), self.page.locator("#batchstatus").inner_text())
        self.assertTrue(field.is_disabled())
        self.completed(self.stage)

    def test_search_method_switch(self):
        """BM25 is preset; vectors are switched on in the materials panel, prepared and shown."""
        self.stage = "search method"
        text = "\n\n".join(f"Abschnitt {n} " + "Rahmen und Gestell " * 170 for n in range(8))
        (self.f.bg_a / "handbuch.txt").write_text(text, encoding="utf-8")
        self.language("de")
        self.open_drawer("materials")
        self.page.locator("#contexttargetpath").fill(str(self.f.bg_a))
        self.page.locator("#contexttargetpath").press("Enter")
        self.page.locator("input.tree-file").first.wait_for(state="attached")
        self.assertEqual(self.page.input_value("#retrievalmode"), "bm25")
        self.page.locator("#confirmmaterials").click()
        self.materials_done()
        self.assertEqual(self.page.locator("#retrievalchip").count(), 0)
        self.open_drawer("materials")
        self.f.embedding_gate = threading.Event()
        self.addCleanup(self.f.embedding_gate.set)
        # A reply from before the choice that arrives late must not undo it.
        late = []
        self.page.route("**/api/retrieval", lambda route: (late.append(route) if route.request.method == "GET" and not late
                                                           else route.continue_()))
        self.page.evaluate("void loadRetrieval()")
        self.page.wait_for_timeout(200)
        self.page.select_option("#retrievalmode", "hybrid")
        self.page.wait_for_function("retrieval.state === 'preparing'")
        late[0].fulfill(json={"mode": "bm25", "state": "off"})
        self.page.wait_for_timeout(300)
        self.assertEqual(self.page.input_value("#retrievalmode"), "hybrid")
        self.page.wait_for_function("$('retrievalstate').textContent.includes('vorbereitet')")
        self.f.embedding_gate.set()
        self.page.wait_for_function("retrieval.state === 'ready'")
        for language in ["zh", "en", "de"]:
            self.language(language)
            self.page.wait_for_function("$('retrievalstate').textContent === t('retrieval.state_ready', retrieval)")
            self.assertEqual(self.page.input_value("#retrievalmode"), "hybrid")
            self.page.locator(".retrieval-field").scroll_into_view_if_needed()
            self.page.screenshot(path=str(OUTPUT / f"search-method-{language}.png"))
        self.close_drawer()
        self.assertEqual(self.page.locator("#retrievalchip").inner_text(), "Suche: BM25 + Vektoren")
        self.ask("Welche Teile hat das Gestell?")
        self.page.screenshot(path=str(OUTPUT / "search-method-chat.png"))
        self.f.embedding_status = 403
        self.page.locator("#retrievalchip").click()
        self.page.select_option("#retrievalmode", "bm25")
        self.page.wait_for_function("retrieval.state === 'off'")
        self.assertEqual(self.page.locator("#retrievalchip").count(), 0)
        import shutil
        shutil.rmtree(w.app_state_home() / "vectors")
        self.page.select_option("#retrievalmode", "hybrid")
        self.page.wait_for_function("retrieval.state === 'failed'")
        self.assertIn("HTTP 403", self.page.locator("#retrievalstate .error").inner_text())
        self.completed(self.stage)

    def test_user_flow(self):
        self.stage = "workspace and custom model"
        self.page.select_option("#model", "__custom__")
        self.page.locator("#custommodel").fill(" GEMINI-2.5-PRO ")
        self.button("confirmCustomModel()").click()
        self.page.wait_for_function('lastStatusSnapshot.model === "gemini-2.5-pro"')
        self.completed(self.stage)
        self.stage = "six language switches preserve model"
        for language in ["zh", "en", "de", "zh", "en", "de"]:
            self.language(language)
            self.assertEqual(
                self.page.input_value("#custommodel").strip().lower(), "gemini-2.5-pro"
            )
        self.completed(self.stage)
        self.language("en")
        self.stage = "prepare lock select classify follow-up"
        self.prepare_rules()
        self.lock_rules()
        self.select_bg(self.f.bg_a)
        self.ask("Classify this Baugruppe")
        # Coverage and classification share a CSS class; identify them by their own heading.
        card = self.page.locator(".classification-card").filter(
            has=self.page.get_by_role(
                "heading",
                name=self.page.evaluate("t('classification.title')"),
                exact=True,
            )
        )
        self.assertEqual(self.page.locator('.classification-card').filter(
            has=self.page.get_by_role('heading', name=self.page.evaluate("t('classification.title')"), exact=True)
        ).count(), 1)
        self.assertIn("Rotationseinheit", card.inner_text())
        # The material card is one line; per-file rows sit in collapsed details.
        coverage = self.page.locator(".coverage-card.compact")
        self.assertEqual(coverage.count(), 1)
        self.assertIn(self.page.evaluate("t('coverage.line_ok',{files:1})"), coverage.inner_text())
        self.assertFalse(coverage.locator(".cov-details").evaluate("node => node.open"))
        # Processing finished: the progress card shrinks to one line.
        self.assertEqual(self.page.locator(".processing-card.done").count(), 1)
        self.ask("Explain the motor evidence")
        self.completed(self.stage)
        self.stage = "edit rules and switch BG without old context"
        self.open_drawer("rules")
        self.button("viewCodebook()", "#contextdrawerbody").click()
        self.page.wait_for_function('lastCodebookWorkspaceProfile?.status === "locked"')
        self.button("editCodebookDraft()").click()
        draft = json.loads(self.page.input_value("#ruleeditor"))
        draft["classes"][0]["name"] = "Fixture Class B"
        self.page.locator("#ruleeditor").fill(json.dumps(draft))
        self.button("saveCodebookDraft()").click()
        self.page.wait_for_function('lastCodebookWorkspaceProfile?.status === "draft"')
        self.lock_rules()
        self.select_bg(self.f.bg_b)
        self.ask("Classify this Baugruppe again")
        self.assertIn("Fixture Class B", card.inner_text())
        self.assertNotIn("FIXTURE_BG_A", json.dumps(self.f.calls[-1]))
        self.completed(self.stage)
        self.stage = "refresh restores workspace model language and BG"
        self.page.reload()
        self.page.wait_for_function(
            'lastStatusSnapshot?.bg_context?.folder.endsWith("BG_B")'
        )
        self.page.wait_for_function(
            "document.getElementById('targetpath').value.endsWith('BG_B')"
        )
        self.assertEqual(self.page.evaluate("lastStatusSnapshot.workspace"), str(self.auto_workspace))
        self.assertEqual(self.page.evaluate("selectedModel()"), "gemini-2.5-pro")
        self.assertEqual(self.page.input_value("#language"), "en")
        self.completed(self.stage)

    def test_rule_change_keeps_the_same_bg_and_pending_path_is_explicit(self):
        self.language("en")
        self.page.select_option("#model", "gemini-2.5-pro")
        self.page.wait_for_function('lastStatusSnapshot.model === "gemini-2.5-pro"')
        self.prepare_rules()
        self.lock_rules()
        self.select_bg(self.f.bg_a)
        self.ask("Classify this Baugruppe")
        self.open_drawer("rules")
        # Locked rules: path, file picker and parser model are read-only until
        # "Replace"; preparing again only reports that the rules are ready.
        for control in ["#contextcodebookpath", "#rulefilepick", "#rulemodel", "#rulemodelselect"]:
            self.assertTrue(self.page.locator(control).is_disabled(), control)
        self.assertEqual(self.page.input_value("#contextcodebookpath"), str(self.f.rules))
        self.assertIn(
            str(self.f.rules), self.page.locator("#codebookstatus").inner_text()
        )
        calls = len(self.f.calls)
        self.page.locator("#ruleprepare").click()
        self.assertIn(self.f.rules.name, self.page.locator("#contextrulemsg").inner_text())
        self.assertEqual(len(self.f.calls), calls)
        self.assertTrue(self.page.locator("#rulereplace").is_enabled())
        self.button("viewCodebook()", "#contextdrawerbody").click()
        self.page.wait_for_function('lastCodebookWorkspaceProfile?.status === "locked"')
        self.button("editCodebookDraft()").click()
        draft = json.loads(self.page.input_value("#ruleeditor"))
        draft["classes"][0]["name"] = "New same-BG fixture class"
        self.page.locator("#ruleeditor").fill(json.dumps(draft))
        self.button("saveCodebookDraft()").click()
        self.page.wait_for_function('lastCodebookWorkspaceProfile?.status === "draft"')
        # Changed but not locked: questions wait, and the button beside the field leads to the lock.
        self.page.wait_for_function("$('contextguard').textContent.includes('not locked yet')")
        count = len(self.f.calls)
        for endpoint, body in [
            ("/api/chat", {"question": "classify"}),
            (
                "/api/compare",
                {
                    "question": "classify",
                    "models": ["gemini-2.5-pro", "gemini-2.5-flash"],
                },
            ),
        ]:
            self.assertEqual(
                self.page.request.post(
                    self.page.url.rstrip("/") + endpoint, data=body
                ).status,
                409,
            )
        self.assertEqual(len(self.f.calls), count)
        self.lock_rules()
        self.page.wait_for_function("$('contextguard').textContent.includes('New answers use the new rules')")
        self.assertEqual(self.page.locator(".chat-divider").count(), 0)  # only with the next question
        self.ask("Classify this Baugruppe")
        self.assertIn("Rules updated", self.page.locator(".chat-divider").inner_text())
        card = self.page.locator(".classification-card:not(.earlier)").filter(
            has=self.page.get_by_role(
                "heading",
                name=self.page.evaluate("t('classification.title')"),
                exact=True,
            )
        )
        self.assertIn("New same-BG fixture class", card.inner_text())

    def test_auto_mode_and_nonpaged_rule_references(self):
        self.language("en")
        self.page.select_option("#model", "gemini-2.5-pro")
        self.page.wait_for_function('lastStatusSnapshot.model === "gemini-2.5-pro"')
        self.prepare_rules()
        self.lock_rules()
        self.select_bg(self.f.bg_a)
        # There is no answer-mode switch; the server decides per question.
        self.assertEqual(self.page.locator("#answermodegroup").count(), 0)
        self.ask("Classify this Baugruppe")
        card = self.page.locator(".classification-card").filter(
            has=self.page.get_by_role(
                "heading", name="Classification result (validated)", exact=True
            )
        )
        # Rule references sit in the collapsed details: hidden until opened,
        # and the card stays open when the language changes.
        self.assertNotIn("Section/chunk references", card.inner_text())
        card.locator(".cls-details > summary").click()
        self.assertIn("Section/chunk references", card.inner_text())
        self.assertIn(self.f.rules.name, card.inner_text())
        opened = card.element_handle()
        self.language("de")
        self.assertTrue(opened.evaluate("node => node.querySelector('.cls-details').open"))
        self.assertIn("Klassifikationsergebnis", opened.inner_text())
        with self.page.expect_response(
            lambda response: response.url.endswith("/api/chat/stream")
        ) as response:
            self.ask("Erläutere die Motorfunktion")
        payload = response.value.request.post_data_json
        # A typed question is always an explanation turn; only the button classifies.
        self.assertIs(payload["require_classification"], False)
        self.assertEqual(payload["focus_source_id"], "")
        # A follow-up explanation adds no second classification card.
        self.assertEqual(self.page.locator('.classification-card').filter(
            has=self.page.get_by_role('heading', name=self.page.evaluate("t('classification.title')"), exact=True)
        ).count(), 1)
        # An explanation shows only its range above the answer (no kind tag).
        scope_line = self.page.locator(".scope-tag").last
        self.assertEqual(scope_line.locator(".chip").count(), 1)
        self.assertIn(self.page.evaluate("t('scope.tag_all',{count:1}).split(':')[0]"), scope_line.inner_text())
        self.assertNotIn(
            "classification",
            self.page.locator("#chat .message.error").all_text_contents(),
        )
        self.select_bg(self.f.bg_b)
        self.assertEqual(self.page.evaluate("scopeFocusId"), "")

    def test_answer_preview_stop_keeps_busy_until_worker_exits_then_retry(self):
        self.language('en')
        self.page.select_option('#model', 'gemini-2.5-pro')
        self.page.wait_for_function("lastStatusSnapshot.model==='gemini-2.5-pro'")
        release = threading.Event()
        self.addCleanup(release.set)
        preview = 'VISIBLE_PREVIEW\n```python\nprint("ü 😀")\n```\n| Part | Function |\n|---|---|\n| Motor | Rotation |\n<img onerror="window.previewInjection=1">'
        raw = json.dumps({'changes': [{'path': 'SECRET_PATH', 'content': 'SECRET_CONTENT'}],
                          'classification': {'label': 'SECRET_CLASS'}, 'answer': preview})
        original_history = list(w.ACTIVE['state'].data['history'])
        def answer(*_args, **kwargs):
            for index in range(0, len(raw), 13):
                kwargs['event_handler']('content', raw[index:index+13])
            release.wait(5)
            return json.dumps({'answer': 'late final', 'read_files': ['extra.txt'], 'changes': []})
        with patch.object(w.ACTIVE['llm'], 'ask_about_files', side_effect=answer) as model:
            self.page.locator('#question').fill('Show a draft answer')
            self.button('chat()', '#composer').click()
            self.page.wait_for_function("document.querySelector('.preview-text')?.textContent.includes('<img')")
            self.assertEqual(self.page.locator('.preview-text').inner_text(), preview)
            self.assertNotIn('SECRET_', self.page.locator('.answer-preview').inner_text())
            self.assertEqual(self.page.locator('.answer-preview img').count(), 0)
            self.assertEqual(self.page.locator('.change-plan').count(), 0)
            self.assertEqual(self.page.locator('.classification-card').count(), 0)
            self.assertTrue(self.page.evaluate('busy'))
            self.page.locator('#cancelchat').click()
            self.page.wait_for_function("document.querySelector('[data-process-text]')?.textContent.includes('Stopping')")
            self.assertTrue(w.MODEL_WORK_IN_PROGRESS.is_set())
            self.assertTrue(self.page.evaluate('busy'))
            self.assertEqual(self.page.locator('.answer-preview').count(), 0)
            release.set()
            self.page.wait_for_function('!busy')
            self.assertEqual(model.call_count, 1)
        self.assertEqual(w.ACTIVE['state'].data['history'], original_history)
        self.assertIn('Stopped', self.page.locator('[data-process-text]').inner_text())
        self.assertFalse(w.MODEL_WORK_IN_PROGRESS.is_set())
        self.ask('Retry after stop')
        self.completed('safe preview, explicit stop and retry')

    def test_navigation_disconnect_and_truncated_preview_never_create_results(self):
        self.language('en')
        self.page.select_option('#model', 'gemini-2.5-pro')
        self.page.wait_for_function("lastStatusSnapshot.model==='gemini-2.5-pro'")
        release = threading.Event()
        self.addCleanup(release.set)
        def answer(*_args, **kwargs):
            kwargs['event_handler']('content', '{"answer":"VISIBLE_PREVIEW","changes":[')
            release.wait(5)
            return '{"answer":"VISIBLE_PREVIEW","changes":['
        old_history = list(w.ACTIVE['state'].data['history'])
        with patch.object(w.LLMConnector, 'ask_about_files', side_effect=answer):
            self.page.locator('#question').fill('Navigation disconnect')
            self.button('chat()', '#composer').click()
            self.page.locator('.answer-preview').wait_for()
            self.page.reload()
            self.page.wait_for_function("typeof followed!=='undefined' && followed")
            self.page.locator('#cancelchat').click()
            self.page.wait_for_function("followed.stopping")
            self.assertTrue(w.CHAT_TASK['control'].cancel_event.wait(1))
            self.assertTrue(w.MODEL_WORK_IN_PROGRESS.is_set())
            release.set()
            self.page.wait_for_function("typeof busy!=='undefined'")
            deadline = time.monotonic() + 3
            while w.MODEL_WORK_IN_PROGRESS.is_set() and time.monotonic() < deadline:
                self.page.wait_for_timeout(20)
            self.assertFalse(w.MODEL_WORK_IN_PROGRESS.is_set())
            self.open_workspace()
            self.page.locator('#question').fill('Truncated response')
            with self.page.expect_response(lambda response: response.url.endswith('/api/chat/stream')):
                self.button('chat()', '#composer').click()
            self.page.wait_for_function('!busy')
        self.assertEqual(w.ACTIVE['state'].data['history'], old_history)
        self.assertEqual(self.page.locator('.answer-preview').count(), 0)
        self.assertEqual(self.page.locator('.change-plan').count(), 0)
        self.assertGreater(self.page.locator('#chat .message.error').count(), 0)
        self.completed('navigation disconnect and truncated preview cleanup')

    def test_unknown_usage_is_visible_in_chat_status_rules_and_comparison(self):
        self.language('en')
        self.page.select_option('#model', 'gemini-2.5-pro')
        self.page.wait_for_function("lastStatusSnapshot.model==='gemini-2.5-pro'")
        self.f.response_transform = lambda response, *_: {
            key: value for key, value in response.items() if key != 'usageMetadata'
        }
        self.ask('Explain the fixture')
        self.assertIn('Unknown', self.page.locator('#usagedetail').inner_text())
        self.assertNotIn('null', self.page.locator('#usagedetail').inner_text())
        self.f.response_transform = None
        self.ask('Explain again')
        status = self.page.locator('#status').inner_text()
        # A request without token counts is left out and said so; no "+ ?" and no cache columns.
        self.assertIn('1 requests returned no token counts', status)
        self.assertNotIn('+ ?', status)
        self.assertNotIn('Cache', status)
        self.assertIn('BMF Reporting', status)
        self.assertEqual(self.page.locator('#status .usage-table tbody tr').count(), 1)
        self.f.response_transform = lambda response, *_: {
            key: value for key, value in response.items() if key != 'usageMetadata'
        }
        self.prepare_rules()
        self.assertIn('Unknown', self.page.locator('.codebook-workspace').inner_text())
        self.lock_rules()
        self.select_bg(self.f.bg_a)
        # Several models from the composer: switch, chips, then the normal send button.
        # (Below 1280 px two answers are tabs; wider, they stand side by side.)
        self.page.set_viewport_size({"width": 1100, "height": 900})
        # Switching to several models starts with the current model only, not an earlier list.
        self.page.evaluate("multiModels=['claude-haiku-5-5','claude-opus-5'];saveMulti()")
        self.page.select_option('#model', 'gemini-2.5-pro')
        self.page.click('#multiswitch button[data-mode="multi"]')
        self.assertEqual(self.page.evaluate("multiModels"), ['gemini-2.5-pro'])
        self.page.select_option('#multichips select.mm-add', 'gemini-3.5-flash-lite')
        self.page.click('#multiswitch button[data-mode="multi"]')  # clicking it again keeps the list
        self.assertEqual(self.page.locator('#multichips .mm-chip').count(), 2)
        self.assertFalse(self.page.locator('#model').is_visible())
        # "Test connection" tests every chosen model and marks its chip.
        self.button('testModel()').click()
        self.page.wait_for_function("document.getElementById('modelmsg').textContent.includes('2 models reachable')")
        self.assertEqual(self.page.locator('#multichips .mm-chip.mm-test-ok').count(), 2)
        self.page.locator('#question').fill('classify')
        with self.page.expect_response(lambda r: r.url.endswith('/api/chat/stream')) as response:
            self.button('chat()').click()
            self.page.wait_for_function('!busy')
        self.assertEqual(response.value.request.post_data_json['models'], ['gemini-2.5-pro', 'gemini-3.5-flash-lite'])
        block = self.page.locator('.multi-result').last
        block.wait_for()
        self.assertEqual(block.locator('.mm-panel').count(), 2)
        self.assertIn('Unknown', block.inner_text())
        block.locator('.mm-tabs button').nth(1).click()
        self.assertTrue(block.locator('.mm-panel').nth(1).is_visible())
        self.assertFalse(block.locator('.mm-panel').nth(0).is_visible())
        # A reload shows the stored turn as the same block.
        self.page.evaluate("loadHistory()")
        self.page.locator('#chat .multi-result').last.wait_for()
        # Reopening the page starts with one model again, nothing is remembered.
        self.page.reload()
        self.page.wait_for_function("typeof multiMode!=='undefined' && document.getElementById('multiswitch')"
                                    " && modelMenu.length && lastStatusSnapshot")
        self.assertFalse(self.page.evaluate("multiMode"))
        self.assertEqual(self.page.evaluate("multiModels"), [])
        self.assertTrue(self.page.locator('#model').is_visible())
        # A chosen model that the saved Model Endpoint Reference page no longer lists is pointed out.
        current = self.page.evaluate("selectedModel()")
        self.page.evaluate("modelMenuSource={kind:'page',date:'2026-12-09'};setSelectedModel('retired-model-x');renderModelMenu()")
        self.assertIn('Model Endpoint Reference', self.page.locator('#modelmsg').inner_text())
        self.page.evaluate("(m)=>{modelMenuSource={};setSelectedModel(m);renderModelMenu()}", current)
        self.page.set_viewport_size({"width": 1440, "height": 1000})
        self.assertFalse(self.errors, self.errors)
        self.completed('unknown usage display')

    def test_material_drawer_geometry_and_real_actions(self):
        self.language("en")
        self.prepare_rules()
        self.lock_rules()
        for width in [1440, 800, 390]:
            with self.subTest(width=width):
                self.stage = f"materials drawer geometry and clicks at {width}px"
                self.page.set_viewport_size({"width": width, "height": 900})
                # Use the permanent visible shortcut when the context sidebar is hidden.
                self.open_drawer("materials")
                drawer = self.page.locator(".context-drawer")
                box = drawer.bounding_box()
                self.page.screenshot(path=str(OUTPUT / f"width-{width}.png"))
                self.assertIsNotNone(box)
                self.assertGreaterEqual(box["x"], -1, box)
                self.assertLessEqual(box["x"] + box["width"], width + 1, box)
                self.page.locator("#contexttargetpath").fill(str(self.f.bg_a))
                self.page.locator("#contexttargetpath").press("Enter")
                self.page.locator("input.tree-file").first.wait_for(state="attached")
                # Expand/collapse the actual tree and change a checkbox, then restore it.
                toggle = self.page.locator("#targettree summary").first
                if toggle.count():
                    toggle.click()
                    toggle.click()
                checkbox = self.page.locator("input.tree-file").first
                checkbox.uncheck()
                checkbox.check()
                confirm = self.page.locator("#confirmmaterials")
                confirm.scroll_into_view_if_needed()
                rect = confirm.bounding_box()
                self.assertGreaterEqual(rect["x"], 0, rect)
                self.assertLessEqual(rect["x"] + rect["width"], width + 1, rect)
                with self.page.expect_response(
                    lambda r: (
                        r.url.endswith("/api/target") and r.request.method == "POST"
                    )
                ) as response:
                    confirm.click()
                self.assertEqual(response.value.status, 200)
                self.materials_done()
                self.page.wait_for_function(
                    "!document.getElementById('contextbackdrop').classList.contains('open')"
                )
                self.completed(self.stage)
            # Return to a known welcome screen before testing the next viewport.
            self.page.reload()
            self.page.wait_for_function("document.getElementById('setupmsg').textContent===t('workspace.opened') && activeContextDrawer===null")

    def test_new_chat_starts_without_the_previous_material_results(self):
        self.language("en")
        self.prepare_rules()
        self.lock_rules()
        self.select_bg(self.f.bg_a)
        self.ask("Classify this Baugruppe")
        self.page.evaluate("loadCoverage()")
        self.page.wait_for_function("document.getElementById('coveragestatus').textContent.includes('1/1')")
        self.page.evaluate("newSession()")
        hint = self.page.evaluate("t('coverage.auto_hint')")
        self.page.wait_for_function(f"document.getElementById('coveragestatus').textContent === {json.dumps(hint)}")
        self.assertEqual(self.page.evaluate("lastScanReport"), None)
        self.assertEqual(self.page.locator("#bgstatus").inner_text().strip(), "")
        self.assertEqual(self.page.input_value("#targetpath"), "")

    def test_material_confirm_button_follows_a_language_switch_during_model_work(self):
        self.language("de")
        self.page.evaluate("ensureMaterialFlow()")
        self.page.evaluate("busy=true")
        self.language("en")
        self.assertEqual(self.page.locator("#confirmmaterials").inner_text(),
                         self.page.evaluate("t('materials.confirm_selected')"))
        self.page.evaluate("busy=false")

    def test_rule_draft_survives_language_cycle(self):
        self.prepare_rules()
        self.button("editCodebookDraft()").click()
        marker = "UNSAVED_FIXTURE_DRAFT {"
        self.page.locator("#ruleeditor").fill(marker)
        for language in ["zh", "en", "de", "zh", "en", "de"]:
            with self.subTest(language=language):
                self.language(language)
                self.assertEqual(self.page.locator("#ruleeditor").count(), 1)
                self.assertEqual(self.page.input_value("#ruleeditor"), marker)

    def test_existing_classification_card_uses_current_language(self):
        # Isolate card retranslation from backend classification semantics.
        self.language("zh")
        self.page.evaluate("""() => document.getElementById('chat').append(classificationCard({
            label:'Rotationseinheit',confidence:'high',evidence_labels:['facts.txt block 1'],
            codebook_rule_ids:['rotation-1'],codebook_rule_pages:[1],
            bg_evidence_pages:['facts.txt block 1'],uncertainties:[]}))""")
        self.assertIn(
            self.page.evaluate("t('classification.title')"),
            self.page.locator(".classification-card h3").all_text_contents(),
        )
        self.language("en")
        headings = self.page.locator(".classification-card h3").all_text_contents()
        self.assertIn(self.page.evaluate("t('classification.title')"), headings)

    def visible_han_text(self):
        """Visible UI text with Han characters, excluding user data such as fixture paths."""
        return self.page.evaluate("""(root) => {
            const han=/[\\u3400-\\u9fff]/, found=[];
            const visible=el=>el.checkVisibility({opacityProperty:true, visibilityProperty:true});
            const walker=document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
            for(let node;node=walker.nextNode();){
              const text=node.nodeValue.trim(), parent=node.parentElement;
              if(!text||!han.test(text)||!parent||!visible(parent)) continue;
              if(parent.closest('script,style,option,input,textarea,select')) continue;
              if(text.includes(root)||text.includes('Workbench 发布')) continue;  // synthetic path data
              found.push((parent.id||parent.className||parent.tagName)+': '+text.slice(0,120));
            }
            for(const el of document.querySelectorAll('[title],[placeholder],[aria-label]'))
              for(const name of ['title','placeholder','aria-label']){
                const value=el.getAttribute(name);
                if(value&&han.test(value)&&!value.includes(root)&&visible(el)) found.push(name+'@'+(el.id||el.className)+': '+value);
              }
            return found;
        }""", str(self.f.root))

    def test_full_workflow_and_diagnostics_have_no_chinese_ui_in_english_or_german(self):
        """F-08 follow-up: scan after rules, materials, classification, scan report and diagnostics."""
        self.page.select_option("#model", "gemini-2.5-pro")
        self.page.wait_for_function('lastStatusSnapshot.model === "gemini-2.5-pro"')
        for index, language in enumerate(["en", "de"]):
            with self.subTest(language=language):
                self.language(language)
                if index == 0:
                    self.prepare_rules()
                    self.lock_rules()
                    self.select_bg(self.f.bg_a)
                self.ask("Classify this Baugruppe")
                self.assertEqual(self.visible_han_text(), [], "after classification")
                self.open_drawer("rules")
                self.assertEqual(self.visible_han_text(), [], "rules drawer")
                self.close_drawer()
                self.open_drawer("materials")
                self.page.locator("input.tree-file").first.wait_for(state="attached")
                self.assertEqual(self.visible_han_text(), [], "materials drawer")
                self.close_drawer()
                self.page.evaluate("openContextDrawer('audit')")
                self.page.wait_for_function(
                    "document.getElementById('diagnosticsresult')?.textContent !== t('audit.diagnostics_loading')")
                self.page.locator("#diagnosticsresult .card").first.wait_for()
                self.assertEqual(self.visible_han_text(), [], "diagnostics drawer")
                self.close_drawer()
                self.page.evaluate("openAuditDetail()")
                self.page.wait_for_timeout(400)
                self.assertEqual(self.visible_han_text(), [], "scan report and cache audit")
                self.page.evaluate("closeScanReport()")

    def test_english_and_german_page_scan_has_no_chinese_ui_residue(self):
        """F-08: dynamic workflow, scan report, diagnostics and new chat rerender."""
        for language in ["en", "de"]:
            with self.subTest(language=language):
                self.language(language)
                self.page.evaluate("""() => {
                    ensureMaterialFlow();
                    renderScanReport({sources: 0, files: [], skipped_count: 0, skipped: []});
                    openScanReport();
                    while(compareSlots.length < 4) addCompareModel();
                    addCompareModel();
                    openContextDrawer('workspace');
                }""")
                self.assertEqual(
                    self.page.locator('#coveragestatus').inner_text(),
                    self.page.evaluate("t('coverage.auto_hint')"),
                )
                self.assertEqual(
                    self.page.locator('#comparestatus').inner_text(),
                    self.page.evaluate("t('compare.maximum')"),
                )
                self.assertEqual(
                    self.page.locator('#leftsplitter').get_attribute('aria-label'),
                    self.page.evaluate("t('layout.left_panel_width')"),
                )
                self.assertEqual(
                    self.page.locator('.context-drawer').get_attribute('aria-label'),
                    self.page.evaluate("t('context.detail')"),
                )
                self.assertEqual(
                    self.page.locator('.scan-drawer').get_attribute('aria-label'),
                    self.page.evaluate("t('scan.report.title')"),
                )
                self.close_drawer()
                self.page.evaluate('closeScanReport()')
                self.page.locator('#newsessionbutton').click()
                self.page.wait_for_function(
                    "[...document.querySelectorAll('.session-title')].some(node => node.textContent === t('session.new_title'))"
                )
                foreign = self.page.evaluate("""() => {
                    const forbidden=/[\\u4e00-\\u9fff]/;
                    const walker=document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
                    const found=[];
                    for(let node;node=walker.nextNode();){
                      const text=node.nodeValue.trim(), parent=node.parentElement;
                      if(text && forbidden.test(text) && !parent.closest('script,style,option,input,textarea,select,#workspaceshortcut,.ui-path')) found.push(text);
                    }
                    return found;
                }""")
                self.assertEqual(foreign, [], foreign)
                self.close_drawer() if self.page.locator('#contextbackdrop').evaluate("n => n.classList.contains('open')") else None

    def test_long_invalid_draft_keeps_selection_scroll_errors_and_cancel_guard(self):
        self.prepare_rules()
        original = self.f.rules.read_bytes()
        self.button('editCodebookDraft()').click()
        raw = '{\n' + '\n'.join(f'  "line{i}": "原文 Regel {i}",' for i in range(180))
        # This deliberately large synthetic draft exercises preservation of
        # editing state, rather than an eight-second text-entry performance SLA.
        self.page.locator('#ruleeditor').fill(raw, timeout=20_000)
        self.page.eval_on_selector('#ruleeditor', '(node)=>{node.setSelectionRange(1200,1234,"backward");node.scrollTop=800;node.dispatchEvent(new Event("select"));node.dispatchEvent(new Event("scroll"))}')
        state = self.page.eval_on_selector('#ruleeditor', '(n)=>[n.selectionStart,n.selectionEnd,n.selectionDirection,n.scrollTop]')
        self.button('saveCodebookDraft()').click()
        self.assertTrue(self.page.locator('#ruleediterror').inner_text())
        for language in ['zh', 'en', 'de', 'zh', 'en', 'de']:
            self.language(language)
            self.assertEqual(self.page.input_value('#ruleeditor'), raw)
            self.assertEqual(self.page.eval_on_selector('#ruleeditor', '(n)=>[n.selectionStart,n.selectionEnd,n.selectionDirection,n.scrollTop]'), state)
            self.assertIn(self.page.evaluate("t('rules.invalid_json',{detail:''})").strip(), self.page.locator('#ruleediterror').inner_text())
            self.assertEqual(self.page.locator('#ruledirty').inner_text(), self.page.evaluate("t('rules.unsaved')"))
        # A rejected discard leaves the same editing context intact: closing the
        # rules drawer (which would close the editor too) and preparing again.
        self.page.remove_listener('dialog', self.handle_dialog)
        self.page.evaluate("window.__appDialogAuto='dismiss'")
        self.close_drawer()
        self.assertTrue(self.page.evaluate("$('contextbackdrop').classList.contains('open') && activeContextDrawer==='rules'"))
        self.assertEqual(self.page.input_value('#ruleeditor'), raw)
        self.page.evaluate("window.__appDialogAuto='dismiss'")
        self.button('contextSyncRule();prepareCodebook()').click()
        self.assertEqual(self.page.input_value('#ruleeditor'), raw)
        self.page.evaluate("window.__appDialogAuto='dismiss'")
        self.button('cancelRuleDraft()').click()
        self.assertEqual(self.page.input_value('#ruleeditor'), raw)
        self.page.evaluate("window.__appDialogAuto='accept'")
        self.button('cancelRuleDraft()').click()
        self.page.wait_for_function("!document.getElementById('ruleeditor')")
        self.assertEqual(self.f.rules.read_bytes(), original)
        # Accepting the discard while closing the drawer closes editor and review with it.
        self.button('editCodebookDraft()').click()
        self.page.locator('#ruleeditor').fill(raw + ' ')
        self.page.evaluate("window.__appDialogAuto='accept'")
        self.close_drawer()
        self.page.wait_for_function("!document.getElementById('ruleeditor') && !$('chat').classList.contains('codebook-workspace') && !$('contextbackdrop').classList.contains('open')")
        self.assertTrue(self.page.locator('#composer').is_visible())

    def test_draft_save_confirmation_and_stale_context_preserve_raw_input(self):
        self.prepare_rules()
        source = self.f.rules.read_bytes()
        self.button('editCodebookDraft()').click()
        draft = json.loads(self.page.input_value('#ruleeditor'))
        draft['classes'][0]['definition'] = 'USER 中文 Definition {count}'
        raw = json.dumps(draft, ensure_ascii=False, indent=3)
        self.page.locator('#ruleeditor').fill(raw)
        self.page.remove_listener('dialog', self.handle_dialog)
        self.page.evaluate("window.__appDialogAuto='dismiss'")
        self.button('saveCodebookDraft()').click()
        self.assertEqual(self.page.input_value('#ruleeditor'), raw)
        self.page.evaluate("window.__appDialogAuto='accept'")
        self.button('saveCodebookDraft()').click()
        self.page.wait_for_function('ruleEditState===null')
        self.assertEqual(self.page.evaluate('lastCodebookWorkspaceProfile.draft.classes[0].definition'), draft['classes'][0]['definition'])
        self.assertEqual(self.f.rules.read_bytes(), source)
        # A second tab changes the app draft after this editor opened.
        self.button('editCodebookDraft()').click()
        raw += '  '
        self.page.locator('#ruleeditor').fill(raw)
        response = self.page.request.post(self.page.url + 'api/codebook/edit', data={
            'draft': draft, 'confirmed': True,
            'profile_version': self.page.evaluate('lastCodebookWorkspaceProfile.version'),
        })
        self.assertEqual(response.status, 200)
        self.page.evaluate("window.__appDialogAuto='accept'")
        self.button('saveCodebookDraft()').click()
        self.page.wait_for_function('ruleEditState?.error?.message_key === "rules.version_changed"')
        self.language('de')
        self.assertEqual(self.page.input_value('#ruleeditor'), raw)
        self.assertEqual(self.page.locator('#ruleediterror').inner_text(), self.page.evaluate("t('rules.version_changed')"))
        self.assertEqual(self.f.rules.read_bytes(), source)

    def test_structured_dynamic_messages_redraw_without_translating_content(self):
        self.page.evaluate("""() => {
            let raw='MODEL 原文 <b>Regel</b> {count}';
            $('chat').innerHTML='';message(raw);showChatResult({answer:raw,reasoning:raw,notices:[raw],
                notice_messages:[{message_key:'notice.dossier_failed',params:{detail:raw}}],
                sources:[{label:raw,visual:true}],dfc_evidence:[{name:raw,ocr_status:'not_requested',segments_used:[1],segments_total:2}],
                coverage_summary:{complete:true,files:[{name:raw,complete:true,scope_message:{message_key:'material.scope_full'},read:1,total:1}]},changes:[],usage:lastStatusSnapshot});
            window.fixtureProcessing=processingCard();updateProcessing(fixtureProcessing,{message_key:'reading.file',params:{index:1,total:2,name:raw},percent:20});
        }""")
        self.page.locator('.reason summary').click()
        for language in ['zh', 'en', 'de', 'zh', 'en', 'de']:
            self.language(language)
            raw = 'MODEL 原文 <b>Regel</b> {count}'
            self.assertEqual(self.page.locator('#chat > .message').first.inner_text(), raw)
            self.assertEqual(self.page.locator('.reason pre').inner_text(), raw)
            self.assertEqual(self.page.locator('.reason summary').inner_text(), self.page.evaluate("t('model.reasoning')"))
            self.assertEqual(self.page.locator('[data-process-text]').inner_text(), self.page.evaluate("t('reading.file',{index:1,total:2,name:'MODEL 原文 <b>Regel</b> {count}'})"))
            self.assertIn(self.page.evaluate("t('evidence.visual')"), self.page.locator('#sources').inner_text())
            self.assertIn(self.page.evaluate("t('state.not_requested')"), self.page.locator('#sources').inner_text())
            self.assertEqual(self.page.locator('[data-ui-component="notices"]').inner_text(), self.page.evaluate("t('notice.dossier_failed',{detail:'MODEL 原文 <b>Regel</b> {count}'})"))

    def test_german_mobile_drawer_long_error_folder_selection_and_close(self):
        self.language('de')
        self.prepare_rules()
        self.close_drawer()  # closing the rules drawer also closes the review
        nested = self.f.bg_a / ('Unterlagen_' + 'lang_' * 18)
        nested.mkdir()
        (nested / ('Zeichnung_' + 'x' * 110 + '.txt')).write_text('Fixture material', encoding='utf-8')
        for width in [390, 800, 1440]:
            self.page.set_viewport_size({'width': width, 'height': 900})
            self.open_drawer('materials')
            self.page.route('**/api/pick/file', lambda route: route.fulfill(json={'path': str(self.f.bg_a / 'facts.txt')}))
            self.button("contextPickTarget('file')").click()
            self.page.wait_for_function('(path)=>document.getElementById("contexttargetpath").value===path', arg=str(self.f.bg_a / 'facts.txt'))
            self.page.unroute('**/api/pick/file')
            self.page.route('**/api/pick/folder', lambda route: route.fulfill(json={'path': str(self.f.bg_a)}))
            self.button("contextPickTarget('folder')").click()
            self.page.wait_for_function('(path)=>lastTargetTreePayload?.tree?.path===path', arg=str(self.f.bg_a))
            self.page.unroute('**/api/pick/folder')
            self.page.route('**/api/pick/folder', lambda route: route.fulfill(json={'path': ''}))
            with self.page.expect_response(lambda response: response.url.endswith('/api/pick/folder')):
                self.button("contextPickTarget('folder')").click()
            self.assertEqual(self.page.input_value('#contexttargetpath'), str(self.f.bg_a))
            self.page.unroute('**/api/pick/folder')
            detail = str(nested / 'missing') + ': ' + ('Technische Fehlerbeschreibung ' * 30)
            self.page.route('**/api/target-tree?*', lambda route: route.fulfill(status=400, content_type='application/json', body=json.dumps({
                'detail': detail, 'message_key': 'error.operation_failed', 'params': {'detail': detail}})))
            self.page.locator('#contexttargetpath').fill(str(nested / 'missing'))
            self.page.locator('#contexttargetpath').press('Enter')
            self.page.locator('#treestatus .error').wait_for()
            self.assertIn(detail, self.page.locator('#treestatus').text_content())
            self.page.screenshot(path=str(OUTPUT / f'de-long-error-{width}.png'))
            box = self.page.locator('.context-drawer').bounding_box()
            self.assertGreaterEqual(box['x'], -1)
            self.assertLessEqual(box['x'] + box['width'], width + 1)
            self.page.unroute('**/api/target-tree?*')
            self.page.locator('#contexttargetpath').fill(str(self.f.bg_a))
            self.page.locator('#contexttargetpath').press('Enter')
            self.page.locator('input.tree-folder').first.wait_for()
            folder = self.page.locator('input.tree-folder').first
            folder.uncheck()
            self.assertEqual(self.page.locator('input.tree-file:checked').count(), 0)
            folder.check()
            self.assertEqual(self.page.locator('input.tree-file:checked').count(), 2)
            self.close_drawer()
            self.assertEqual(self.page.locator('input.tree-file:checked').count(), 2)
            self.open_drawer('materials')
            self.page.keyboard.press('Escape')
            self.page.wait_for_function('activeContextDrawer===null')

    def test_startup_configuration_errors_are_visible_localized_and_recoverable(self):
        self.language('en')
        for code in ['startup.key_missing', 'startup.state_unwritable']:
            if code == 'startup.state_unwritable':
                self.page.set_viewport_size({'width': 390, 'height': 900})
            self.open_drawer('workspace')
            state = w.ACTIVE['state']
            failure = w.StartupError(code, path=self.f.root / 'Konfiguration 中文 ü')
            with patch.object(w, 'check_state_directory', side_effect=failure):
                self.button('contextOpenWorkspace()').click()
                self.page.locator('#contextworkspacemsg .error').wait_for()
                self.assertIs(w.ACTIVE['state'], state)
                self.assertEqual(self.page.evaluate('activeContextDrawer'), 'workspace')
                self.assertTrue(self.page.locator('#startupnotice').is_visible())
                for language in ['de', 'zh', 'en']:
                    self.language(language)
                    expected = self.page.evaluate('(v)=>t(v.code,{path:v.path})', {'code': code, 'path': str(self.f.root / 'Konfiguration 中文 ü')})
                    self.assertEqual(self.page.locator('#startupnotice').inner_text(), expected)
                    self.assertEqual(self.page.locator('#contextworkspacemsg').inner_text(), expected)
                    self.assertTrue(self.page.locator('#contextworkspacemsg').is_visible())
                    if code == 'startup.state_unwritable' and language == 'de':
                        self.page.screenshot(path=str(OUTPUT / 'startup-recovery-de-390.png'))
                    self.assertEqual(self.page.input_value('#contextworkspacepath'), str(self.auto_workspace))
            self.button('contextOpenWorkspace()').click()
            self.page.wait_for_function('activeContextDrawer===null && !document.getElementById("startupnotice")')

    def test_workspace_attribute_input_cannot_create_event_handler(self):
        payload = 'fixture" onpointerover="window.__auditXss=1'
        self.open_drawer("workspace")
        self.page.locator("#contextworkspacepath").fill(payload)
        # setupmsg already says "opened" from setUp: clear it, so the wait below
        # sees this open, not the earlier one.
        self.page.evaluate("document.getElementById('setupmsg').textContent=''")
        self.button("contextOpenWorkspace()").click()
        # The typed path is no longer used (the session folder is automatic); what
        # matters here is that the attribute value cannot become an event handler.
        # A successful open closes the drawer itself.
        self.page.wait_for_function("document.getElementById('setupmsg').textContent === t('workspace.opened')"
                                    " && !document.getElementById('contextbackdrop').classList.contains('open')")
        self.assertEqual(self.page.evaluate('lastStatusSnapshot.workspace'), str(self.auto_workspace))
        self.page.evaluate("(v)=>document.getElementById('workspace').value=v", payload)
        self.open_drawer("workspace")
        field = self.page.locator("#contextworkspacepath")
        field.dispatch_event("pointerover")
        self.assertIsNone(field.get_attribute("onpointerover"))
        self.assertFalse(self.page.evaluate("window.__auditXss === 1"))
        self.assertEqual(field.input_value(), payload)

    def test_paths_and_custom_comparison_model_escape_attributes(self):
        payload = '中文 ü <tag> & " onpointerover="window.__attributeProbe=1'
        for kind, backing, field in [
            ("workspace", "workspace", "contextworkspacepath"),
            ("rules", "codebook", "contextcodebookpath"),
            ("materials", "targetpath", "contexttargetpath"),
        ]:
            with self.subTest(kind=kind):
                original = self.page.input_value("#" + backing)
                self.page.evaluate(
                    "([id,value])=>document.getElementById(id).value=value",
                    [backing, payload],
                )
                self.open_drawer(kind)
                control = self.page.locator("#" + field)
                self.assertEqual(control.input_value(), payload)
                self.assertIsNone(control.get_attribute("onpointerover"))
                control.dispatch_event("pointerover")
                self.assertFalse(self.page.evaluate("window.__attributeProbe===1"))
                self.close_drawer()
                self.page.evaluate(
                    "([id,value])=>document.getElementById(id).value=value",
                    [backing, original],
                )
        # A typed model ID in the multi-model chips is text, never markup.
        self.page.evaluate("(v)=>{multiMode=true;multiModels=[v];renderMultiControls()}", payload)
        chip = self.page.locator("#multichips .mm-chip").first
        self.assertIn(payload, chip.inner_text())
        self.assertIsNone(chip.get_attribute("onpointerover"))
        chip.dispatch_event("pointerover")
        self.assertFalse(self.page.evaluate("window.__attributeProbe===1"))
        self.page.evaluate("multiMode=false;multiModels=[];saveMulti();renderMultiControls()")


    def test_stale_tab_cannot_classify_another_tabs_session_or_bg(self):
        self.language("en")
        self.page.select_option("#model", "gemini-2.5-pro")
        self.page.wait_for_function('lastStatusSnapshot.model === "gemini-2.5-pro"')
        self.prepare_rules()
        self.lock_rules()
        self.select_bg(self.f.bg_a)
        session_a = self.page.evaluate("lastStatusSnapshot.session_name")
        other = self.browser.new_page(viewport={"width": 1440, "height": 1000})
        self.addCleanup(other.close)
        other.on("dialog", self.handle_dialog)
        auto_app_dialogs(other)
        other.on("pageerror", lambda error: self.errors.append(str(error)))
        other.goto(self.page.url)
        other.wait_for_function(
            "lastStatusSnapshot?.workspace && document.getElementById('setupmsg').textContent === t('workspace.opened')"
        )
        first_page = self.page
        self.page = other
        try:
            other.evaluate("newSession()")
            other.wait_for_function("(s)=>lastStatusSnapshot?.session_name && lastStatusSnapshot.session_name!==s",
                                    arg=session_a)
            self.select_bg(self.f.bg_b)
        finally:
            self.page = first_page
        session_b = w.ACTIVE["state"].root.name
        calls = len(self.f.calls)
        self.page.locator("#question").fill("Classify this Baugruppe")
        self.button("chat()", "#composer").click()
        self.page.wait_for_function("!busy")
        # The stale tab gets a visible, localized refusal and no result card.
        self.assertEqual(self.page.locator(".classification-card").count(), 0)
        error = self.page.locator("#chat .message.error").inner_text()
        self.assertIn(self.page.evaluate("t('context.stale_page')"), error)
        self.assertEqual(len(self.f.calls), calls)
        self.assertEqual(w.ACTIVE["state"].root.name, session_b)
        self.assertEqual(w.ACTIVE["state"].data["history"], [])
        # The current tab still classifies its own BG_B.
        self.page = other
        try:
            self.ask("Classify this Baugruppe")
        finally:
            self.page = first_page
        self.assertIn("FIXTURE_BG_B", json.dumps(self.f.calls[-1]))
        self.assertNotIn("FIXTURE_BG_A", json.dumps(self.f.calls[-1]))
        # Reloading opens the chat of this tab again, and it can be used.
        self.page.reload()
        self.page.wait_for_function("(s)=>lastStatusSnapshot?.session_name===s && currentSessionName===s && !sessionLoading", arg=session_a)
        self.ask("Classify this Baugruppe")
        self.assertIn("FIXTURE_BG_A", json.dumps(self.f.calls[-1]))


    # ---- Classification-rule (Codebook) preparation ---------------------
    def make_pdf(self, name, pages):
        import fitz
        path = self.f.root / name
        with fitz.open() as pdf:
            for text in pages:
                pdf.new_page().insert_textbox(fitz.Rect(40, 40, 560, 800), text, fontsize=7)
            pdf.save(path)
        return path

    def record_dialogs(self):
        dialogs = []
        self.page.on("dialog", lambda dialog: dialogs.append(dialog.type))
        return dialogs

    def start_rules(self, path, model):
        self.open_drawer("rules")
        self.page.locator("#contextcodebookpath").fill(str(path))
        self.rule_model(model)
        self.button("contextSyncRule();prepareCodebook()").click()

    def card(self):
        return self.page.locator("#context-rule-summary").inner_text()

    def test_rule_preparation_shows_live_progress_without_native_dialogs_and_restores(self):
        self.language("en")
        dialogs = self.record_dialogs()
        path = self.make_pdf("Codebook 3 pages.pdf", ["Rotationseinheit: rotation-1.", "Gantry.", "Greifer."])
        gate = threading.Event()
        self.addCleanup(gate.set)

        def slow(response, prompt, system):
            gate.wait(4)
            return response
        self.f.response_transform = slow
        self.open_drawer("rules")
        self.page.locator("#contextcodebookpath").fill(str(path))
        self.rule_model("gemini-2.5-pro")
        self.assertEqual(self.page.locator("#rulemodelhint").inner_text(), "This run will use: gemini-2.5-pro")
        self.button("contextSyncRule();prepareCodebook()").click()
        self.page.wait_for_function("document.getElementById('rulejobpanel')?.innerText.includes('Finding the classes the rules define')")
        panel = self.page.locator("#rulejobpanel").inner_text()
        for text in ["Preparing", "gemini-2.5-pro", "Codebook 3 pages.pdf", "Find classes", "Elapsed"]:
            self.assertIn(text, panel)
        self.assertNotIn("%", panel)  # no invented percentage
        # While running only what the user follows: no start time, file type or call count rows.
        self.assertEqual(self.page.locator("#rulejobpanel dl").count(), 0)
        self.assertIn("Find classes", self.page.locator("#rulejobpanel .rulejob-steps li.current").inner_text())
        self.assertEqual(self.page.locator("#rulejobpanel .rulejob-steps li.done").count(), 1)
        # Switching the GUI language during the job is immediate (the language
        # save must not wait for the job's lock) and redraws the live panel.
        for language, fragment in [("de", "Die Klassen aus den Regeln"), ("zh", "正在找出"), ("en", "Finding the classes the rules")]:
            started = time.monotonic()
            self.language(language)
            self.assertLess(time.monotonic() - started, 3, language)
            self.page.wait_for_function("(f)=>document.getElementById('rulejobpanel').innerText.includes(f)", arg=fragment)
            self.assertEqual(self.page.evaluate("lastCodebookTask.state"), "running")
        for selector in ["#ruleprepare", "#rulefilepick", "#contextcodebookpath", "#rulemodel"]:
            self.assertTrue(self.page.locator(selector).is_disabled(), selector)
        for selector in ["#ruleview", "#rulereplace", "#ruledelete"]:  # only for prepared rules
            self.assertEqual(self.page.locator(selector).count(), 0, selector)
        self.close_drawer()
        self.page.wait_for_function("/^Preparing: Finding the classes$/.test(document.getElementById('context-rule-summary').innerText)")
        # A reload while the job runs resumes the same server-side status.
        self.page.reload()
        self.page.wait_for_function("lastCodebookTask && ['running','succeeded'].includes(lastCodebookTask.state)")
        self.assertNotIn(self.page.evaluate("t('error.busy')"), self.page.locator("body").inner_text())
        gate.set()
        self.page.wait_for_function("lastCodebookTask?.state === 'succeeded'", timeout=20000)
        self.page.wait_for_function("lastCodebookProfile?.status === 'draft'")
        self.assertEqual(self.card(), "Draft prepared, awaiting confirmation and lock · Codebook 3 pages.pdf")
        self.open_drawer("rules")
        panel = self.page.locator("#rulejobpanel").inner_text()
        for text in ["Prepared successfully", str(path), "PDF", "gemini-2.5-pro",
                     "Draft prepared, awaiting confirmation and lock"]:
            self.assertIn(text, panel)
        self.assertEqual(self.page.locator("#rulejobpanel dt:text-is('Pages') + dd").inner_text(), "3")
        self.assertFalse(self.page.locator("#ruleprepare").is_disabled())
        self.page.locator("#ruleview").click()
        self.page.wait_for_function('lastCodebookWorkspaceProfile?.status === "draft"')
        self.lock_rules()
        self.assertEqual(self.card(), "Locked and in use for classification · Codebook 3 pages.pdf")
        # A second reload shows the last final state.
        self.page.reload()
        self.page.wait_for_function("lastCodebookTask?.state === 'succeeded' && lastCodebookProfile?.status === 'locked'")
        self.assertEqual(dialogs, [])

    def test_class_list_too_long_is_explained_and_retry_recovers(self):
        # Locked rules make the path, picker and parser model read-only (replacing
        # them deletes the old set first), so this starts without prepared rules.
        # That a failed new preparation keeps old locked rules in effect is
        # covered at API level (test_codebook_preparation).
        self.language("en")
        self.page.context.grant_permissions(["clipboard-read", "clipboard-write"])
        dialogs = self.record_dialogs()
        path = self.make_pdf("Codebook_Baugruppenklassifikation_v2_3.pdf", ["Rotationseinheit.", "Gantry."])

        def too_long(response, prompt, system):
            if "list the classes" in system:
                response["candidates"][0]["finishReason"] = "MAX_TOKENS"
            return response
        self.f.response_transform = too_long
        self.start_rules(path, "claude-haiku-5-5")
        self.page.wait_for_function("lastCodebookTask?.state === 'failed'", timeout=20000)
        panel = self.page.locator("#rulejobpanel").inner_text()
        for text in ["Preparation failed", "answer was too long", "Finding the classes",
                     "claude-haiku-5-5"]:
            self.assertIn(text, panel)
        self.assertTrue(self.page.locator("#rulejobretry").is_enabled())
        self.assertTrue(self.page.locator("#ruleprepare").is_enabled())
        self.assertNotIn("incomplete Claude response", panel.split(self.page.evaluate("t('rulejob.details.title')"))[0])
        self.page.locator("#rulejobdetails summary").click()
        self.assertIn("incomplete Claude response (max_tokens)", self.page.locator("#rulejobdetails").inner_text())
        self.assertEqual(self.page.locator("#rulejobdiagnostics").count(), 0)  # log only, no diagnostics dump
        self.close_drawer()
        expected = ("Preparation failed: Finding the classes: answer too long\n"
                    "No locked rules are available for classification")
        self.assertEqual(self.card(), expected)
        clipped = self.page.eval_on_selector("#context-rule-summary", "n=>n.scrollHeight>n.clientHeight+1||getComputedStyle(n).webkitLineClamp!=='none'")
        self.assertFalse(clipped, "rule card text is clipped")
        for language, fragment in [("zh", "找出类别：回答太长"), ("de", "Klassen ermitteln: Antwort zu lang")]:
            self.language(language)
            self.assertIn(fragment, self.card())
            if language == "de":
                self.assertNotRegex(self.card(), r"[一-鿿]")
        self.open_drawer("rules")
        self.assertIn("war zu lang und ist unvollständig", self.page.locator("#rulejobpanel").inner_text())
        self.language("zh")
        self.assertIn("找出类别：模型的回答太长", self.page.locator("#rulejobpanel").inner_text())
        self.language("en")
        # Retry from the failure panel; the new draft can then be locked.
        self.f.response_transform = None
        self.page.locator("#rulejobretry").click()
        self.page.wait_for_function("lastCodebookTask?.state === 'succeeded'", timeout=20000)
        self.page.wait_for_function('lastCodebookWorkspaceProfile?.status === "draft"')
        self.lock_rules()
        self.assertIn("Locked and in use for classification", self.card())
        self.assertEqual(dialogs, [])

    def test_rule_model_validation_and_scope_bar_are_in_page_controls(self):
        self.language("en")
        dialogs = self.record_dialogs()
        self.assertEqual(self.page.locator("#answermodegroup").count(), 0)
        # Without confirmed materials the scope bar stays hidden.
        self.assertFalse(self.page.locator("#scopebar").is_visible())
        calls = len(self.f.calls)
        self.open_drawer("rules")
        self.assertEqual(self.page.input_value("#rulemodelselect"), "claude-sonnet-5-5")  # never chosen before
        names = self.page.eval_on_selector_all("#rulemodelselect option", "els => els.map(e => e.textContent)")
        self.assertIn("Claude Haiku 5.5 — low cost, fast", names)
        self.assertIn("Claude Sonnet 5.5", names)
        self.page.locator("#contextcodebookpath").fill(str(self.f.rules))
        self.rule_model("not a model")
        self.assertIn("is invalid", self.page.locator("#rulemodelhint").inner_text())
        self.button("contextSyncRule();prepareCodebook()").click()
        self.assertIn("is invalid", self.page.locator("#contextrulemsg").inner_text())
        self.rule_model("")
        self.button("contextSyncRule();prepareCodebook()").click()
        self.assertEqual(self.page.locator("#contextrulemsg").inner_text(), "Enter a rule-parsing model ID.")
        self.assertIsNone(self.page.evaluate("lastCodebookTask"))
        self.assertEqual(len(self.f.calls), calls)
        self.page.select_option("#rulemodelselect", "claude-haiku-5-5")
        self.assertEqual(self.page.input_value("#rulemodel"), "claude-haiku-5-5")
        # A refused start (another model task is active) is explained in the page
        # and leaves no running state or disabled controls behind.
        w.MODEL_WORK_IN_PROGRESS.set()
        try:
            self.button("contextSyncRule();prepareCodebook()").click()
            self.page.wait_for_function("document.getElementById('contextrulemsg').innerText.includes(t('error.busy'))")
        finally:
            w.MODEL_WORK_IN_PROGRESS.clear()
        self.assertIsNone(self.page.evaluate("lastCodebookTask"))
        self.assertTrue(self.page.locator("#ruleprepare").is_enabled())
        self.assertTrue(self.page.locator("#cancelchat").is_disabled())
        self.close_drawer()
        self.prepare_rules()
        self.lock_rules()
        self.select_bg(self.f.bg_a)
        # One confirmed file: no scope to choose, but the bar carries the classify button.
        self.assertTrue(self.page.locator("#scopebar").is_visible())
        self.assertEqual(self.page.locator("#scopebar .scope-chip").count(), 0)
        self.assertTrue(self.page.locator("#classifybutton").is_visible())
        self.assertEqual(dialogs, [])

    def test_file_list_closes_with_a_click_outside_and_escape(self):
        (self.f.bg_a / "Montage.txt").write_text("Montage der Achse", encoding="utf-8")
        self.prepare_rules()
        self.lock_rules()
        self.select_bg(self.f.bg_a)
        chip = self.page.locator('#scopebar [aria-expanded]')
        menu = self.page.locator("#scopebar .scope-menu")
        header = self.page.locator(".chat-header")
        for close in (lambda: self.page.locator("#chat").click(position={"x": 5, "y": 5}),
                      lambda: header.click(position={"x": 5, "y": 5}),
                      lambda: self.page.locator("#question").click(),
                      lambda: self.page.keyboard.press("Escape"),
                      chip.click):
            chip.click()
            menu.wait_for()
            self.assertEqual(chip.get_attribute("aria-expanded"), "true")
            close()
            self.assertEqual(menu.count(), 0)
            self.assertEqual(chip.get_attribute("aria-expanded"), "false")
        # A choice in the list still works, and so does a button that is clicked while the list is open.
        chip.click()
        menu.locator("button").first.click()
        self.assertTrue(self.page.evaluate("!!scopeFocusId"))
        chip.click()
        self.page.locator('#scopebar .scope-chip').first.click()
        self.assertFalse(self.page.evaluate("!!scopeFocusId"))
        self.assertEqual(menu.count(), 0)
        chip.click()
        self.page.locator("#classifybutton").click()
        self.page.locator("#chat .classify-request").first.wait_for()
        self.assertEqual(menu.count(), 0)

    def test_ready_card_guides_to_the_classify_button_and_suggests_questions(self):
        self.language("en")
        self.prepare_rules()
        self.lock_rules()
        self.select_bg(self.f.bg_a)
        card = self.page.locator("#chat .ready-card")
        card.wait_for()
        self.assertIn("facts.txt", card.locator("h3").inner_text())
        # The card only points to the one classify button above the input.
        self.assertEqual(self.page.locator("#classifybutton").count(), 1)
        self.assertEqual(card.locator(".ready-classify").inner_text().strip(),
                         self.page.evaluate("t('classify.start')"))
        questions = card.locator(".ready-question")
        self.assertGreaterEqual(questions.count(), 1)
        self.language("de")
        self.assertIn("ist bereit", card.locator("h3").inner_text())
        self.language("en")
        # A suggested question only fills the input; sending it is an ordinary explanation turn.
        question = questions.first.inner_text().strip()
        questions.first.click()
        self.assertEqual(self.page.input_value("#question"), question)
        self.assertFalse(self.page.evaluate("busy"))
        with self.page.expect_response(lambda r: r.url.endswith("/api/chat/stream")) as response:
            self.button("chat()").click()
            self.page.wait_for_function("!busy")
        payload = response.value.request.post_data_json
        self.assertEqual(payload["question"], question)
        self.assertIs(payload["require_classification"], False)
        self.assertEqual(self.page.locator(".classification-card").count(), 0)
        # The inline chip starts the same classification as the button.
        with self.page.expect_response(lambda r: r.url.endswith("/api/chat/stream")) as response:
            card.locator(".ready-classify").click()
            self.page.wait_for_function("!busy")
        self.assertIs(response.value.request.post_data_json["require_classification"], True)
        self.page.locator(".classification-card").first.wait_for()
        # Without locked rules the card above the conversation says so and offers no classify chip.
        self.page.evaluate("renderStatus({...lastStatusSnapshot,bg_context:null})")
        self.assertIn("No classification rules locked", card.inner_text())
        self.assertEqual(card.locator(".ready-classify").count(), 0)
        self.page.evaluate("api('/api/status').then(renderStatus)")
        self.page.wait_for_function("document.querySelectorAll('#chat .ready-card .ready-classify').length===1")

    def test_connection_dot_is_green_only_after_a_test_since_this_start(self):
        self.language("en")
        model = self.page.evaluate("selectedModel()")
        old = {"tests": {model: {"ok": True, "tested_at": "2020-01-01T09:00:00+01:00"}},
               "started_at": "2026-01-01T09:00:00+01:00"}
        self.page.route("**/api/model-tests", lambda route: route.fulfill(json=old))
        self.page.evaluate("loadModelStatus()")
        self.page.wait_for_function("document.getElementById('modelstatus').textContent.includes('Not tested since this start')")
        self.assertEqual(self.page.get_attribute("#modeltestbutton", "data-state"), "untested")
        self.page.unroute("**/api/model-tests")
        self.button("testModel()").click()
        self.page.wait_for_function("document.getElementById('modeltestbutton').dataset.state==='ok'")

    def test_classify_button_is_the_only_classification_trigger(self):
        self.language("en")
        # Without a confirmed assembly there is no classify button.
        self.assertEqual(self.page.locator("#classifybutton").count(), 0)
        self.prepare_rules()
        self.lock_rules()
        self.select_bg(self.f.bg_a)
        button = self.page.locator("#classifybutton")
        self.assertEqual(button.inner_text().strip(), self.page.evaluate("t('classify.start')"))
        self.assertIn("start", button.get_attribute("class"))
        # A typed first question no longer classifies by itself.
        with self.page.expect_response(lambda r: r.url.endswith("/api/chat/stream")) as response:
            self.ask("Explain the motor evidence")
        self.assertIs(response.value.request.post_data_json["require_classification"], False)
        self.assertEqual(self.page.locator(".classification-card").count(), 0)
        self.assertEqual(button.inner_text().strip(), self.page.evaluate("t('classify.start')"))
        # The button sends a fixed request for all files and keeps a typed draft.
        self.page.locator("#question").fill("draft stays")
        with self.page.expect_response(lambda r: r.url.endswith("/api/chat/stream")) as response:
            button.click()
            self.page.wait_for_function("!busy")
        payload = response.value.request.post_data_json
        self.assertIs(payload["require_classification"], True)
        self.assertEqual(payload["focus_source_id"], "")
        self.assertEqual(payload["question"], self.page.evaluate("t('classify.request')"))
        self.assertEqual(self.page.input_value("#question"), "draft stays")
        self.assertEqual(self.page.locator("#chat .classify-request").count(), 1)
        self.assertNotIn(payload["question"], self.page.locator("#chat .message.user").all_inner_texts())
        # A classification shows its range next to the request tag, not in a line above the answer.
        request = self.page.locator("#chat .classify-request").last
        self.assertEqual(request.locator(".chip").count(), 1)
        scope_lines = self.page.locator("#chat .scope-tag").count()
        range_en = request.locator(".chip").inner_text()
        self.language("de")
        self.assertNotEqual(request.locator(".chip").inner_text(), range_en)  # follows the language
        self.assertIn("Bereich", request.locator(".chip").inner_text())
        self.language("en")
        # The progress card has the same rounded frame as the answer.
        radius = self.page.evaluate(
            "[...document.querySelectorAll('#chat .message.assistant')].map(n=>getComputedStyle(n).borderTopLeftRadius)")
        self.assertTrue(radius and set(radius) == {"14px"}, radius)
        self.assertIn("Rotationseinheit", self.page.locator(".classification-card").first.inner_text())
        # Classified: the result stays beside the button, which becomes secondary.
        self.page.wait_for_function("lastStatusSnapshot.last_classification?.label==='Rotationseinheit'")
        self.assertIn("Rotationseinheit", self.page.locator("#scopebar .classify-result").inner_text())
        self.assertEqual(button.inner_text().strip(), self.page.evaluate("t('classify.again')"))
        self.assertIn("again", button.get_attribute("class"))
        cards = self.page.locator(".classification-card").count()
        self.page.locator("#question").fill("")
        self.ask("Explain the motor evidence again")
        self.assertEqual(self.page.locator(".classification-card").count(), cards)
        self.assertEqual(self.page.locator("#chat .scope-tag").count(), scope_lines + 1)
        self.assertIn("Rotationseinheit", self.page.locator("#scopebar .classify-result").inner_text())
        # Reload and language switch keep the request as a tag, not a user message.
        self.page.reload()
        self.page.wait_for_function("lastStatusSnapshot?.last_classification?.label==='Rotationseinheit'")
        self.page.locator("#chat .classify-request").first.wait_for()
        self.assertEqual(self.page.locator("#chat .message.user").filter(
            has_text=self.page.evaluate("t('classify.request')")).count(), 0)
        self.language("de")
        self.assertIn(self.page.evaluate("t('classify.request_tag')"),
                      self.page.locator("#chat .classify-request").first.inner_text())
        self.assertEqual(self.page.locator("#classifybutton").inner_text().strip(), "Erneut klassifizieren")

    def test_typed_rule_model_needs_confirmation_before_preparing(self):
        self.language("en")
        self.open_drawer("rules")
        self.page.locator("#contextcodebookpath").fill(str(self.f.rules))
        self.page.select_option("#rulemodelselect", "__custom__")
        self.page.locator("#rulemodel").fill("gemini-3.5-flash")
        # Typed but not confirmed: no "this run will use" yet, and preparing is refused.
        self.assertEqual(self.page.locator("#rulemodelhint").inner_text(), self.page.evaluate("t('rulejob.model_confirm_needed')"))
        calls = len(self.f.calls)
        self.button("contextSyncRule();prepareCodebook()").click()
        self.assertEqual(self.page.locator("#contextrulemsg").inner_text(), self.page.evaluate("t('rulejob.model_confirm_first')"))
        self.assertIsNone(self.page.evaluate("lastCodebookTask"))
        self.assertEqual(len(self.f.calls), calls)
        # Enter confirms as well as the button.
        self.page.locator("#rulemodel").press("Enter")
        self.assertEqual(self.page.locator("#rulemodelhint").inner_text(), "This run will use: gemini-3.5-flash")
        # Without prepared rules the status panel says so; there is no second box.
        self.assertEqual(self.page.locator("#ruleeffective").count(), 0)
        self.assertIn(self.page.evaluate("t('rulews.not_prepared')"), self.page.locator("#rulejobpanel").inner_text())

    def test_txt_rules_prepare_and_show_text_block_references(self):
        self.language("de")
        path = self.f.root / "Regeln ü.txt"
        path.write_text("Rotationseinheit: Die Hauptfunktion ist die Drehung. Regel rotation-1.\n\nGrenzfall: Größe ist kein Kriterium.",
                        encoding="utf-16")
        self.prepare_rules(path=path)
        workspace = self.page.locator(".codebook-workspace").inner_text()
        self.assertIn(self.page.evaluate("t('rulews.evidence_passages')"), workspace)
        self.assertNotIn(self.page.evaluate("t('rulews.evidence_pages')"), workspace)
        self.assertIn("OCR: für TXT nicht anwendbar", workspace)
        self.open_drawer("rules")
        self.assertIn("PDF / DOCX / TXT", self.page.locator("#contextdrawerbody").inner_text())
        panel = self.page.locator("#rulejobpanel").inner_text()
        for text in ["Erfolgreich vorbereitet", "TXT", "utf-16", self.page.evaluate("t('rulejob.panel.blocks')")]:
            self.assertIn(text, panel)
        self.assertNotRegex(panel.replace(str(path.parent), ""), r"[一-鿿]")  # the temp folder name is CJK

    def test_rule_preparation_stop_closes_job_and_reenables_controls(self):
        self.language("en")
        from docx import Document
        document = Document()
        for index in range(9):
            document.add_paragraph(f"Rule section {index}: " + "detail " * 520)
        path = self.f.root / "Long rules.docx"
        document.save(path)
        gate = threading.Event()
        self.addCleanup(gate.set)
        self.f.response_transform = lambda response, prompt, system: (gate.wait(3), response)[1]
        self.start_rules(path, "gemini-2.5-pro")
        self.page.wait_for_function("document.getElementById('rulejobpanel')?.innerText.includes('Finding the classes the rules define')")
        self.page.locator("#rulejobstop").click()
        self.page.wait_for_function("lastCodebookTask?.state === 'cancelled'", timeout=15000)
        panel = self.page.locator("#rulejobpanel").inner_text()
        self.assertIn("Rule preparation was cancelled; no rules were saved.", panel)
        self.assertTrue(self.page.locator("#ruleprepare").is_enabled())
        self.assertTrue(self.page.locator("#cancelchat").is_disabled())
        self.close_drawer()
        self.assertEqual(self.card(), "Rule preparation cancelled\nNo locked rules are available for classification")
        self.assertEqual(w.load_codebook_profile(), {})
        self.assertFalse(w.MODEL_WORK_IN_PROGRESS.is_set())

    def test_original_rules_are_shown_with_passage_numbers_and_open_points(self):
        self.language("en")
        path = self.make_pdf("Codebook original.pdf", ["1 Rotationseinheit\nRotationseinheit: rotation-1.", "Gantry."])

        def classes(response, prompt, system):
            if "list the classes" in system:
                response["candidates"][0]["content"]["parts"][0]["text"] = json.dumps({"classes": [
                    {"name": "Rotationseinheit", "quote": "Rotationseinheit: rotation-1."}, {"name": "Schwenker", "quote": ""}]})
            return response
        self.f.response_transform = classes
        self.prepare_rules(path=path)
        workspace = self.page.locator(".codebook-workspace").inner_text()
        for text in ["Original rule text", "[S1-1]", "[S2-1]", "Gantry.", "In the text: Rotationseinheit: rotation-1."]:
            self.assertIn(text, workspace)
        self.assertNotIn(self.page.evaluate("t('rulews.global_rules')"), workspace)
        self.language("de")
        self.assertIn("Schwenker", self.page.locator(".codebook-workspace .card.error").inner_text())
        self.assertIn("Originaltext der Regeln", self.page.locator(".codebook-workspace").inner_text())

    def test_light_and_dark_theme_switch_and_persist(self):
        """Light is the default; dark is chosen in the picker and kept after a reload and on the batch page."""
        def background():
            return self.page.evaluate("getComputedStyle(document.body).backgroundColor")
        self.page.evaluate("localStorage.removeItem('workbench.theme')")
        self.page.reload()
        self.page.wait_for_function("document.documentElement.dataset.theme === 'light'")
        self.assertEqual(self.page.locator("#themepicker").input_value(), "light")
        self.assertEqual(background(), "rgb(239, 241, 242)")
        light = background()
        self.page.select_option("#themepicker", "dark")
        self.assertEqual(self.page.evaluate("document.documentElement.dataset.theme"), "dark")
        self.assertNotEqual(background(), light)
        self.page.reload()
        self.page.wait_for_function("document.documentElement.dataset.theme === 'dark'")
        self.assertEqual(self.page.locator("#themepicker").input_value(), "dark")
        options = self.page.locator("#themepicker option").all_inner_texts()
        self.assertNotIn("浅色", options)
        self.page.goto(self.page.url.split("#")[0].rstrip("/") + "/evaluation")
        self.page.wait_for_function("window.evaluationReady === true")
        self.assertEqual(self.page.evaluate("document.documentElement.dataset.theme"), "dark")
        self.page.evaluate("localStorage.removeItem('workbench.theme')")
        self.page.reload()
        self.page.wait_for_function("window.evaluationReady === true")
        self.assertEqual(self.page.evaluate("document.documentElement.dataset.theme"), "light")
        self.page.go_back()
        self.page.select_option("#themepicker", "light")
        self.assertEqual(background(), light)
        self.completed("theme switch")

    def test_only_the_conversation_scrolls(self):
        """Top bar, chat header and question field stay in view at every browser zoom."""
        page = self.page
        page.evaluate("""() => {for (let i = 0; i < 12; i++) {message('Frage ' + i, 'user');
            message('Die Baugruppe enthaelt einen Greifer mit Sensor. '.repeat(12))}}""")
        for width, height in ((2866, 1400), (1920, 940), (1280, 627), (960, 470), (768, 376), (640, 313), (480, 235)):
            with self.subTest(width=width):
                page.set_viewport_size({"width": width, "height": height})
                page.mouse.move(width / 2, page.eval_on_selector(
                    "#chat", "n => {let r = n.getBoundingClientRect(); return (r.top + r.bottom) / 2}"))
                for wheel in (99999, -99999):
                    page.mouse.wheel(0, wheel)
                    page.wait_for_function(
                        "end => {let c = $('chat'); return end ? c.scrollTop + c.clientHeight > c.scrollHeight - 2 : c.scrollTop === 0}",
                        arg=wheel > 0)
                    self.assertEqual(page.evaluate("scrollY"), 0)
                    for part in (".topbar", ".chat-header", ".header-action", "#question", "#composertools"):
                        box = page.locator(part).first.bounding_box()
                        self.assertGreaterEqual(box["y"], 0, part)
                        self.assertLessEqual(box["y"] + box["height"], height, part)
                self.assertGreater(page.eval_on_selector("#chat", "n => n.clientHeight"), 40)
        page.set_viewport_size({"width": 1440, "height": 900})
        page.wait_for_timeout(200)
        # New text keeps the end in view, but does not pull the user away from what they read.
        page.evaluate("$('chat').scrollTop = 1e9; followChat(() => $('chat').lastChild.append('neu '.repeat(900)))")
        self.assertLess(page.evaluate("$('chat').scrollHeight - $('chat').scrollTop - $('chat').clientHeight"), 2)
        page.evaluate("$('chat').scrollTop = 200; followChat(() => message('mehr'))")
        self.assertEqual(page.evaluate("$('chat').scrollTop"), 200)
        # The rule review starts at its beginning, not where the conversation was.
        page.evaluate("$('chat').scrollTop = 1e9; openRuleArea()")
        self.assertEqual(page.evaluate("$('chat').scrollTop"), 0)
        self.completed("fixed frame")

    def slow_answers(self, seconds):
        def slow(response, _prompt, system):
            if "You are the Bosch Assembly Assistant" in system:
                time.sleep(self.answer_delay)
            return response
        self.answer_delay = seconds
        self.f.response_transform = slow

    def test_materials_before_rules_and_result_survives_reload(self):
        """The order of materials and rules does not matter, and a classification is still there after F5."""
        page = self.page
        self.language("en")
        self.open_drawer("materials")
        page.locator("#contexttargetpath").fill(str(self.f.bg_a))
        page.locator("#contexttargetpath").press("Enter")
        page.locator("input.tree-file").first.wait_for(state="attached")
        page.locator("#confirmmaterials").click()
        self.materials_done()
        page.wait_for_function("$('chat').innerText.includes('is ready')")  # says what is prepared, also without rules
        self.assertEqual(page.locator("#chooserules").inner_text(), "Choose rules")
        self.ask("What does the motor do?")
        self.prepare_rules()
        self.lock_rules()
        page.wait_for_function("document.querySelector('.chat-divider') && $('classifybutton')")
        self.assertIn("What does the motor do?", page.locator("#chat").inner_text())
        self.assertTrue(page.locator("#contextguard").is_hidden())
        page.wait_for_timeout(400)
        page.screenshot(path=str(OUTPUT / "order-rules-after-materials.png"))
        page.locator("#classifybutton").click()
        page.wait_for_function("!busy && document.querySelector('.result-card')")
        label = page.locator(".result-card").inner_text()
        page.reload()
        page.wait_for_function("lastStatusSnapshot && document.querySelector('.result-card')")
        self.assertEqual(page.locator(".result-card").inner_text(), label)
        self.assertEqual(page.locator(".coverage-card").count(), 1)
        self.assertEqual(page.locator(".chat-divider").count(), 1)
        page.screenshot(path=str(OUTPUT / "result-after-reload.png"))
        self.completed("materials before rules")

    def two_chats(self):
        """Chat A (default) is open, chat B was used last and is first in the list."""
        page = self.page
        self.language("en")
        self.prepare_rules()
        self.lock_rules()
        self.select_bg(self.f.bg_a)
        self.classify_and_wait()
        self.select_bg(self.f.bg_b)
        self.classify_and_wait()
        other = page.evaluate("shownChat()")
        self.open_chat("default")
        page.wait_for_function("name => document.querySelector('.session-row')?.dataset.name === name", arg=other)
        return other

    def classify_and_wait(self):
        self.page.locator("#classifybutton").click()
        self.page.wait_for_function("!busy && document.querySelector('.result-card') && lastStatusSnapshot.last_classification?.current")

    def open_chat(self, name):
        self.page.evaluate("name => openSessionByName(name)", name)
        self.page.wait_for_function("name => shownChat() === name && currentSessionName === name && !sessionLoading", arg=name)

    def hold_answers(self):
        gate = threading.Event()
        self.addCleanup(gate.set)
        def held(response, _prompt, system):
            if "You are the Bosch Assembly Assistant" in system:
                gate.wait(20)
            return response
        self.f.response_transform = held
        return gate

    def test_reload_during_an_answer_stays_in_the_chat_and_shows_the_answer(self):
        """One model, several models and the classify button: same chat, and the answer appears by itself."""
        page = self.page
        other = self.two_chats()
        asks = {"question": "chat({question: 'And why?'})", "button": "startClassification()",
                "models": "chat({question: 'Compare', models: ['gemini-2.5-pro', 'claude-haiku-5-5'], requireClassification: true})"}
        for kind, ask in asks.items():
            with self.subTest(kind=kind):
                self.open_chat(other)  # so that the chat of the question is not the first one
                self.open_chat("default")
                before = page.evaluate("historyLength")
                gate = self.hold_answers()
                page.evaluate(ask + ";0")
                page.wait_for_function("busy")
                page.locator("#chat .processing-card.waiting").last.wait_for()
                page.reload()
                page.wait_for_function("typeof followed !== 'undefined' && followed?.card?.isConnected")
                self.assertEqual(page.evaluate("shownChat()"), "default")
                self.assertEqual(page.locator(".session-row.active").get_attribute("data-name"), "default")
                self.assertEqual(page.locator(".session-row .session-busy").count(), 1)
                self.assertTrue(page.locator("#cancelchat").is_visible())
                self.assertIn("BG_A", page.locator("#chatname").inner_text())
                page.screenshot(path=str(OUTPUT / f"reload-{kind}-running.png"))
                gate.set()
                page.wait_for_function("before => !followed && historyLength === before + 2", arg=before, timeout=15000)
                self.assertEqual(page.evaluate("shownChat()"), "default")
                self.assertEqual(page.locator(".session-busy").count(), 0)
                self.assertEqual(page.locator("#chat .processing-card, #chat .message.error, #chat .chat-divider").count(), 0)
                self.assertEqual(page.input_value("#question"), "")
        page.screenshot(path=str(OUTPUT / "reload-done.png"))
        self.completed("reload during an answer")

    def test_other_chats_can_be_read_while_an_answer_is_written(self):
        page = self.page
        other = self.two_chats()
        gate = self.hold_answers()
        page.locator("#question").fill("Long question")
        page.keyboard.press("Enter")
        page.locator("#chat .processing-card.waiting").wait_for()
        self.open_chat(other)
        self.assertEqual(page.locator("#chat .processing-card").count(), 0)
        self.assertEqual(page.locator("#chat .result-card").count(), 1)
        self.assertEqual(page.locator(".session-row:has(.session-busy)").get_attribute("data-name"), "default")
        page.locator("#question").fill("Not yet")
        page.keyboard.press("Enter")
        self.assertIn("Another chat is still being answered", page.locator("#notice-toast").inner_text())
        self.assertEqual(page.input_value("#question"), "Not yet")
        page.screenshot(path=str(OUTPUT / "other-chat-while-answering.png"))
        self.open_chat("default")  # back: question and waiting card are there again
        self.assertEqual(page.locator("#chat .message.user").inner_text(), "Long question")
        self.assertEqual(page.locator("#chat .processing-card").count(), 1)
        self.open_chat(other)
        gate.set()
        page.wait_for_function("!followed", timeout=15000)
        self.assertEqual(page.evaluate("shownChat()"), other)  # the page does not jump
        page.wait_for_function("$('notice-toast').textContent.includes('is ready')")
        self.assertEqual(page.locator("#chat .message.user").count(), 0)
        self.open_chat("default")
        self.assertEqual(page.locator("#chat .message.user").inner_text(), "Long question")
        self.ask("Now it works")
        self.completed("other chats while answering")

    def test_every_tab_keeps_its_own_chat_on_reload(self):
        page = self.page
        other = self.two_chats()
        second = self.browser.new_page(viewport={"width": 1440, "height": 1000})
        second.goto(page.url)
        second.wait_for_function("typeof lastStatusSnapshot !== 'undefined' && lastStatusSnapshot && currentSessionName && !sessionLoading")
        second.evaluate("name => openSessionByName(name)", other)
        second.wait_for_function("name => shownChat() === name && currentSessionName === name", arg=other)
        page.reload()
        page.wait_for_function("typeof lastStatusSnapshot !== 'undefined' && lastStatusSnapshot && currentSessionName && !sessionLoading")
        self.assertEqual(page.evaluate("shownChat()"), "default")
        second.reload()
        second.wait_for_function("typeof lastStatusSnapshot !== 'undefined' && lastStatusSnapshot && currentSessionName && !sessionLoading")
        self.assertEqual(second.evaluate("shownChat()"), other)
        # The chat of the first tab is deleted: it opens the last used one and says why.
        second.evaluate("api('/api/session/delete', {method: 'POST', body: JSON.stringify({confirmed: true, name: 'default'})})")
        page.reload()
        page.wait_for_function("typeof shownChat !== 'undefined' && $('notice-toast')?.textContent.includes('was deleted')")
        self.assertEqual(page.evaluate("shownChat()"), other)
        second.close()
        self.completed("one chat per tab")

    def test_new_rules_change_an_old_chat_only_with_the_next_question(self):
        page = self.page
        self.two_chats()
        profile = w.load_codebook_profile()
        profile["draft"]["classes"][0]["name"] = "Neue Klasse"
        w.save_codebook_profile(profile)
        page.reload()
        page.wait_for_function("typeof lastStatusSnapshot !== 'undefined' && lastStatusSnapshot?.rules_updated && document.querySelector('.result-card')")
        self.assertEqual(page.locator("#chat .chat-divider, #chat .earlier").count(), 0)
        self.assertIn("The rules were updated", page.locator("#contextguard").inner_text())
        page.wait_for_timeout(300)
        page.screenshot(path=str(OUTPUT / "rules-updated-hint.png"))
        self.classify_and_wait()
        self.assertEqual(page.locator("#chat .chat-divider").count(), 1)
        self.assertEqual(page.locator("#chat .result-card .old-rules").count(), 1)
        self.assertTrue(page.locator("#contextguard").is_hidden())
        self.assertIn("Neue Klasse", page.locator("#chat .result-card").last.inner_text())
        page.evaluate("loadHistory()")
        page.wait_for_function("document.querySelectorAll('#chat .chat-divider').length === 1")
        self.completed("new rules in an old chat")

    def test_reload_while_the_program_reads_files_opens_the_chat_afterwards(self):
        page = self.page
        self.ask("First question")
        self.assertTrue(w.LOCK.acquire(timeout=5))
        try:
            page.reload()
            page.wait_for_function("typeof restoringWork !== 'undefined' && restoringWork")
        finally:
            w.LOCK.release()
        page.wait_for_function("!restoringWork && lastStatusSnapshot && $('chat').innerText.includes('First question')")
        self.assertEqual(page.locator("#startupnotice").count(), 0)
        self.completed("reload while busy")

    def test_question_field_lines_ime_and_draft(self):
        page = self.page
        field = page.locator("#question")
        field.fill("ni hao")
        page.evaluate("$('question').dispatchEvent(new KeyboardEvent('keydown', {key: 'Enter', isComposing: true, bubbles: true}))")
        page.wait_for_timeout(200)
        self.assertEqual(page.locator("#chat .message.user").count(), 0)  # Enter only picked a character
        field.fill("one")
        one_line = field.bounding_box()["height"]
        page.keyboard.press("Shift+Enter")
        page.keyboard.insert_text("two\nthree")
        self.assertEqual(page.input_value("#question"), "one\ntwo\nthree")
        self.assertGreater(field.bounding_box()["height"], one_line + 30)
        field.fill("line\n" * 40)
        self.assertLess(field.bounding_box()["height"], 160)
        field.fill("draft of this chat")
        page.reload()
        page.wait_for_function("typeof lastStatusSnapshot !== 'undefined' && $('question').value === 'draft of this chat'")
        page.evaluate("newSession()")
        page.wait_for_function("$('question').value === ''")
        page.evaluate("openSessionByName('default')")
        page.wait_for_function("$('question').value === 'draft of this chat'")
        self.completed("question field")

    def test_every_chat_can_be_reached_and_busy_clicks_say_why(self):
        page = self.page
        self.language("en")
        base = w.ACTIVE["state"].root.parent
        for number in range(37):
            (base / f"old_{number:02d}").mkdir()
        page.reload()
        page.wait_for_function("lastStatusSnapshot && document.querySelectorAll('.session-row').length >= 10 && !sessionLoading")
        self.assertGreater(page.evaluate("$('sessionlist').scrollHeight - $('sessionlist').clientHeight"), 0)
        for _ in range(8):
            page.evaluate("$('sessionlist').scrollTop = 1e9")
            page.wait_for_timeout(250)
        self.assertEqual(page.locator(".session-row").count(), 38)
        self.slow_answers(1.5)
        page.locator("#question").fill("Slow question")
        page.keyboard.press("Enter")
        page.wait_for_function("busy")
        self.assertTrue(page.locator("#cancelchat").is_visible())
        self.assertFalse(self.button("chat()", "#composer").is_visible())
        page.locator("#newsessionbutton").click()
        self.assertIn("still being answered", page.locator("#notice-toast").inner_text())
        page.screenshot(path=str(OUTPUT / "busy-notice.png"))
        page.locator("#question").fill("Next question")
        page.keyboard.press("Enter")
        self.assertEqual(page.input_value("#question"), "Next question")  # kept, not lost
        page.wait_for_function("!busy", timeout=15000)
        self.assertFalse(page.locator("#cancelchat").is_visible())
        self.assertEqual(page.locator("#chat .message.user").count(), 1)
        self.completed("chat list and busy notice")

    def test_chat_titles_answer_format_and_side_cards(self):
        page = self.page
        self.language("de")
        title = "document.querySelector('.session-row.active .session-title').textContent"
        self.assertEqual(page.evaluate(title), "default")
        self.prepare_rules()
        self.lock_rules()
        self.select_bg(self.f.bg_a)
        page.wait_for_function(title + " === 'BG_A'")
        page.locator("#classifybutton").click()
        page.wait_for_function("!busy && document.querySelector('.result-card')")
        page.wait_for_function(title + " === 'BG_A · Rotationseinheit'")
        self.assertIn("Konfidenz hoch", page.locator(".result-card").inner_text())
        self.assertIn("Konfidenz hoch", page.locator(".classify-control").inner_text())
        self.assertEqual(page.locator("#context-material-summary").inner_text(), "BG_A · 1 Datei")
        self.assertEqual(page.locator("#context-material-summary").locator("..").get_attribute("title"), str(self.f.bg_a))
        self.assertRegex(page.locator("#context-audit-summary").inner_text(), r"^\d+ / \d+ Token · (< )?\$0\.\d{4}$")
        # The model's Markdown is shown as headings, lists, bold and tables; HTML in it stays text.
        answer = "## Funktion\n- **Motor** dreht <img src=x onerror=boom()>\n1. Achse\n\n| Teil | Rolle |\n|---|---|\n| Motor | Antrieb |\n\nNr. 5**7 und `A*B`"
        page.evaluate("text => showAnswer({answer: text}, null)", answer)
        shown = page.locator("#chat .rich").last
        self.assertEqual([shown.locator(tag).count() for tag in ("h4", "li", "b", "td", "code", "img")], [1, 2, 1, 2, 1, 0])
        self.assertIn("<img src=x onerror=boom()>", shown.inner_text())
        self.assertIn("Nr. 5**7", shown.inner_text())
        page.context.grant_permissions(["clipboard-read", "clipboard-write"])
        shown.locator(".copy-answer").click()
        page.wait_for_function("$('notice-toast').textContent === t('chat.copied')")
        self.assertEqual(page.evaluate("navigator.clipboard.readText()"), answer)
        page.screenshot(path=str(OUTPUT / "answer-format.png"))
        # Rules removed: the old result says so, the class leaves the title, the next step is offered.
        self.open_drawer("rules")
        page.evaluate("deleteCodebook()")
        page.wait_for_function("document.querySelector('.old-rules') && $('chooserules')")
        self.close_drawer()
        page.evaluate("refreshChatTitle()")
        page.wait_for_function(title + " === 'BG_A'")
        # A name given by hand stays.
        page.evaluate("api('/api/session/rename', {method: 'POST', body: JSON.stringify({name: 'Mein Name', source: currentSessionName})}).then(() => loadSessions(true))")
        page.wait_for_function(title + " === 'Mein Name'")
        self.open_drawer("materials")
        page.locator("#contexttargetpath").fill(str(self.f.bg_b))
        page.locator("#contexttargetpath").press("Enter")
        page.wait_for_function("path => lastTargetTreePayload?.tree?.path === path", arg=str(self.f.bg_b))
        page.locator("#confirmmaterials").click()
        page.wait_for_function("lastStatusSnapshot.materials?.name === 'BG_B'")
        page.wait_for_timeout(500)
        # Another folder is a new chat with its own title.
        self.assertEqual(page.evaluate(title), "BG_B")
        self.assertIn("Mein Name", page.locator("#sessionlist, .session-row").all_inner_texts())
        self.completed("titles, format, side cards")

    def test_progress_and_ready_rules_and_missing_folder_are_told(self):
        page = self.page
        self.language("en")
        self.slow_answers(3)
        page.locator("#question").fill("How long?")
        page.keyboard.press("Enter")
        page.wait_for_function("/· \\d+ s/.test(document.querySelector('[data-process-time]')?.textContent)", timeout=6000)
        page.wait_for_function("document.querySelector('.processing-card.waiting')")
        page.wait_for_function("!busy", timeout=15000)
        self.assertEqual(page.locator(".processing-card.waiting").count(), 0)
        self.assertLess(page.locator(".processing-card.done").last.bounding_box()["height"], 45)  # one line
        self.open_drawer("materials")
        page.locator("#contexttargetpath").fill(str(self.f.root / "BG_missing"))
        page.locator("#contexttargetpath").press("Enter")
        page.wait_for_function("$('treestatus').textContent.includes('was not found')")
        self.assertIn("BG_missing", page.locator("#treestatus").inner_text())
        self.close_drawer()
        # Rules that become ready while the window is closed do not open by themselves.
        gate = threading.Event()
        self.addCleanup(gate.set)
        self.f.response_transform = lambda response, *_: (gate.wait(10), response)[1]
        self.open_drawer("rules")
        page.locator("#contextcodebookpath").fill(str(self.f.rules))
        self.button("contextSyncRule();prepareCodebook()").click()
        page.wait_for_function("codebookRunning()")
        self.close_drawer()
        gate.set()
        page.wait_for_function("$('notice-toast')?.querySelector('button')", timeout=20000)
        self.assertFalse(page.evaluate("$('chat').classList.contains('codebook-workspace')"))
        page.locator("#notice-toast button").click()
        page.wait_for_function("$('chat').classList.contains('codebook-workspace')")
        # The bar with the buttons sits on the lower edge of the review.
        page.set_viewport_size({"width": 1366, "height": 560})
        page.wait_for_timeout(500)
        gap = page.evaluate("$('chat').getBoundingClientRect().bottom - document.querySelector('.workspace-actions').getBoundingClientRect().bottom")
        self.assertLess(gap, 3)
        self.completed("progress, ready rules, missing folder")

    def test_batch_problems_at_once_progress_in_the_chat_and_no_labels(self):
        import evaluation_page as ep
        from test_batch_classification import write_dataset, write_image
        from test_evaluation_page import FakeFarm
        FakeFarm.calls, FakeFarm.delay, FakeFarm.gate = [], 0.6, None
        for patcher in (patch.object(ep, "BATCH_CONNECTOR", FakeFarm), patch.object(ep, "BATCH", ep.BatchState()),
                        patch.object(ep, "_farm", lambda: ("browser-key", "http://farm.test/api"))):
            patcher.start()
            self.addCleanup(patcher.stop)
        rows = []
        for number in range(1, 7):
            write_image(self.f.root / f"BG{number}" / "foto.png")
            rows.append({"SAP-Nummer": str(number), "Data_Folder_Path": str(self.f.root / f"BG{number}")})
        write_dataset(self.f.root / "dataset.xlsx", rows)
        (self.f.root / "P1.txt").write_text('Classify. Answer {"class_label": "..."}', encoding="utf-8")
        page = self.page
        self.language("en")
        page.click("#evaluationlink")
        page.wait_for_function("$('batchframe').contentWindow.evaluationReady === true")
        frame = next(item for item in page.frames if "/evaluation" in item.url)
        frame.click("#tab_eval")
        self.assertIn("import first", frame.locator("#evalversion").inner_text())
        frame.click("#evalimport")
        self.assertTrue(frame.locator("#importpath").is_visible())
        frame.click("#tab_batch")
        frame.fill("#b_excel", str(self.f.rules))  # not an Excel file
        frame.fill("#b_runs", "0")
        frame.click("#b_start")
        frame.wait_for_function("document.querySelectorAll('.problems li').length >= 3")
        self.assertEqual({node.get_attribute("id") for node in frame.locator(".bad").all()}, {"b_excel", "b_prompt", "b_runs"})
        page.screenshot(path=str(OUTPUT / "batch-problems.png"))
        frame.fill("#b_excel", str(self.f.root / "dataset.xlsx"))
        self.assertEqual(frame.locator("#b_excel.bad").count(), 0)
        frame.fill("#b_runs", "1")
        frame.fill("#b_workers", "1")
        frame.select_option("#b_mode", "image")
        frame.fill("#b_out", str(self.f.root / "out"))
        frame.fill("#b_prompt", str(self.f.root / "P1.txt"))
        frame.dispatch_event("#b_prompt", "change")
        frame.wait_for_function("!document.getElementById('rulemodal').hidden && rpDoc && classState === 'ready'")
        frame.click("#rm_lock")
        frame.wait_for_function("document.getElementById('rulemodal').hidden")
        frame.click("#b_start")
        frame.wait_for_function("batch.status === 'running'")
        page.wait_for_timeout(700)
        self.assertLess(frame.locator("#batchstatus .bar").bounding_box()["y"], page.viewport_size["height"])
        page.click("#modechat")
        page.wait_for_function("/^\\d+\\/6$/.test($('evaluationlink').dataset.badge)")
        page.reload()  # the progress is also found again after a reload
        page.wait_for_function("typeof askBatchState !== 'undefined' && /^\\d+\\/6$/.test($('evaluationlink').dataset.badge)")
        page.screenshot(path=str(OUTPUT / "batch-progress-in-chat.png"))
        page.wait_for_function("$('evaluationlink').dataset.badge === '✓'", timeout=20000)
        self.assertIn("6/6", page.locator("#notice-toast").inner_text())
        page.locator("#notice-toast button").click()
        page.wait_for_function("document.body.classList.contains('mode-batch') && !$('evaluationlink').dataset.badge")
        self.completed("batch problems and progress")

    def test_random_order_of_clicks_keeps_the_page_usable(self):
        """Real users do not follow the intended order: click around at random and check the page after each round."""
        import random
        page, chance = self.page, random.Random(int(os.getenv("WORKBENCH_MONKEY_SEED") or 7))
        self.slow_answers(0.2)
        failed = []
        page.on("response", lambda r: failed.append((r.status, r.url)) if r.status >= 500 else None)
        page.route("**/api/pick/**", lambda route: route.fulfill(json={"path": ""}))
        find = """() => {window.found = [...(document.querySelector('#appconfirm') || document).querySelectorAll('button,summary,select,.session-row,input[type=checkbox]')]
            .filter(node => {if (node.disabled || node.closest('#batchframe')) return false; let r = node.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2;
              if (!r.width || x < 0 || y < 0 || x > innerWidth || y > innerHeight) return false; let top = document.elementFromPoint(x, y); return top && node.contains(top)});
            return found.map(node => node.id || node.getAttribute('onclick') || node.textContent.trim().slice(0, 30))}"""
        steps = []
        for number in range(int(os.getenv("WORKBENCH_MONKEY_STEPS") or 120)):
            dice = chance.random()
            if dice < .15:
                steps.append("ask")
                page.evaluate("text => {setQuestion(text); chat()}", f"Question {number}")
            elif dice < .2:
                steps.append("Escape")
                page.keyboard.press("Escape")
            elif dice < .23:
                steps.append("reload")
                page.reload()
                page.wait_for_function("typeof restoringWork !== 'undefined' && lastStatusSnapshot")
            elif dice < .3:
                steps.append("paths")
                page.evaluate("""([bg, rules]) => {let target = $('contexttargetpath'), book = $('contextcodebookpath');
                    if (book && !book.disabled) {book.value = rules; contextSyncRule()} if (target) {target.value = bg; contextAutoLoadTarget()}}""",
                              [str(chance.choice([self.f.bg_a, self.f.bg_b])), str(self.f.rules)])
            else:
                names = page.evaluate(find)
                if not names:
                    continue
                index = chance.randrange(len(names))
                steps.append(names[index])
                page.evaluate("""([index, pick]) => {let node = found[index]; if (node.tagName !== 'SELECT') return node.click();
                    let options = [...node.options].filter(option => option.value !== '__custom__'); if (!options.length) return;
                    node.value = options[Math.floor(pick * options.length)].value; node.dispatchEvent(new Event('change', {bubbles: true}))}""",
                              [index, chance.random()])
            page.wait_for_timeout(chance.choice([20, 80, 250]))
            if number % 20 == 19:
                page.wait_for_function("!busy && !restoringWork && !codebookRunning()", timeout=20000)
                page.wait_for_timeout(300)
                state = page.evaluate("""() => {let review = $('chat').classList.contains('codebook-workspace'), issue = !!lastStatusSnapshot?.context_issue;
                    return {composer: review || getComputedStyle($('composer')).display !== 'none', chat: $('chat').children.length > 0,
                        stop: $('cancelchat').offsetParent === null, scroll: scrollY === 0, session: !!lastStatusSnapshot?.session_name,
                        guard: !issue || review || !!$('contextguard').querySelector('button'), typing: !$('question').disabled}}""")
                self.assertTrue(all(state.values()), (state, steps[-25:]))
                self.assertEqual((failed, self.errors), ([], []), steps[-25:])
        self.completed("random order")

    def test_export_asks_where_to_save_and_says_so(self):
        """Export chat: a Save-as window picks the file (cancel: nothing); without that window: download."""
        target = Path(tempfile.mkdtemp()) / "mein Export.md"
        asked = []

        def save_as(route):
            asked.append(route.request.url)
            route.fulfill(json={"path": str(target)})
        self.page.route("**/api/pick/save*", save_as)
        self.page.click('button.header-action[onclick="exportSession()"]')
        self.page.wait_for_function("document.getElementById('notice-toast')?.className.includes('ok')")
        self.assertIn("session_transcript_", asked[0])  # suggested file name
        self.assertTrue(target.read_text(encoding="utf-8").startswith("# "))
        self.assertIn(str(target), self.page.locator("#notice-toast").inner_text())
        self.page.unroute("**/api/pick/save*")

        self.page.evaluate("document.getElementById('notice-toast').className='toast'")
        self.page.route("**/api/pick/save*", lambda route: route.fulfill(json={"path": ""}))  # cancelled
        downloads = []
        self.page.on("download", lambda download: downloads.append(download))
        self.page.click('button.header-action[onclick="exportSession()"]')
        self.page.wait_for_timeout(800)
        self.assertEqual((downloads, self.page.locator("#notice-toast").get_attribute("class")), ([], "toast"))
        self.page.unroute("**/api/pick/save*")

        self.page.route("**/api/pick/save*", lambda route: route.fulfill(status=501, json={"detail": "no window"}))
        with self.page.expect_download() as info:  # no Save-as window on this computer: download instead
            self.page.click('button.header-action[onclick="exportSession()"]')
        self.assertRegex(info.value.suggested_filename, r"^session_transcript_\d{8}_\d{6}\.md$")
        self.page.wait_for_function("document.getElementById('notice-toast').className.includes('ok')")
        self.assertIn(info.value.suggested_filename, self.page.locator("#notice-toast").inner_text())
        self.page.unroute("**/api/pick/save*")
        self.assertEqual(self.page.locator('#sessionexport button[onclick="exportSession()"]').count(), 1)
        self.completed("export save as")

    def test_restart_shows_the_saved_language_everywhere_also_in_batch_mode(self):
        """Elements drawn before the saved language is read (status, tooltips, the batch page) follow it.

        The batch page is made to load late (as on a slow computer): the language must still reach it."""
        def late(route):
            time.sleep(2)
            route.continue_()
        self.page.route("**/evaluation?embedded=1*", late)
        self.addCleanup(self.page.unroute, "**/evaluation?embedded=1*")
        for language, status, frame_tab in (("en", "Running locally", "Batch classification"),
                                            ("zh", "本地运行", "批量分类")):
            self.page.select_option("#language", language)
            self.page.evaluate("setMode('batch')")
            self.page.reload()
            self.page.wait_for_function(f"document.documentElement.dataset.uiLanguage === '{language}'")
            self.page.wait_for_function("!!document.getElementById('topbarstatus').textContent")
            self.assertIn(status, self.page.locator("#topbarstatus").inner_text())
            self.assertNotIn("Batch & Auswertung", self.page.locator("#batchframe").get_attribute("title"))
            frame = self.page.frame_locator("#batchframe")
            self.page.wait_for_function(
                "(()=>{let f=document.getElementById('batchframe').contentDocument;"
                f"return f&&f.getElementById('tab_batch')&&f.getElementById('tab_batch').textContent==={frame_tab!r}}})()")
            self.assertEqual(frame.locator("#tab_batch").inner_text(), frame_tab)
            self.page.evaluate("setMode('chat')")
        self.page.select_option("#language", "de")
        self.completed("restart language")

    def test_evaluation_page_edits_ground_truth_and_exports_the_figure(self):
        from test_evaluation import G, L, R, write_gt, write_run
        gt_file = write_gt(self.f.root / "R2_gt.xlsx")
        results = self.f.root / "results"
        write_run(results / "prompt_development_P1_gemini-2.5-pro_image_only_run01.xlsx",
                  {"0804AA0001": G, "0804AA0002": L, "0804AA0003": "", "TC:AS5": R})
        write_run(results / "prompt_development_P1_gemini-2.5-pro_image_only_run02.xlsx",
                  {"0804AA0001": R, "0804AA0002": L, "0804AA0003": G, "TC:AS5": L})
        link = self.page.locator("#evaluationlink")
        self.assertEqual(link.get_attribute("href"), "/evaluation")
        # Second mode in the same window: the chat stays, the batch page is embedded without its own top bar.
        link.click()
        self.page.wait_for_selector("#batchframe:not([hidden])")
        frame = self.page.frame_locator("#batchframe")
        frame.locator("#tab_batch").wait_for()
        self.assertFalse(self.page.locator(".shell").is_visible())
        self.assertFalse(frame.locator("#t_back").is_visible())
        self.page.click("#modechat")
        self.assertTrue(self.page.locator(".shell").is_visible())
        self.assertTrue(self.page.locator("#batchframe").is_hidden())
        self.page.goto(self.page.url.split("#")[0].rstrip("/") + "/evaluation")
        self.page.wait_for_function("window.evaluationReady === true")
        self.page.select_option("#lang", "en")
        self.page.click("#tab_gt")
        self.assertTrue(self.page.locator("#importpath").is_visible())  # import always shown, on top
        self.assertTrue(self.page.locator("#versionscard").is_hidden())  # no version yet
        self.page.fill("#importpath", str(gt_file))
        self.page.click("#t_import_go")
        self.page.wait_for_function("document.getElementById('gtmsg').textContent.includes('R2')")
        self.assertIn("6 assemblies", self.page.locator("#versioninfo").inner_text())
        self.assertTrue(self.page.locator("#versionscard").is_visible())
        self.completed("ground truth imported")

        self.page.fill("#search", "0804AA0001")
        self.assertEqual(self.page.locator("#rows tr").count(), 1)
        self.page.select_option('select[data-key="0804AA0001"]', R)
        self.page.click('.chip[data-key="0804AA0001"][data-class="Greifer"]')
        self.assertIn("1 unsaved", self.page.locator("#rowcount").inner_text())
        self.page.fill("#note", "browser check")
        self.assertEqual(self.page.locator("#newname").input_value(), "R2_v2")  # suggested name
        self.assertEqual(self.page.locator("#savebutton").count(), 0)  # no overwriting
        self.page.click("#t_save_as")
        self.page.wait_for_function("document.getElementById('savemsg').textContent.includes('Saved')")
        self.assertEqual(self.page.locator("#version").input_value(), "R2_v2")
        self.assertEqual(self.page.locator("#newname").input_value(), "R2_v3")
        self.page.click("#t_log")
        self.assertIn("browser check", self.page.locator("#log").text_content())
        self.assertIn("Roboter (+ Greifer)", self.page.locator("#log").text_content())
        self.completed("ground truth edited and logged")

        self.page.click("#tab_eval")
        self.assertEqual(self.page.locator("#t_add").count(), 0)  # two buttons; a typed path needs no button
        self.page.route("**/api/pick/files", lambda route: route.fulfill(json={"paths": ["C:/a/1.xlsx", "C:/a/2.xlsx"]}))
        self.page.click("#t_add_file")
        self.page.wait_for_function("document.querySelectorAll('#paths li').length===2")
        self.page.unroute("**/api/pick/files")
        self.page.screenshot(path=str(OUTPUT / "evaluation-add-files.png"))
        self.page.fill("#pathinput", '"C:/a/2.xlsx" "C:/a b/3.xlsx"')  # several files with "Copy as path"
        self.page.press("#pathinput", "Enter")
        self.assertEqual(self.page.locator("#paths li span").all_inner_texts(),
                         ["C:/a/1.xlsx", "C:/a/2.xlsx", "C:/a b/3.xlsx"])
        for _ in range(3):
            self.page.click("#paths li button")
        self.page.fill("#pathinput", str(results))  # without Enter: added by "Check files" below
        self.page.select_option("#labels", "de")
        self.page.click("#t_scan")
        self.page.wait_for_function("document.getElementById('scanresult').textContent.includes('0804AA0003')")
        self.assertIn("D:\\0804AA0003", self.page.locator("#scanresult").inner_text())
        self.assertEqual(self.page.locator("#runbutton").inner_text(), "Evaluate anyway")
        self.page.click("#runbutton")
        self.page.wait_for_selector("#figure svg", timeout=60000)
        overview = self.page.locator("#evalresult").inner_text()
        self.assertIn("gemini-2.5-pro | P1 | image", overview)
        self.assertIn("LE = Lineareinheit", self.page.locator("#figure").inner_text())
        self.completed("evaluation shown")

        for handler, suffix in (("downloadPng()", ".png"), ("downloadSvg()", ".svg")):
            with self.page.expect_download() as info:
                self.page.click(f'button[onclick="{handler}"]')
            download = info.value
            self.assertEqual(download.suggested_filename, "Evaluation_R2_v2_confusion" + suffix)
            target = OUTPUT / download.suggested_filename
            download.save_as(target)
            self.assertGreater(target.stat().st_size, 2000)
        self.assertEqual((OUTPUT / "Evaluation_R2_v2_confusion.png").read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
        with self.page.expect_download() as info:
            self.page.locator("#evalresult a").first.click()
        self.assertEqual(info.value.suggested_filename, "Evaluation_R2_v2.xlsx")
        self.completed("figure and Excel downloaded")

    def test_batch_fields_have_help_and_class_box_grows(self):
        """(i) behind the batch fields opens a short help in the page language; the class list grows with its lines."""
        self.page.goto(self.page.url.split("#")[0].rstrip("/") + "/evaluation")
        self.page.wait_for_function("window.evaluationReady === true")
        self.page.select_option("#lang", "en")
        self.page.click("#tab_batch")
        for field in ("b_excel", "b_mode", "b_prompt", "b_runs", "b_temp", "b_tokens", "b_workers", "b_retry", "b_maxrows"):
            self.assertEqual(self.page.locator(f'.help[data-help="{field}"]').count(), 1, field)
        for field in ("b_sheet", "b_model", "b_out"):
            self.assertEqual(self.page.locator(f'.help[data-help="{field}"]').count(), 0, field)
        self.page.click('.help[data-help="b_tokens"]')
        self.assertTrue(self.page.locator("#helppop").is_visible())
        self.assertIn("8192", self.page.locator("#helppop").inner_text())
        self.page.click('.help[data-help="b_tokens"]')
        self.assertFalse(self.page.locator("#helppop").is_visible())
        self.page.click('.help[data-help="b_mode"]')
        self.assertIn("not converted", self.page.locator("#helppop").inner_text())
        self.page.select_option("#lang", "de")
        self.assertIn("nicht umgewandelt", self.page.locator("#helppop").inner_text())
        self.assertEqual(self.page.locator('.help[data-help="b_mode"]').count(), 1)
        self.page.keyboard.press("Escape")
        self.assertFalse(self.page.locator("#helppop").is_visible())
        rules = self.f.root / "codebook.md"
        rules.write_text("Greifer: Backen.", encoding="utf-8")
        self.page.fill("#b_prompt", str(rules))
        self.page.dispatch_event("#b_prompt", "change")
        self.page.wait_for_function("document.getElementById('b_classes').offsetParent !== null")
        self.assertIn("Sperren und verwenden", self.page.locator("#t_b_classes_help").inner_text())
        before = self.page.locator("#b_classes").bounding_box()["height"]
        self.page.fill("#b_classes", "\n".join(f"Klasse {n}" for n in range(1, 12)))
        after = self.page.locator("#b_classes").bounding_box()["height"]
        self.assertGreater(after, before + 40)
        self.completed("batch field help and growing class list")

    def test_rule_file_classes_are_extracted_locked_and_kept_per_file(self):
        """Spinner while reading; lock greys the list, a click unlocks; edits are not lost silently; a locked list comes back."""
        import evaluation_page as ep
        from test_evaluation_page import FakeFarm
        FakeFarm.calls, FakeFarm.delay, FakeFarm.gate = [], 0, None
        gate = __import__("threading").Event()

        class SlowFarm(FakeFarm):
            def ask_about_files(self, *args, **kwargs):
                gate.wait(10)
                return super().ask_about_files(*args, **kwargs)
        for patcher in (patch.object(ep, "BATCH_CONNECTOR", SlowFarm),
                        patch.object(ep, "_farm", lambda: ("browser-key", "http://farm.test/api"))):
            patcher.start()
            self.addCleanup(patcher.stop)
        first, second = self.f.root / "codebook_a.md", self.f.root / "codebook_b.md"
        first.write_text("Greifer: Backen.\nSonstiges: alles andere.", encoding="utf-8")
        second.write_text("Roboter: Arm.\nSonstiges: Rest.", encoding="utf-8")
        self.page.goto(self.page.url.split("#")[0].rstrip("/") + "/evaluation")
        self.page.wait_for_function("window.evaluationReady === true")
        self.page.select_option("#lang", "en")
        self.page.click("#tab_batch")
        self.page.fill("#b_prompt", str(first))
        self.page.dispatch_event("#b_prompt", "change")
        self.page.wait_for_selector("#b_ruleinfo .spin")
        self.assertIn("re-runs", self.page.locator("#t_b_retry").inner_text())  # its own label, not the retry button
        self.assertFalse(self.page.locator("#b_classes").is_visible())
        self.assertTrue(self.page.locator("#b_start").is_disabled())
        gate.set()
        self.page.wait_for_function("document.getElementById('b_classes').value.includes('Greifer')")
        self.assertEqual(self.page.locator("#b_ruleinfo .spin").count(), 0)
        self.page.click("#rm_lock")  # locks and closes the window; the page shows the state only
        self.page.wait_for_function("document.getElementById('rulemodal').hidden && classesLocked")
        self.assertIn("classes · locked", self.page.locator("#b_ruleinfo").inner_text())
        self.assertFalse(self.page.locator("#b_classes").is_visible())
        self.page.click("#b_preview")
        self.page.click("#b_classes")
        self.assertFalse(self.page.locator("#b_classes").evaluate("e => e.readOnly"))
        self.page.fill("#b_classes", "Greifer\nSonstiges\nSauger")
        self.page.click("#rm_lock")  # locks and closes the window; the page shows the state only
        self.page.wait_for_function("document.getElementById('rulemodal').hidden && classesLocked")
        self.assertIn("classes · locked", self.page.locator("#b_ruleinfo").inner_text())
        self.assertFalse(self.page.locator("#b_classes").is_visible())
        self.page.click("#b_preview")
        # Switching keeps nothing silently: an unlocked edit asks first, Cancel keeps the file.
        self.page.click("#b_classes")
        self.page.fill("#b_classes", "")
        self.page.click("#rm_lock")  # refused, and the reason is shown inside the window
        self.assertIn("class list is empty", self.page.locator("#b_classnotes").inner_text())
        self.page.fill("#b_classes", "Greifer")
        self.page.click("#rm_close")
        self.assertIn("not locked yet", self.page.locator("#b_ruleinfo").inner_text())
        self.page.fill("#b_prompt", str(second))
        self.page.dispatch_event("#b_prompt", "change")
        self.page.wait_for_function("document.getElementById('b_ruleinfo').textContent.includes('discards your changes')")
        self.page.click("#b_ruleinfo button:has-text('Cancel')")
        self.assertEqual(self.page.locator("#b_prompt").input_value(), str(first))
        self.assertEqual(self.page.locator("#b_classes").input_value(), "Greifer")
        self.page.fill("#b_prompt", str(second))
        self.page.dispatch_event("#b_prompt", "change")
        self.page.click("#b_ruleinfo button:has-text('Change file')")
        # The fake model names the same classes for every file: a fresh, unlocked list.
        self.page.wait_for_function("!classesLocked && document.getElementById('b_classes').offsetParent !== null")
        self.assertEqual(self.page.locator("#b_classes").input_value(), "Greifer\nSonstiges")
        self.assertEqual(self.page.locator("#b_prompt").input_value(), str(second))
        # Back to the first file: no new request, the locked list (before the unsaved edit) is back.
        calls = len(FakeFarm.calls)
        self.page.fill("#b_prompt", str(first))
        self.page.dispatch_event("#b_prompt", "change")
        self.page.wait_for_function("classesLocked")
        self.assertEqual(self.page.locator("#b_classes").input_value(), "Greifer\nSonstiges\nSauger")
        self.assertEqual(len(FakeFarm.calls), calls)
        self.completed("rule classes extracted, locked, unlocked and restored")

    def test_rule_preview_shows_the_sent_text_describes_a_picture_and_saves_a_version(self):
        import evaluation_page as ep
        from test_evaluation_page import FakeFarm
        from test_rule_documents import fake_ocr, word_file

        class Farm(FakeFarm):
            def ask_about_files(self, file_paths, question, system_prompt=None, generation_config=None):
                if (system_prompt or "").startswith("You turn one picture"):
                    return "Hat eine Achse -> Lineareinheit"
                return super().ask_about_files(file_paths, question, system_prompt, generation_config)
        for patcher in (patch.object(ep, "BATCH_CONNECTOR", Farm), patch.object(ep, "RULE_OCR", fake_ocr),
                        patch.object(ep, "_farm", lambda: ("browser-key", "http://farm.test/api"))):
            patcher.start()
            self.addCleanup(patcher.stop)
        path = word_file(self.f.root)
        self.page.goto(self.page.url.split("#")[0].rstrip("/") + "/evaluation")
        self.page.wait_for_function("window.evaluationReady === true")
        self.page.select_option("#lang", "en")
        self.page.click("#tab_batch")
        self.page.fill("#b_prompt", str(path))
        self.page.dispatch_event("#b_prompt", "change")
        self.page.wait_for_function("!document.getElementById('rulemodal').hidden && rpDoc && classState==='ready'")
        self.assertIn("Extracted from the DOCX file", self.page.locator("#rm_banner").inner_text())
        text = self.page.input_value("#rm_text")
        self.assertIn("1. Allgemeine Regeln", text)
        self.assertIn("[Bild 1 – OCR]", text)
        self.assertEqual(self.page.locator(".rm-pic").count(), 2)
        # Converted text is not sent yet: Lock and use waits for a saved version.
        self.assertTrue(self.page.locator("#rm_lock").is_disabled())
        self.assertIn("not sent yet", self.page.locator("#rm_state").inner_text())
        self.page.locator(".rm-pic button").nth(1).click()
        self.page.wait_for_function("document.getElementById('rm_text').value.includes('vom Modell beschrieben')")
        self.assertIn("Hat eine Achse -> Lineareinheit", self.page.input_value("#rm_text"))
        # Closing with changes asks first; Keep editing stays.
        self.page.click("#rm_close")
        self.page.click("#rm_confirm button:has-text('Keep editing')")
        self.assertFalse(self.page.locator("#rulemodal").is_hidden())
        self.page.click("#rm_save")
        self.page.wait_for_function("document.getElementById('b_prompt').value.endsWith('Codebook_v2.txt') && rpDoc && rpFor.endsWith('Codebook_v2.txt') && classState==='ready'")
        self.assertIn("exactly the text that is sent", self.page.locator("#rm_state").inner_text())
        self.assertIn("version of Codebook.docx", self.page.locator("#rm_meta").inner_text())
        self.page.click("#rm_lock")
        self.page.wait_for_function("document.getElementById('rulemodal').hidden && classesLocked")
        self.assertTrue(self.page.locator("#b_preview").is_visible())
        self.assertFalse(self.errors, self.errors)
        self.completed("rule preview: OCR, described picture, saved version, locked")

    def test_batch_classification_page_runs_and_hands_files_to_the_evaluation(self):
        import evaluation_page as ep
        from test_batch_classification import write_dataset, write_image
        from test_evaluation_page import FakeFarm
        FakeFarm.calls, FakeFarm.delay, FakeFarm.gate = [], 0.05, None
        for patcher in (patch.object(ep, "BATCH_CONNECTOR", FakeFarm), patch.object(ep, "BATCH", ep.BatchState()),
                        patch.object(ep, "_farm", lambda: ("browser-key", "http://farm.test/api"))):
            patcher.start()
            self.addCleanup(patcher.stop)
        rows = []
        for number in range(1, 4):
            folder = self.f.root / f"BG{number}"
            if number < 3:
                write_image(folder / "foto.png")
            rows.append({"SAP-Nummer": str(number), "Data_Folder_Path": str(folder)})
        write_dataset(self.f.root / "dataset.xlsx", rows)
        (self.f.root / "P1.txt").write_text('Classify. Answer {"class_label": "..."}', encoding="utf-8")
        (self.f.root / "rules.md").write_text("Greifer: Backen.", encoding="utf-8")
        self.page.goto(self.page.url.split("#")[0].rstrip("/") + "/evaluation")
        self.page.wait_for_function("window.evaluationReady === true")
        self.page.select_option("#lang", "en")
        self.page.click("#tab_batch")
        self.page.fill("#b_excel", str(self.f.root / "dataset.xlsx"))
        self.page.select_option("#b_mode", "image")
        self.assertFalse(self.page.locator("#b_textdir").is_visible())
        # Grouped list like the chat; a model outside the table is typed under "other".
        self.assertGreater(self.page.locator("#b_modelsel optgroup").count(), 1)
        self.page.select_option("#b_modelsel", "__custom__")
        self.page.fill("#b_model", "gemini-2.5-flash")
        self.page.fill("#b_out", str(self.f.root / "out"))
        self.page.fill("#b_runs", "2")
        self.page.fill("#b_workers", "1")
        # A codebook without answer format: the classes are extracted, then checked and locked.
        self.page.fill("#b_prompt", str(self.f.root / "rules.md"))
        self.page.dispatch_event("#b_prompt", "change")
        self.page.wait_for_function("document.getElementById('b_classes').value.includes('Greifer')")
        self.assertIn("go with every BG request", self.page.locator("#b_ruleinfo").inner_text())
        # A newly chosen rule file opens its preview; nothing changed, so Escape closes it.
        self.page.wait_for_function("!document.getElementById('rulemodal').hidden && rpDoc")
        self.page.keyboard.press("Escape")
        self.page.click("#b_start")
        self.page.wait_for_function("document.getElementById('batchmsg').textContent.includes('Lock and use')")
        # The thesis prompt brings its own answer format: its classes only check the answers.
        self.page.fill("#b_prompt", str(self.f.root / "P1.txt"))
        self.page.dispatch_event("#b_prompt", "change")
        self.page.wait_for_function("document.getElementById('t_b_classes_help').textContent.includes('its own answer format')")
        self.page.wait_for_function("!document.getElementById('rulemodal').hidden && rpDoc && rpFor.endsWith('P1.txt')")
        self.page.click("#rm_lock")  # Lock and use: locks the classes and closes the preview
        self.page.wait_for_function("document.getElementById('rulemodal').hidden")
        self.assertIn("locked ✓", self.page.locator("#b_ruleinfo").inner_text())
        for language in ("en", "de", "zh"):
            self.page.select_option("#lang", language)
            self.page.screenshot(path=str(OUTPUT / f"batch-rules-{language}.png"))
        self.page.click("#b_preview")
        self.page.screenshot(path=str(OUTPUT / "batch-rules-window-zh.png"))
        self.page.click("#rm_close")
        self.page.select_option("#lang", "en")
        # Edited on disk after locking: Start refuses, reads the file again and says why.
        (self.f.root / "P1.txt").write_text('Classify again. Answer {"class_label": "..."}', encoding="utf-8")
        self.page.click("#b_start")
        self.page.wait_for_function("document.getElementById('batchmsg').textContent.includes('changed after locking')")
        self.page.wait_for_function("!document.getElementById('rulemodal').hidden && rpDoc && rpDoc.text.includes('Classify again')")
        self.assertIn("changed since its classes were last locked", self.page.locator("#b_classnotes").inner_text())
        self.page.click("#rm_lock")
        self.page.wait_for_function("document.getElementById('rulemodal').hidden && classesLocked")
        self.page.click("#b_start")
        self.page.wait_for_function("document.getElementById('batchstatus').textContent.startsWith('Done')",
                                    timeout=30000)
        status = self.page.locator("#batchstatus").inner_text()
        self.assertIn("Run 2/2: 3/3 assemblies", status)
        self.assertIn(str(self.f.root / "BG3"), status)
        self.assertEqual({c[0] for c in FakeFarm.calls}, {"gemini-2.5-flash"})
        self.assertEqual(self.page.locator("#batchstatus button:has-text('Open result')").count(), 2)  # one per run
        opened = []
        with patch.object(ep.os, "startfile", opened.append, create=True):
            self.page.locator("#batchstatus button:has-text('Open result')").nth(1).click()
            for _ in range(50):
                if opened:
                    break
                self.page.wait_for_timeout(50)
        self.assertIn("run02", opened[0])
        self.page.select_option("#lang", "de")
        self.page.locator("#batchstatus").scroll_into_view_if_needed()
        self.page.screenshot(path=str(OUTPUT / "batch-done-de.png"))
        self.page.select_option("#lang", "en")
        self.completed("batch finished with the missing folder listed")
        self.page.evaluate("addPath('C:/old/result_from_before.xlsx')")  # a file left in the list
        self.page.click('button[onclick="batchToEvaluation()"]')
        self.assertTrue(self.page.locator("#panel_eval").is_visible())
        self.assertEqual(self.page.locator("#paths li").count(), 2)  # exactly this run's files
        self.assertNotIn("result_from_before", self.page.locator("#paths").inner_text())
        # Not remembered: after a reload the evaluation starts with an empty list.
        self.page.reload()
        self.page.wait_for_function("window.evaluationReady === true")
        self.page.click("#tab_eval")
        self.assertEqual(self.page.locator("#paths li").count(), 0)
        self.completed("result files handed to the evaluation; the list is not remembered")

    def test_failed_question_returns_and_a_refused_model_change_is_undone(self):
        self.language("en")
        self.prepare_rules()
        self.lock_rules()
        self.select_bg(self.f.bg_a)
        self.ask("What moves?")
        self.page.locator("#question").fill("TEST_BAD_JSON please")
        self.page.evaluate("void chat()")
        self.page.wait_for_function("!busy")
        self.assertEqual(self.page.input_value("#question"), "TEST_BAD_JSON please")
        # While an answer is running the model cannot change: the menu goes back to the one in use.
        used = self.page.evaluate("lastStatusSnapshot.model")
        release = threading.Event()
        self.addCleanup(release.set)

        def slow(response, _prompt, _system):
            release.wait(20)
            return response
        self.f.response_transform = slow
        self.page.locator("#question").fill("And why?")
        self.page.evaluate("void chat()")
        self.page.wait_for_function("busy")
        self.page.select_option("#model", "gemini-3.5-flash-lite")
        self.page.wait_for_function("(m)=>selectedModel()===m", arg=used)
        self.assertIn("active", self.page.locator("#modelmsg").inner_text())
        release.set()
        self.page.wait_for_function("!busy")
        self.f.response_transform = None
        # Afterwards the change works and the conversation stays on the page.
        self.page.select_option("#model", "gemini-3.5-flash-lite")
        self.page.wait_for_function("lastStatusSnapshot.model==='gemini-3.5-flash-lite'")
        self.page.wait_for_function("document.getElementById('modelmsg').textContent.includes('unchanged')")
        self.assertIn("What moves?", self.page.locator("#chat").inner_text())
        self.completed("failed question, refused model change, conversation kept")

    def test_timeout_is_shown_while_repeating_and_noted_under_the_answer(self):
        from llm_connector_with_prompt_caching import LLMConnector
        from request_runtime import proxy_idle_text
        original, go_on = LLMConnector._call_claude, threading.Event()
        self.addCleanup(go_on.set)

        def slow_unless_fast(connector, *args, **kwargs):
            if connector._fast:
                go_on.wait(20)
                return original(connector, *args, **kwargs)
            connector.last_status = None
            connector._begin_usage_attempt()
            return proxy_idle_text(31)

        self.prepare_rules()
        self.lock_rules()
        self.select_bg(self.f.bg_a)
        self.language("de")
        with patch.object(LLMConnector, "_call_claude", slow_unless_fast):
            self.page.evaluate("chat({question:'classify',models:['gemini-2.5-pro','claude-sonnet-5-5'],requireClassification:true});0")
            self.page.locator(".mm-progress-row.retrying").wait_for()
            self.assertIn("Zeitüberschreitung", self.page.locator(".mm-progress-row.retrying").inner_text())
            self.page.screenshot(path=str(OUTPUT / "timeout-multi-retry.png"))
            go_on.set()
            self.page.wait_for_function("!busy")
            block = self.page.locator(".multi-result").last
            if block.locator(".mm-tabs").count():
                block.locator(".mm-tabs button").nth(1).click()
            self.assertEqual(self.page.locator(".multi-result .fast-note").count(), 1)
            self.page.screenshot(path=str(OUTPUT / "timeout-multi-done.png"))
            # One model (the materials are read first): the waiting card says it, then a note is under
            # the answer, also after a reload.
            self.page.select_option("#model", "claude-sonnet-5-5")
            self.page.wait_for_function("lastStatusSnapshot.model==='claude-sonnet-5-5'")
            self.page.evaluate("chat({question:'classify',requireClassification:true})")
            self.page.wait_for_function("!busy")
            self.assertEqual(self.page.locator("#chat .fast-note").count(), 2)
            w.ACTIVE["llm"].slow_models.clear()
            go_on.clear()
            self.page.evaluate("chat({question:'classify',requireClassification:true});0")
            self.page.wait_for_function("document.querySelector('.processing-card:not(.done) [data-process-text]')?.textContent.includes('Zeitüberschreitung')")
            self.page.screenshot(path=str(OUTPUT / "timeout-single-retry.png"))
            go_on.set()
            self.page.wait_for_function("!busy")
            self.assertEqual(self.page.locator("#chat .fast-note").count(), 3)
            self.assertIn("kürzer nachgedacht", self.page.locator("#chat .fast-note").last.inner_text())
            self.page.screenshot(path=str(OUTPUT / "timeout-single-done.png"))
            self.page.evaluate("loadHistory()")
            self.page.wait_for_function("document.querySelectorAll('#chat .fast-note').length===3")
            self.language("en")
            self.assertIn("less time thinking", self.page.locator("#chat .fast-note").last.inner_text())
        self.completed("timeout repeated with less thinking")

    def test_new_materials_never_remove_the_conversation(self):
        (self.f.bg_a / "more.txt").write_text("FIXTURE more facts.", encoding="utf-8")
        self.prepare_rules()
        self.lock_rules()
        self.select_bg(self.f.bg_a)
        self.language("de")
        # Classified with the button only: no typed question.
        self.page.locator("#classifybutton").click()
        self.page.locator("#chat .result-card").first.wait_for()
        self.page.wait_for_function("!busy")
        old = self.page.evaluate("lastStatusSnapshot.session_name")
        self.select_bg(self.f.bg_b)
        self.assertIn("Neuer Chat für BG_B", self.page.locator("#notice-toast").inner_text())
        self.assertNotEqual(self.page.evaluate("lastStatusSnapshot.session_name"), old)
        self.assertEqual(self.page.locator("#chat .result-card").count(), 0)
        row = self.page.locator(f'.session-row[data-name="{old}"]')
        self.assertIn("BG_A", row.inner_text())
        self.page.screenshot(path=str(OUTPUT / "materials-new-chat.png"))
        self.page.evaluate("(name)=>openSessionByName(name)", old)
        self.page.locator("#chat .result-card").first.wait_for()
        self.assertEqual(self.page.evaluate("lastStatusSnapshot.bg_context.folder"), str(self.f.bg_a))
        # Other files of the same folder: the same chat goes on below a line.
        self.open_drawer("materials")
        box = self.page.locator('input.tree-file[data-path$="more.txt"]')
        box.wait_for(state="attached")
        box.evaluate("node=>node.click()")
        self.page.locator("#confirmmaterials").click()
        self.page.locator("#chat .chat-divider").wait_for()
        self.assertIn("Unterlagen geändert", self.page.locator("#chat .chat-divider").inner_text())
        self.assertEqual(self.page.locator("#chat .result-card .old-rules").inner_text(), "Nach alten Unterlagen")
        self.assertEqual(self.page.evaluate("lastStatusSnapshot.session_name"), old)
        self.materials_done()
        self.page.screenshot(path=str(OUTPUT / "materials-same-chat.png"))
        self.completed("new materials keep the conversation")

    def test_batch_page_escape_and_locked_file_note(self):
        self.page.goto(self.page.url.split("#")[0].rstrip("/") + "/evaluation")
        self.page.wait_for_function("window.evaluationReady")
        # Escape closes the rule window, also after a field help was opened once.
        self.page.locator(".help").first.click()
        self.page.keyboard.press("Escape")
        self.page.evaluate("$('rulemodal').hidden=false")
        self.page.keyboard.press("Escape")
        self.assertTrue(self.page.evaluate("$('rulemodal').hidden"))
        self.page.evaluate("batch={status:'running',total:4,done:2,locked_file:'C:\\\\x\\\\r.xlsx'};renderBatch()")
        self.assertIn("r.xlsx", self.page.locator("#batchstatus .warn").inner_text())
        self.completed("batch page: escape, locked result file")


class RecordedResult(unittest.TextTestResult):
    def addFailure(self, test, err):
        super().addFailure(test, err)
        CHECKS.append(
            {
                "test": str(test),
                "stage": getattr(test, "stage", str(test)),
                "status": "failed",
                "detail": self._exc_info_to_string(err, test),
            }
        )

    def addError(self, test, err):
        super().addError(test, err)
        CHECKS.append(
            {
                "test": str(test),
                "stage": getattr(test, "stage", str(test)),
                "status": "error",
                "detail": self._exc_info_to_string(err, test),
            }
        )

    def addSubTest(self, test, subtest, err):
        super().addSubTest(test, subtest, err)
        if err:
            CHECKS.append(
                {
                    "test": str(subtest),
                    "stage": test.stage,
                    "status": "failed",
                    "detail": self._exc_info_to_string(err, test),
                }
            )


if __name__ == "__main__":
    OUTPUT.mkdir(parents=True, exist_ok=True)
    result = unittest.TextTestRunner(verbosity=2, resultclass=RecordedResult).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(BrowserRelease)
    )
    (OUTPUT / "browser-results.json").write_text(
        json.dumps(
            {
                "success": result.wasSuccessful(),
                "tests_run": result.testsRun,
                "checks": CHECKS,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Browser results: {OUTPUT}")
    sys.exit(0 if result.wasSuccessful() else 1)
