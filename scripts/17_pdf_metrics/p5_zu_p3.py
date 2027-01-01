"""Ersetzt in Ergebnisdateien den alten Namen P5 durch P3 (Spalte Prompt_Config und Dateiname).

Die 10 Läufe von Gemini 2.5 Pro auf 115 BG nutzen den P3-Prompt, tragen aber noch die alte Nummer P5
(thesis/Ergebnisse_Kosten_R3.md). Aufruf ohne Argumente; Dateien oder Ordner einfügen, leere Zeile beendet.
Sicherung vorher: Downloads/Backup_Prompt_Config_<Zeit>. Vorhersagen bleiben unverändert (wird geprüft).
"""
import os, re, shutil, sys
from datetime import datetime
from pathlib import Path
from openpyxl import load_workbook

COLUMN, OLD, NEW = "Prompt_Config", "P5", "P3"


def long_path(path):
    """Windows: Pfade über 260 Zeichen (OneDrive) brauchen den Vorsatz \\\\?\\."""
    full = os.path.abspath(path)
    if os.name != "nt" or full.startswith("\\\\?\\"):
        return Path(full)
    return Path("\\\\?\\UNC\\" + full[2:] if full.startswith("\\\\") else "\\\\?\\" + full)


def cells(book):
    # _cells: nur vorhandene Zellen; iter_rows wäre bei Blättern mit formatierten Leerzeilen extrem langsam
    return {(ws.title, c.coordinate): c.value for ws in book.worksheets for c in ws._cells.values()
            if c.value is not None}


print("把 Excel 文件或文件夹的路径粘贴进来，每行一个。", flush=True)
paths = []
while True:
    try:
        line = input("路径（粘贴完了就直接按 Enter 开始）> " if paths else "路径 > ").strip().strip('"').strip()
    except EOFError:
        break
    if not line:
        break
    item = long_path(line)
    if item.is_dir():
        found = sorted(p for p in item.glob("*.xlsx") if not p.name.startswith("~$"))
        print(f"  找到 {len(found)} 个 Excel")
        paths += found
    elif item.is_file() and item.suffix.lower() == ".xlsx":
        paths.append(item)
    else:
        print("  ! 找不到，或不是 .xlsx：", line)
paths = list(dict.fromkeys(paths))
if not paths:
    sys.exit("没有文件。")

backup = long_path(Path.home()) / "Downloads" / f"Backup_Prompt_Config_{datetime.now():%Y-%m-%d_%H-%M-%S}"
changed = renamed = failed = 0
for number, path in enumerate(paths, 1):
    temp = path.with_name(path.stem + ".tmp_p3.xlsx")
    print(f"[{number}/{len(paths)}] {path.name} …", flush=True)
    try:
        book = load_workbook(path)
        before = cells(book)
        hits, values = set(), set()
        for ws in book.worksheets:
            columns = {c.column for c in ws._cells.values() if c.row == 1 and str(c.value or "").strip() == COLUMN}
            for cell in list(ws._cells.values()):
                if cell.row > 1 and cell.column in columns and cell.value is not None:
                    if str(cell.value).strip() == OLD:
                        cell.value = NEW
                        hits.add((ws.title, cell.coordinate))
                    values.add(str(cell.value).strip())
        if hits:
            book.save(temp)
            check = load_workbook(temp)
            after = cells(check)
            check.close()
            expected = {key: NEW if key in hits else value for key, value in before.items()}
            if after != expected:
                raise ValueError("检查没通过，原文件没有改")
            backup.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, backup / f"{number:02d}_{path.name}")
            os.replace(temp, path)
            changed += 1
            print(f"   ✓ 改了 {len(hits)} 行")
        book.close()
        # Dateiname: nur bei Ergebnisdateien, die in der Spalte ausschließlich P3 haben; nichts überschreiben
        new_name = re.sub(rf"(?<![A-Za-z0-9]){OLD}(?![A-Za-z0-9])", NEW, path.stem) + path.suffix
        if new_name != path.name and values == {NEW}:
            target = path.with_name(new_name)
            if target.exists():
                failed += 1
                print(f"   ! 名字没有改，已经有同名文件：{new_name}")
            else:
                path.rename(target)
                renamed += 1
                print(f"   ✓ 新名字：{new_name}")
        elif not hits:
            print("   - 不用改")
    except PermissionError:
        failed += 1
        print("   ! 文件正在 Excel 里打开，先关掉")
    except Exception as exc:
        failed += 1
        print(f"   ! 没有改：{type(exc).__name__}: {exc}")
    finally:
        if temp.exists():
            temp.unlink()
print(f"\n改了内容 {changed} 个，改了名字 {renamed} 个，失败 {failed} 个，共 {len(paths)} 个。")
if changed:
    print("原文件的备份：", str(backup).replace("\\\\?\\", ""))
