"""One Excel template for both the batch classification and the ground truth.

The data sheet comes first (ground-truth import reads the first sheet) and is named
Experiment_Dataset (the default sheet of the batch form); a second sheet explains
every column in the page language.  Ground Truth is never sent to the model:
build_question in batch_classification.py only uses Benennung (D)/(E)."""
from __future__ import annotations

from io import BytesIO
from typing import Any, Sequence

SHEET = "Experiment_Dataset"
FILE_NAME = "Bosch_Assembly_Assistant_Template.xlsx"
COLUMNS = ("SAP-Nummer", "Teamcenter", "Benennung (D)", "Benennung (E)", "Data_Folder_Path",
           "Ground Truth", "Weitere zulässige Ground Truth")
EXAMPLES = (("0804AA0001", "AS0001", "Baugruppe Station 10", "Assembly station 10", r"C:\Daten\BG\0804AA0001",
             "Greifer", ""),
            ("0804AA0002", "AS0002", "Baugruppe Station 20", "Assembly station 20", r"C:\Daten\BG\0804AA0002",
             "Lineareinheit", "Rotationseinheit"))

HELP: dict[str, dict[str, Any]] = {
    "en": dict(sheet="Help", classes="Classes:", column="Column", batch="Batch classification", gt="Reference labels", meaning="Meaning",
               needed="required", optional="optional", unused="not used", either="required (or Teamcenter)",
               intro="Fill one row per Baugruppe on the first sheet and delete the two grey example rows. "
                     "The same file is used as the list to classify and as reference labels. "
                     "Ground Truth is never sent to the model; leave it empty if you only want to classify.",
               rows={"SAP-Nummer": "Identifies the Baugruppe; in text mode the program looks for <SAP>.txt.",
                     "Teamcenter": "Used when the SAP number is empty.",
                     "Benennung (D)": "German name; sent to the model with the files. Shown in the reference-label editor.",
                     "Benennung (E)": "English name; sent to the model with the files.",
                     "Data_Folder_Path": "Folder with the documents of this Baugruppe (PDF, images, text).",
                     "Ground Truth": "Correct class; choose it from the list.",
                     "Weitere zulässige Ground Truth": "Other classes that also count as correct, separated by commas."}),
    "de": dict(sheet="Hilfe", classes="Klassen:", column="Spalte", batch="Batch-Klassifikation", gt="Referenzlabels", meaning="Bedeutung",
               needed="Pflicht", optional="optional", unused="nicht verwendet", either="Pflicht (oder Teamcenter)",
               intro="Auf dem ersten Blatt eine Zeile je Baugruppe ausfüllen und die zwei grauen Beispielzeilen löschen. "
                     "Dieselbe Datei dient als Liste der zu klassifizierenden Baugruppen und als Referenzlabels. "
                     "Ground Truth wird nie an das Modell gesendet; nur zum Klassifizieren leer lassen.",
               rows={"SAP-Nummer": "Kennzeichnet die Baugruppe; im Textmodus sucht das Programm <SAP>.txt.",
                     "Teamcenter": "Wird verwendet, wenn die SAP-Nummer fehlt.",
                     "Benennung (D)": "Deutsche Benennung; geht mit den Dateien an das Modell. Im Referenzlabel-Editor sichtbar.",
                     "Benennung (E)": "Englische Benennung; geht mit den Dateien an das Modell.",
                     "Data_Folder_Path": "Ordner mit den Unterlagen dieser Baugruppe (PDF, Bilder, Text).",
                     "Ground Truth": "Richtige Klasse; aus der Liste wählen.",
                     "Weitere zulässige Ground Truth": "Weitere Klassen, die auch als richtig gelten, durch Kommas getrennt."}),
    "zh": dict(sheet="说明", classes="可选类别：", column="列", batch="批量分类", gt="基准标签", meaning="含义",
               needed="必需", optional="可选", unused="用不到", either="必需（或填 Teamcenter）",
               intro="在第一页每个 BG 填一行，并删掉两行灰色示例。同一个文件既是待分类清单，也是基准标签。"
                     "Ground Truth 不会发给模型；只想分类的话可以留空。",
               rows={"SAP-Nummer": "识别 BG；文本模式下程序按它找 <SAP号>.txt。",
                     "Teamcenter": "SAP 号为空时用它代替。",
                     "Benennung (D)": "德文名称；会和资料一起发给模型，也显示在基准标签编辑表格里。",
                     "Benennung (E)": "英文名称；会和资料一起发给模型。",
                     "Data_Folder_Path": "这个 BG 的资料文件夹（PDF、图片、文本）。",
                     "Ground Truth": "正确类别；从下拉列表里选。",
                     "Weitere zulässige Ground Truth": "其他也算对的类别，用逗号分隔。"}),
}
USE = {  # (batch, ground truth) per column
    "SAP-Nummer": ("needed", "either"), "Teamcenter": ("optional", "optional"),
    "Benennung (D)": ("optional", "optional"), "Benennung (E)": ("optional", "unused"),
    "Data_Folder_Path": ("needed", "unused"), "Ground Truth": ("unused", "needed"),
    "Weitere zulässige Ground Truth": ("unused", "optional"),
}


def build(classes: Sequence[str], lang: str = "en") -> bytes:
    """The template as .xlsx bytes; ``classes`` fill the Ground Truth drop-down."""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation

    text = HELP.get(lang, HELP["en"])
    book = Workbook()
    data = book.active
    data.title = SHEET
    data.append(list(COLUMNS))
    for example in EXAMPLES:
        data.append(list(example))
    head_fill = PatternFill("solid", fgColor="DCE6F1")
    for cell in data[1]:
        cell.font = Font(bold=True)
        cell.fill = head_fill
    grey = Font(italic=True, color="808080")
    for row in data.iter_rows(min_row=2, max_row=1 + len(EXAMPLES)):
        for cell in row:
            cell.font = grey
    for letter, width in zip("ABCDEFG", (14, 12, 24, 22, 38, 30, 30)):
        data.column_dimensions[letter].width = width
    data.freeze_panes = "A2"
    choices = '"' + ",".join(classes) + '"'
    if len(choices) <= 255:  # Excel's limit for a list typed into the rule
        rule = DataValidation(type="list", formula1=choices, allow_blank=True, showDropDown=False)
        rule.add("F2:F2000")
        data.add_data_validation(rule)

    sheet = book.create_sheet(text["sheet"])
    sheet.append([text["intro"]])
    sheet.merge_cells("A1:D1")
    sheet["A1"].alignment = Alignment(wrap_text=True, vertical="top")
    sheet.row_dimensions[1].height = 48
    sheet.append([])
    sheet.append([text["column"], text["batch"], text["gt"], text["meaning"]])
    for cell in sheet[3]:
        cell.font = Font(bold=True)
        cell.fill = head_fill
    for column in COLUMNS:
        batch, gt = USE[column]
        sheet.append([column, text[batch], text[gt], text["rows"][column]])
    sheet.append([])
    sheet.append([text["classes"], ", ".join(classes)])
    for letter, width in zip("ABCD", (30, 22, 24, 80)):
        sheet.column_dimensions[letter].width = width
    out = BytesIO()
    book.save(out)
    return out.getvalue()
