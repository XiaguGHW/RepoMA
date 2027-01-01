# Word：待改清单（v1.7 之后）

流程：用户发来当前 Word → 逐条检查是否已手动改过 → 只补没改的 → 发回。
基准永远是用户最新的 Word；改前后比对 Zotero 字段和批注；新文字以 md 为准。
以前的条目：`Word_Aenderungen_v1.1_erledigt.md`、`Word_Aenderungen_v1.2_erledigt.md`、`Word_Aenderungen_v1.3_erledigt.md`、`Word_Aenderungen_v1.5_erledigt.md`（全部完成）。

| # | 位置 | 修改 | 状态 |
|---|---|---|---|
| 25 | Gao et al. | DOI 和年份已对；标题有笔误 “scarcity-A case study on partcalssification” → “scarcity—A case study on part classification”（Zotero，然后 Refresh） | 完成（29.12. 用户已改） |
| 28 | 新引用 | 17 处已全部换成 Zotero（29.12. 20:54 的文件已检查：106 个字段，62 篇，正文和列表一致） | 完成 |
| 29 | 2.1 最后一段 | “Han et al.(2019)” → 括号前加空格 | 完成（29.12. 用户已改） |
| 30 | 3.2 第 2 段 | “According to Fastabend, Zheng, et al. (2026c)” → “According to Fastabend et al. (2026c)” | 完成（29.12. 用户已改） |
| 31 | Dror et al. 2018 | 列表里显示 “presented at the Proceedings …”：Zotero 里把 Eintragsart 改为 Konferenz-Paper | 可选 |

由用户完成：Zotero Refresh、Ctrl+A / F9。
待确认：6.3 “The author and the supervisor therefore compared the justifications …” 是否也适用于 28.12. 新归类的 9 个 BG（Jonas 尚未看过）。
提交前问 Jonas：ICED 最终版里 382 / 213 / 169 是否有变。

已确认（29.12.，用户告知）：文末 “Declaration on AI Assistance” 足够，正文不用另外标注；Erklärung 中 “weder vollständig noch in Teilen veröffentlicht” 可以照原文签（ICED 论文不影响）。

v1.7（29.12. 22:30，`patch_v17.py`，底稿为用户 22:20 的文件）：第 6 章全部换成 `chapter_6_alternating_sentences.md`（42 段，以后以它为准，`chapter_6.md` 为旧版）；表 5.6 注释缩短；图 4.4 用词改简单；图 6.2 和 E.1 由用户换好；图恢复完整分辨率；Gao 标题笔误在 Word 里已改，**Zotero 里还要改**（part calssification → part classification），否则 Refresh 后会回来。

01.01.2027（用户直接在 Word 里改，v1.7 之后）：缩写表加 PDF、RQ；1.2 CAD 写全称；5.2 four/quarter → five/fifth；AI 声明改写；附录 A 的 Umsetzeinheit → Kombinierte Einheit、删版本说明、加说明句（`appendix_A.md`）。6.1.1 “most commonly alongside Linear unit or Robot (five assemblies each)”、4.1 “the LLMs follow”、ICED 2027 条目加 “submitted” 已改。5.8 GPT-5.5 reasoning 一句：md 已加，Word 由用户决定。
