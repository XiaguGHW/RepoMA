"""Native file and folder picker follows the UI language."""

from pathlib import Path
import sys

APP = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(APP), str(APP / "tests")]

import os  # noqa: E402
from types import ModuleType  # noqa: E402
import unittest  # noqa: E402
from unittest.mock import Mock, patch  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
import chat_workbench as w  # noqa: E402
from workbench_i18n import UIMessage  # noqa: E402


class NativePickerLanguage(unittest.TestCase):
    def test_native_picker_uses_language_header_for_both_dialogs(self):
        tk = ModuleType('tkinter')
        root = Mock()
        tk.Tk = Mock(return_value=root)
        dialogs = ModuleType('tkinter.filedialog')
        path = 'C:/Fixture 中文 ü/材料 {count}.pdf'
        dialogs.askopenfilename = Mock(return_value=path)
        dialogs.askdirectory = Mock(return_value=path)
        tk.filedialog = dialogs
        old = dict(w.ACTIVE)
        self.addCleanup(w.ACTIVE.update, old)
        self.addCleanup(w.ACTIVE.clear)
        w.ACTIVE.clear()
        w.ACTIVE['language'] = 'zh'  # Header wins even before language-save finishes.
        with patch.dict(os.environ, {'WORKBENCH_ALLOW_TEST_HOST': '1'}), \
                patch.dict(sys.modules, {'tkinter': tk, 'tkinter.filedialog': dialogs}), TestClient(w.app) as client:
            for language in ['zh', 'en', 'de']:
                for kind in ['file', 'folder']:
                    with self.subTest(language=language, kind=kind):
                        response = client.get('/api/pick/' + kind, headers={'X-Workbench-Language': language})
                        self.assertEqual(response.status_code, 200, response.text)
                        self.assertEqual(response.json()['path'], path)
                        dialog = dialogs.askopenfilename if kind == 'file' else dialogs.askdirectory
                        key = 'picker.file_title' if kind == 'file' else 'picker.folder_title'
                        self.assertEqual(dialog.call_args.kwargs['title'], str(UIMessage(key, language)))
            cancelled = dialogs.askopenfilename
            cancelled.return_value = ''
            self.assertEqual(client.get('/api/pick/file').json()['path'], '')
            several = ('C:/Ergebnisse/run01.xlsx', 'C:/Ergebnisse/run 02 ü.xlsx')
            for chosen, expected in ((several, list(several)), ('', []), ((), [])):  # '' or () when cancelled
                dialogs.askopenfilenames = Mock(return_value=chosen)
                self.assertEqual(client.get('/api/pick/files').json(), {'paths': expected})
            before = tk.Tk.call_count
            self.assertEqual(client.get('/api/pick/unsupported').status_code, 400)
            self.assertEqual(tk.Tk.call_count, before)
        self.assertEqual(root.destroy.call_count, 10)


if __name__ == "__main__":
    unittest.main(verbosity=2)
