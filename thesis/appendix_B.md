# Appendix B Experimental Setup | 附录 B 实验设置（初稿）

> 状态：2026-12-25 全部内容已由作者确认。依据仓库中的脚本、结果文件和作者说明整理。

## B.1 Access and Model Versions | 接入方式与模型版本

All models were accessed through their application programming interfaces (APIs) on the platforms listed in Table B.1, using the internal model gateway of the company.

所有模型都通过表 B.1 所列平台的 API 调用，经由公司内部的模型网关接入。

**Table B.1. Models, versions and platforms / 表 B.1 模型、版本与平台**

| Model / 模型 | Version / 版本 | Platform / 平台 |
| --- | --- | --- |
| Claude Haiku 4.5 | claude-haiku-4-5@20251001 | Google Vertex AI |
| Claude Opus 4.8 | claude-opus-4-8 | Google Vertex AI |
| Gemini 2.5 Flash | gemini-2.5-flash | Google Vertex AI |
| Gemini 2.5 Pro | gemini-2.5-pro | Google Vertex AI |
| GPT-5.5 | gpt-5.5-2026-04-24 | Azure OpenAI |
| DeepSeek-V4-Flash | deepseek-v4-flash-2026-04-23 | Azure AI Foundry |

**Table B.2. Number of runs per model, prompt and input representation (185 assemblies per run) / 表 B.2 各模型、prompt 和输入方式的运行次数（每次运行 185 个 BG）**

| Model / 模型 | Native input / 原生输入 | P1, P2, P3 and P4 with native input / P1–P4 原生输入 | P3 with other inputs / P3 其他输入 | P3, designation only / P3 仅名称 | P3 with native input, repeated / P3 原生输入重复运行 |
| --- | --- | --- | --- | ---: | ---: |
| Claude Haiku 4.5 | PDF | 1 each | Image: 1, text: 1 | 1 | 10 |
| Claude Opus 4.8 | PDF | 1 each | Image: 1, text: 1 | 1 | – |
| Gemini 2.5 Flash | PDF | 1 each | Image: 1, text: 1 | 1 | 10 |
| Gemini 2.5 Pro | PDF | 1 each | Image: 1, text: 1 | 1 | 10 |
| GPT-5.5 | Image | 1 each | Text: 1 | 1 | 10 |
| DeepSeek-V4-Flash | Text | 1 each | – | 1 | 10 |

*Note: The results are reported in Sections 5.3 (prompt variants), 5.4 (input representations and designation only) and 5.5 (repeated runs).*

注：结果分别见 5.3 节（prompt 变体）、5.4 节（输入方式和仅名称）和 5.5 节（重复运行）。

## B.2 Generation Parameters | 生成参数

Each assembly was classified in a separate request containing the system prompt, the designation of the assembly and its documentation. The temperature was set to 0 for all models that support this parameter; Claude Opus 4.8 and GPT-5.5 only allow their default temperature. The maximum number of output tokens was set to 8,000 or 10,000 so that the responses were not truncated. For the Gemini models, top-p was set to 0.95 and one candidate was requested. DeepSeek-V4-Flash was used without reasoning mode, while Gemini 2.5 Pro and GPT-5.5 generated reasoning tokens with their default settings. The system prompt was cached where the platform supported prompt caching. Requests that returned an empty output were repeated individually.

每个装配体通过一次单独的请求分类，请求包含系统 Prompt、装配体名称及其资料。所有支持该参数的模型 temperature 均设为 0；Claude Opus 4.8 和 GPT-5.5 只允许默认温度。最大输出 token 数设为 8,000 或 10,000，以免回答被截断。Gemini 模型的 top-p 设为 0.95，只请求一个候选输出。DeepSeek-V4-Flash 未开启推理模式；Gemini 2.5 Pro 和 GPT-5.5 按默认设置生成推理 token。在平台支持的情况下，对系统 Prompt 使用了 Prompt 缓存。返回空输出的请求单独重新运行。

## B.3 Input Conversion | 输入转换

