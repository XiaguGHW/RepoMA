# Word：待改清单（v1.4 之后）

流程：用户发来当前 Word → 逐条检查是否已手动改过 → 只补没改的 → 发回。
基准永远是用户最新的 Word；改前后比对 Zotero 字段和批注；新文字以 md 为准。
以前的条目：`Word_Aenderungen_v1.1_erledigt.md`、`Word_Aenderungen_v1.2_erledigt.md`、`Word_Aenderungen_v1.3_erledigt.md`（全部完成）。

| # | 位置 | 修改 | 状态 |
|---|---|---|---|
| 1 | 所有图（除 6.2、E.1） | 换成新样式：`figures/` 里的 1_1 v2、3_1 v3、4_2 v3、4_3 v2、5_1 v2、5_2 v2、5_3 iced、5_4 v2、5_6 v2、6_1 v2；4.1、4.4、5.5 含 CAD，只在本地（`/tmp/cad/neu`，脚本 `make_cad_iced.py`）；宽 16.5 cm | 等用户看过 |
| 2 | 5.7 “The confusion matrices …” 段 | “(red) are errors” → “(orange background) are errors” | 待改 |
| 3 | 图 E.1 | 用户用新版脚本 `scripts/19_annotation_time/boxplot_annotationszeit.py` 重画（命令见 `tools/commands.md` 25.12.） | 等用户 |
| 4 | 2.5 α 段末尾（Jonas 28.12. 第 15 条） | 新增：“Both kinds of coefficient assume that each item has exactly one correct category. If an item can reasonably be assigned to several categories, different but equally valid choices are counted as disagreement. A low value can therefore result from ambiguous items and does not necessarily indicate careless annotation or unclear guidelines.” | 待改 |

由用户完成：6.3 黄色 “(Huang et al., 2025)” 换成 Zotero（`references_ch4_ch5.md` 第 8 节）；AI 声明（与 Jonas 确认后）；Zotero Refresh、Ctrl+A / F9。
待确认：6.3 “The author and the supervisor therefore compared the justifications …” 是否也适用于 28.12. 新归类的 9 个 BG（Jonas 尚未看过）。
提交前问 Jonas：ICED 最终版里 382 / 213 / 169 是否有变。
