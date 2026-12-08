"""Prove that a change does not alter what is sent to the model.

Runs test modules against the mock Bosch Farm and records every request
(path and JSON body) per test, then compares two such logs.  Used for every
refactoring step: record on main, record on the branch, compare.

    cd local_llm_chat_bot
    python tools/request_log_compare.py record /tmp/branch.json            # all test modules
    python tools/request_log_compare.py record /tmp/branch.json test_codebook_preparation
    (in a checkout of main)  python tools/request_log_compare.py record /tmp/main.json
    python tools/request_log_compare.py compare /tmp/main.json /tmp/branch.json

Run ``record`` from the folder of the version being recorded (it imports the
code from the current directory).  Random temporary-folder names, document
hashes and session names are normalised before comparing.  Switches such as
WORKBENCH_STRUCTURED_OUTPUT or WORKBENCH_FARM_STREAMING must have the same
value for both recordings.
"""

from __future__ import annotations

import difflib
import json
import re
import sys
import unittest
from pathlib import Path
from typing import Any

NOISE = (
    (re.compile(r"Prüfung [a-z0-9_]{8}"), "Prüfung X"),   # temporary fixture folders
    (re.compile(r"tmp[a-z0-9_]{8}"), "tmpX"),
    (re.compile(r"\[[0-9a-f]{8}\]"), "[H]"),              # document IDs in labels
    (re.compile(r"[0-9a-f]{8,}"), "<hex>"),               # hashes, session IDs
    (re.compile(r"\d{4}-\d\d-\d\dT[\d:.+-]+"), "<time>"),
)


def normalise(value: Any) -> Any:
    if isinstance(value, str):
        for pattern, replacement in NOISE:
            value = pattern.sub(replacement, value)
        return value
    if isinstance(value, list):
        return [normalise(item) for item in value]
    if isinstance(value, dict):
        return {normalise(key): normalise(item) for key, item in value.items()}
    return value


def record(out: str, modules: list[str]) -> int:
    app = Path.cwd()
    sys.path[:0] = [str(app), str(app / "tests")]
    import fixture_support

    if not modules:
        modules = sorted(path.stem for path in (app / "tests").glob("test_*.py"))
    current = {"id": ""}
    log: dict[str, list] = {}
    original_exit = fixture_support.FixtureEnvironment.__exit__

    def exit_(self, *args):
        log.setdefault(current["id"], []).extend(self.calls)
        return original_exit(self, *args)

    original_run = unittest.TestCase.run

    def run(self, result=None):
        current["id"] = self.id()
        return original_run(self, result)

    fixture_support.FixtureEnvironment.__exit__ = exit_  # type: ignore[method-assign]
    unittest.TestCase.run = run  # type: ignore[method-assign]
    result = unittest.TextTestRunner(verbosity=0).run(unittest.defaultTestLoader.loadTestsFromNames(modules))
    Path(out).write_text(json.dumps(log, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    print(f"tests {result.testsRun}, failures {len(result.failures)}, errors {len(result.errors)}, "
          f"requests {sum(map(len, log.values()))} -> {out}")
    return 0 if result.wasSuccessful() else 1


def compare(first: str, second: str, show: int = 3) -> int:
    a = normalise(json.loads(Path(first).read_text(encoding="utf-8")))
    b = normalise(json.loads(Path(second).read_text(encoding="utf-8")))
    differing = sorted(key for key in set(a) | set(b) if a.get(key) != b.get(key))
    print(f"{len(a)} / {len(b)} tests with requests; {sum(map(len, a.values()))} / {sum(map(len, b.values()))} requests; "
          f"differing tests: {len(differing)}")
    for key in differing[:show]:
        left = json.dumps(a.get(key), indent=1, ensure_ascii=False).splitlines()
        right = json.dumps(b.get(key), indent=1, ensure_ascii=False).splitlines()
        print("\n" + key)
        print("\n".join(line[:200] for line in list(difflib.unified_diff(left, right, lineterm="", n=0))[:20]))
    return 1 if differing else 0


def main(argv: list[str]) -> int:
    if len(argv) >= 2 and argv[0] == "record":
        return record(argv[1], argv[2:])
    if len(argv) == 3 and argv[0] == "compare":
        return compare(argv[1], argv[2])
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