- **PDF:** all PDF files of the assembly (drawings, bills of materials, data sheets, quotations) plus one additional PDF per assembly containing the first eight CAD screenshots and all DFC structure screenshots.
- **Image:** the same documents, with each PDF page rendered as an image at 200 dpi, together with the CAD and DFC screenshots. The images were ordered by document and page, and all images of one assembly were sent in a single request.
- **Text:** the text of all PDF files of the assembly, combined into one text file. Pages with fewer than 20 characters of embedded text were rendered at 200 dpi and read with Tesseract OCR (Smith, 2007; languages German and English, page segmentation mode 6). The additional PDF with the screenshots was skipped to avoid duplicates, as the text in the original screenshots was read directly by OCR.

- **PDF：** 装配体的全部 PDF 文件（图纸、BOM、数据表、报价等），另加每个装配体一份 PDF，内含前八张 CAD 截图和全部 DFC 结构截图。
- **图片：** 同样的资料，每页 PDF 以 200 dpi 渲染成图片，再加上 CAD 和 DFC 截图。图片按文档和页码排序，一个装配体的所有图片在一次请求中发送。
- **文本：** 装配体全部 PDF 的文本，合并成一个文本文件。嵌入文本少于 20 个字符的页面以 200 dpi 渲染，用 Tesseract OCR 识别（Smith, 2007；德语和英语，页面分割模式 6）。含截图的附加 PDF 被跳过以避免重复，因为原始截图中的文字已直接用 OCR 读取。

## B.4 Request Size Limits | 请求大小限制

Requests that exceeded the size limits of a platform were reduced in three stages. First, if the PDF documents of an assembly exceeded 100 pages, individually or in total, all PDFs with more than ten pages were cut to their first ten pages before the first request. Second, if a request was rejected as too large, PDFs with more than ten pages were cut to ten pages, and the largest PDFs were then shortened page by page to a minimum of four pages. Third, if the request still exceeded the limit, the largest PDF was omitted. For the image representation, the second and third stages were applied in the same way to the page images of each document; the first stage was not used, so documents were shortened only after a request had been rejected. All reductions were recorded in the result files.

超过平台大小限制的请求分三个阶段缩减。第一，如果某个装配体的 PDF 单个或合计超过 100 页，则在首次请求前把所有超过十页的 PDF 截为前十页。第二，如果请求因过大被拒绝，先把超过十页的 PDF 截为十页，再从最大的 PDF 开始逐页缩减，最少到四页。第三，如果请求仍然超限，则丢弃最大的 PDF。图片输入以同样的方式对每份文档的页面图片执行第二和第三阶段；不执行第一阶段，因此只有在请求被拒绝之后才截短文档。所有缩减都记录在结果文件中。

## B.5 Prices | 价格

**Table B.3. List prices used for the cost calculation (USD per million tokens) / 表 B.3 成本计算所用的标价（美元/百万 token）**

| Model / 模型 | Platform / 平台 | Input / 输入 | Cached input / 缓存输入 | Output / 输出 |
| --- | --- | ---: | ---: | ---: |
| Claude Haiku 4.5 | Vertex AI | 1.00 | 0.10 | 5.00 |
| Claude Opus 4.8 | Vertex AI | 5.00 | 0.50 | 25.00 |
| Gemini 2.5 Flash | Vertex AI | 0.30 | 0.03 | 2.50 |
| Gemini 2.5 Pro (≤ 200,000 input tokens) | Vertex AI | 1.25 | 0.125 | 10.00 |
| GPT-5.5 | Azure OpenAI | 5.00 | 0.50 | 30.00 |
| DeepSeek-V4-Flash | Azure AI Foundry | 0.19 | 0.028 | 0.51 |

*Note: Prices at the time of the experiments (2026). Output tokens include reasoning tokens. Prices refer to global endpoints or deployments; regional processing can be more expensive.*

注：实验期间的价格（2026 年）。输出 token 包含推理 token。价格指全局端点或全局部署；区域部署可能更贵。
