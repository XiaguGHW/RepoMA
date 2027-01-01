"""Ersetzt in Ergebnisdateien den alten Namen P5 durch P3 (nur Spalte Prompt_Config, nur exakt "P5").

Die 10 Läufe von Gemini 2.5 Pro auf 115 BG nutzen den P3-Prompt, tragen aber noch die alte Nummer P5
(thesis/Ergebnisse_Kosten_R3.md). Aufruf ohne Argumente; Dateien oder Ordner einfügen, leere Zeile beendet.
Sicherung vorher: Downloads/Backup_Prompt_Config_<Zeit>. Vorhersagen bleiben unverändert (wird geprüft).
"""
import os, shutil, sys
from datetime import datetime
from pathlib import Path
from openpyxl import load_workbook

COLUMN, OLD, NEW = "Prompt_Config", "P5", "P3"


def cells(path):
    book = load_workbook(path)
    try:
        return {(ws.title, c.coordinate): c.value for ws in book for row in ws.iter_rows() for c in row
                if c.value is not None}
    finally:
        book.close()


print("把 Excel 文件或文件夹的路径粘贴进来，每行一个，最后按一次空的 Enter：")
paths = []
while True:
    try:
        line = input().strip().strip('"').strip()
    except EOFError:
        break
    if not line:
        break
    item = Path(line)
    if item.is_dir():
        found = sorted(p for p in item.glob("*.xlsx") if not p.name.startswith("~$"))
        print(f"  文件夹，{len(found)} 个 Excel")
        paths += found
    elif item.is_file() and item.suffix.lower() == ".xlsx":
        paths.append(item)
    else:
        print("  ! 找不到，或不是 .xlsx：", line)
paths = list(dict.fromkeys(p.resolve() for p in paths))
if not paths:
    sys.exit("没有文件。")

backup = Path.home() / "Downloads" / f"Backup_Prompt_Config_{datetime.now():%Y-%m-%d_%H-%M-%S}"
changed = failed = 0
for number, path in enumerate(paths, 1):
    temp = path.with_name(path.stem + ".tmp_p3.xlsx")
    try:
        before = cells(path)
        book = load_workbook(path)
        hits = set()
        for ws in book:
            for head in ws[1]:
                if str(head.value or "").strip() == COLUMN:
                    for row in range(2, ws.max_row + 1):
                        cell = ws.cell(row, head.column)
                        if str(cell.value or "").strip() == OLD:
                            cell.value = NEW
                            hits.add((ws.title, cell.coordinate))
        if not hits:
            book.close()
            print(f"- 不用改：{path.name}")
            continue
        book.save(temp)
        book.close()
        after = cells(temp)
        expected = {key: NEW if key in hits else value for key, value in before.items()}
        if after != expected:
            raise ValueError("检查没通过，原文件没有改")
        target = backup / f"{number:02d}_{path.name}"
        backup.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
        os.replace(temp, path)
        changed += 1
        print(f"✓ 改了 {len(hits)} 行：{path.name}")
    except PermissionError:
        failed += 1
        print(f"! 文件正在 Excel 里打开，先关掉：{path.name}")
    except Exception as exc:
        failed += 1
        print(f"! 没有改：{path.name}：{type(exc).__name__}: {exc}")
    finally:
        if temp.exists():
            temp.unlink()
print(f"\n改了 {changed} 个，失败 {failed} 个，共 {len(paths)} 个。")
if changed:
    print("原文件的备份：", backup)
