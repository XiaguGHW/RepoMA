# IKTD 模板的规定（`Dokumentvorlage_BA_StA_MA_FA`，28.12. 用户提供）与 Word v1.4 的对照

| 项目 | 规定 | v1.4 现状 | 处理 |
|---|---|---|---|
| 文献列表 | Harvard（Autor and Autor (Jahr), "Titel", Journal, Bd. Nr., S., DOI；网页带访问日期） | APA 7 | 样式 `iktd-harvard-english.csl`（英文 Vol./No./pp.；基于 Zotero 的 Emerald Harvard），最后与新文献一起换 |
| 正文引用 | (Name *et al.*, Jahr, S. 123) | (Fastabend, Zheng, et al., 2026) | 样式自动变为 (Fastabend *et al.*, 2026a/b/c)；书籍补页码 |
| 引用位置 | 一句：句号前；整段：段末句号后 | 句内 | 整段依据同一来源时放句号后（如 1.1 第一段） |
| 图表标题 | 只有编号加粗，说明文字不加粗，用制表符隔开；来源不进图目录 | 整行加粗 | v1.5 统一改 |
| 表头 | 灰色 BFBFBF | E7E6E6 与 BFBFBF 混用 | v1.5 统一 |
| KI | KI 生成的文字和图要像引文一样标明工具和 prompt；否则算欺骗 | 只有文末 “Declaration on AI Assistance” | 用户问 Jonas 是否足够 |
| Erklärung zur Masterarbeit | 文末独立性声明，日期，签名 | **缺少**（只有 Rechtlicher Hinweis） | v1.5 从模板补入 |

Zotero 要补：会议论文集名称（Berg-Kirkpatrick 2012, Koehn 2004, Karhunen 2024, Plank 2022, Shankar 2020, Fastabend 2027）；出版地（Hall 1992, Thulin 2024, Krippendorff 2018, Hesse & Malisa 2024, Efron & Tibshirani 1993, Pahl 2021）；arXiv 条目 “Extra” 里的 `publisher: [object Object]` 删掉。
引用格式不再问 Jonas（用户 28.12. 决定）。

## 重画图的样式（28.12.，以 Jonas 论文的图为准，不再要 Folienmaster）
Arial，尽量 12 pt（至少 10）；直角实心框，无边框；蓝 #00519E、深灰 #3E444C 配白字；底色 #EDEDED；细直角箭头 #787271；图中强调色橙；标题加粗，说明用正常字重；不用浅灰小字、圆角、浅蓝底框。

## Zotero 批量处理（29.12.）
- `zotero_neue_literatur.ris`：7 篇新文献，复制全部内容 → Zotero「文件 → 从剪贴板导入」。
- `zotero_felder_ergaenzen.js`：给 14 个已有条目补会议论文集名称 / 出版地，并清除 Extra 里的 `[object Object]`；只填空字段。用模拟数据测试过，没有在真实 Zotero 里测试。
- 出版地按出版社常用地点填写，Krippendorff 以书的版权页为准。
- `zotero_arxiv_ergaenzen.js`：给没有期刊名的 arXiv 条目填 “arXiv”。`zotero_felder_ergaenzen.js` 已由用户运行（29.12.，14/14 成功）；引用样式已换成 IKTD Harvard。
