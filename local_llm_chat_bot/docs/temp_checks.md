# 临时查问题用的命令

查完可以删掉这个文件。

## 0. 批量与评估：在公司电脑上的第一次测试（2026-12）

先解压最新的 `Bosch_Assembly_Assistant.zip`，双击启动，点右上角的"批量与评估"。
按 A → E 的顺序做，A 和 B 不花 Farm 的钱。每一步只要记下"正常"或"有问题"；
有问题时截图，并把红色提示文字原样发给我。

### A. 评估结果和论文对得上吗（最重要，约 10 分钟）

1. "基准标签"页：导入最终参考 R3（`thesis/R3.md`；论文第 5 章的数字都基于 R3，不是 R1）。
   共 199 个 BG，应写着排除了 14 个（Label-Konfiguration = yes），剩下 185 个。
2. "评估"页：基准标签选 R3，"添加文件夹…"选一组论文已经跑完的结果
   （例如一个模型 + P3 + image 的 10 次运行），点"开始评估"。
3. 把总览里的"全部 / 无歧义 / 有歧义"正确率和 95% 置信区间，与 `thesis/Ergebnisse_Wiederhollaeufe_R3.md`
   （论文表 5.4 和图 5.2）对比，应该完全一样。
4. 再把主数据集（115 个 BG）和补充数据集（70 个 BG）的结果一起加进来评估：
   总览应出现"全部数据集""数据集 1""数据集 2"三行，"置信区间按数据集分别抽样"
   旁边**不应**出现"只有一个数据集"的提示。
5. 混淆矩阵的"缩写"切换 EN / DE，看图里的文字和论文图是否一致。

### B. 基准标签的修改和版本（约 5 分钟）

1. 在 R1 的编辑表格里改一行，名称框里应已填好 `R1_v2`，点"另存为新版本"。
2. 切回 R1：刚才那一行应该还是原来的标签（原版本不会被改）。
3. 评估页选 R1_v2：旁边应显示"来自 R1.xlsx，修改 1 处"（文件名按你导入的文件）。
4. 测完可以删掉 R1_v2。

### C. 批量分类（会花少量 Farm 费用，约 10 分钟）

1. 用论文里的模型、规则文件和 image 模式，`最多行数` 填 5，`运行次数` 1，Temperature 0，点开始。
2. 跑到一半点"停止"：结果文件后面应显示"⚠ 缺 N 行答案"，旁边有"补跑缺失的行"。
3. 点"补跑缺失的行"：只补那几行，写回同一个文件，最后显示"✓ 完整"。
4. 关掉程序再打开，在折叠的"补跑以前的结果文件"里手动选这个文件：
   应显示缺失行数和那次的模型，运行次数变灰为 1。
5. 打开结果 Excel，和论文脚本对同样几个 BG 的输出对比：`File_Count`、`Files_Used`、
   `Pages_Sent_Status` 应完全一样；标签在 Temperature 0 下应基本一样。

### D. Excel 模板和一键导入（约 5 分钟）

1. 批量分类页右上角"下载 Excel 模板"，用 Excel 打开：Ground Truth 列应是下拉选择，
   第二页是说明。
2. 删掉灰色示例，填 2–3 个真实 BG（含 Data_Folder_Path 和 Ground Truth），保存。
3. 把它选为"待分类清单"，切到"基准标签"页：标题下面应出现"待分类清单 … 里有基准标签"
   和"导入为基准标签"按钮，点一下即可导入。

### E. 语言（约 3 分钟）

1. 右上角 GUI 切到 EN，再切到 DE：三页（批量分类 / 基准标签 / 评估）不应出现别的语言
   （运行日志和混淆矩阵里的英文/德文是有意保留的）。
2. 停在"批量与评估"关掉程序，再重新打开：右上角状态和批量页都应是你选的语言。

### F. 导出会话（约 2 分钟）

1. 对话页右上方点"导出会话"：应弹出 Windows 的"另存为"窗口（注意是否被挡在浏览器后面），
   文件名已填好 `session_transcript_<时间>.md`。
2. 选一个文件夹保存：页面上方应显示"已保存：<完整路径>"，用记事本能打开这个文件。
3. 再点一次，在"另存为"窗口里点"取消"：什么都不应发生。

## 1. 本地代理 127.0.0.1:3128 是从哪里来的

在 VS Code 终端里，先像平时一样选好 interpreter 并运行命令，等提示符前出现 `(thesis)`，再运行：

```powershell
conda env config vars list
Get-ChildItem "$env:CONDA_PREFIX\etc\conda\activate.d" -ErrorAction SilentlyContinue
```

- 第一行列出 `HTTPS_PROXY=http://127.0.0.1:3128`：代理是在激活 thesis 环境时设置的。
- 第二行列出文件：激活 thesis 环境时会运行这些脚本，代理可能写在里面。
- 两行都没有结果：代理来自 VS Code 自己的设置。

## 2. 对照：不激活环境时用的代理

打开一个普通的 PowerShell（开始菜单，不用 VS Code），运行：

```powershell
$env:HTTPS_PROXY
```

如果显示 `http://rb-proxy-de.bosch.com:8080`，这就是双击 `.bat` 时程序拿到的代理（会出现 407）。

## 3. 第 1 步两行都没有结果时：查 VS Code

在 VS Code 里新开一个终端（它会从 VS Code 打开的那个文件夹开始，不用 `cd`），像平时一样出现 `(thesis)` 后运行：

```powershell
Get-Location
Get-ChildItem Env: | Where-Object Name -match 'proxy'
Select-String -Path "$env:APPDATA\Code\User\settings.json" -Pattern "proxy" -ErrorAction SilentlyContinue
Select-String -Path ".vscode\settings.json", ".env" -Pattern "proxy" -ErrorAction SilentlyContinue
"User:    " + [Environment]::GetEnvironmentVariable("HTTPS_PROXY", "User")
"Machine: " + [Environment]::GetEnvironmentVariable("HTTPS_PROXY", "Machine")
```

- 第 1 行：VS Code 打开的文件夹（第 4 行就在这里找 `.vscode\settings.json` 和 `.env`）。
- 第 2 行：这个终端里所有代理变量。
- 第 3 行有 `127.0.0.1:3128`：写在 VS Code 的用户设置里（例如 `terminal.integrated.env.windows`）。
- 第 4 行有 `127.0.0.1:3128`：写在项目的 `.vscode\settings.json` 或项目的 `.env` 里，VS Code 打开终端时会带上。
- 第 3、4 行都没有，而 `User`/`Machine` 是 `rb-proxy`：VS Code 很可能还带着它启动时的旧值。把 VS Code 完全关掉（包括所有窗口）再打开，然后重新运行第 2 行看看是否变了。

## 4. VS Code 是什么时候启动的

```powershell
(Get-Process Code | Sort-Object StartTime | Select-Object -First 1).StartTime
```

- 几天前或更早：VS Code 一直开着，终端里的 `127.0.0.1:3128` 是它启动时的旧值；关掉 VS Code 或重启电脑后，终端可能也会拿到 `rb-proxy`（407）。
- 最近（例如今天开机后）：VS Code 每次启动都会拿到 `127.0.0.1:3128`，来源是 VS Code 的启动方式。

## 5. VS Code 是最近启动的：127.0.0.1:3128 是谁设置的

先在 VS Code 终端（`(thesis)` 那个）里运行，查 PowerShell 启动脚本（profile）里有没有代理：

```powershell
$PROFILE | Select-Object AllUsersAllHosts, AllUsersCurrentHost, CurrentUserAllHosts, CurrentUserCurrentHost | Format-List
$PROFILE.AllUsersAllHosts, $PROFILE.AllUsersCurrentHost, $PROFILE.CurrentUserAllHosts, $PROFILE.CurrentUserCurrentHost | Where-Object { Test-Path $_ } | ForEach-Object { "== $_"; Select-String -Path $_ -Pattern "proxy" }
```

- 第 2 行只列出存在的 profile 文件（`== 路径`），下面跟着其中含 proxy 的行。什么都不显示：四个 profile 文件都不存在。
- 有含 proxy 的行：代理是 PowerShell 每次启动时由这个 profile 文件设置的（只对 PowerShell 窗口有效，双击 `.bat` 不经过它）。

再打开一个普通的 PowerShell（开始菜单，不用 VS Code），运行：

```powershell
Get-ChildItem Env: | Where-Object Name -match 'proxy'
```

- 也显示 `127.0.0.1:3128`：所有 PowerShell 窗口都有，来源是上面的 profile。
- 显示 `rb-proxy`：只有 VS Code 里有，来源是 VS Code 的启动方式或某个扩展。

## 6. 只有 VS Code 终端是 127.0.0.1:3128：哪个扩展、哪个程序

1. 在 VS Code 终端标签 `powershell` 旁边的 ⚠ 图标上停一下鼠标（或点开）：会写出哪些扩展改了这个终端的环境变量。
2. 在任意 PowerShell 里查是哪个程序在 3128 端口上：

```powershell
Get-NetTCPConnection -LocalPort 3128 -State Listen -ErrorAction SilentlyContinue | ForEach-Object { Get-Process -Id $_.OwningProcess } | Select-Object Id, ProcessName, Path | Format-List
```

3. 把 VS Code 完全关掉，再在普通 PowerShell 里运行：

```powershell
Test-NetConnection 127.0.0.1 -Port 3128 -InformationLevel Quiet
```

- `True`：本地代理不依赖 VS Code，程序双击启动随时能用。
- `False`：本地代理是 VS Code（某个扩展）开的；VS Code 关着时，程序的模型连接会失败。

## 7. 给 Gemini 的提示词：总结三个批量分类脚本

只交给 Gemini 四个脚本：三个批量脚本和 LLM connector 脚本（还有它们读取的配置文件，如果有）。四个 prompt 文件不交给 Gemini，直接拍原文（每张照片里能看到文件名）。然后粘贴下面的提示词。输出按编号分段，每段拍一张照片。

```text
You get: three Python batch-classification scripts (PDF input, text input, image input) and the LLM connector script they all use (plus any config files). The four prompt files they load are NOT included; refer to them by file name only. Another developer must rebuild exactly the same behaviour and the same Excel output in a different program WITHOUT seeing the code. Write a precise technical specification in English, in numbered sections exactly as below. Rules: copy every prompt text, column header, sheet name, constant, regex, file pattern and default value VERBATIM in code blocks (do not paraphrase or shorten); write "NOT IN CODE" when something is not defined; write "UNCLEAR" with file name and line number when you are unsure; replace API keys, passwords and internal hostnames with <REDACTED>. Describe the three scripts side by side and state every difference between them explicitly.

1. Overview: file name and purpose of each script, command-line arguments and defaults, config constants, environment variables, input and output paths.
2. Prompt files: for each prompt file the scripts load, its file name or path, which script(s) load it, how it is loaded (encoding, whole file or parts, string replacements or .format calls applied to it), and what role it plays (system prompt, user prompt template, codebook/rules, examples, other). Prompt texts written directly in the scripts (inline strings) must be copied VERBATIM.
3. Input discovery: folder structure expected, what counts as one item (one Baugruppe / one file / one folder), file extensions and filename patterns, sorting order, files that are skipped, how already processed items are detected (resume/skip).
4. Preprocessing per mode: PDF (sent as file or as text? page limits, page selection, rendering to images, DPI, size limits), text (extraction library, encoding, truncation length, cleaning), image (formats, resizing, compression, maximum number of images). Exact numbers.
5. Classification rules / Codebook: which file, how it is inserted into the prompt (full text or excerpt), the list of allowed class names and how it is built.
6. Prompt assembly per script: how the final system prompt and user prompt are built from the prompt files and inline strings (concatenation order, separators, VERBATIM inline text), every placeholder name and what fills it, and the order of text, files and images in the request.
7. LLM connector: class and functions the scripts call with their exact arguments; per model family (Gemini, Claude, OpenAI-compatible) the endpoint path, request payload structure, how files and images are attached (base64 inline, MIME types, size limits), default generation settings (temperature, max output tokens, thinking/reasoning, top_p), prompt caching, streaming, response schema or JSON mode, how the answer text is extracted, retries/waits/timeouts, token usage and cost recording, error return values.
8. Model call per item: model name(s), overrides of the connector defaults, number of calls per item, parallelism, delays between calls.
9. Output parsing: expected answer format, how it is parsed (JSON keys, regex), validation against the allowed classes, behaviour on parse failure or invalid label (retry, default value, error text).
10. Excel output: file name pattern, sheet names, ALL column headers in exact order, what each column contains and how it is computed, one row per what, formatting (widths, wrap, colours, freeze panes, filters, number formats), summary/statistics sheets, append or replace, how errors appear.
11. Logging and costs: log files, token/cost columns, progress output.
12. Dependencies: imported packages and any version-specific behaviour.
13. Differences between the three scripts: a table with one row per aspect above.
```

## 8. 不用 Px 能不能连上 Farm（先退出 RB Local Proxy Manager）

检查电脑能否不经代理直接连 Farm，以及不用 Px 时公司代理是否要求登录。
在普通 PowerShell 窗口（不是 VS Code）里运行，Px / RB Local Proxy Manager 先**关掉**：

```powershell
# a) 不经代理直连：True = 443 端口能连上
Test-NetConnection aoai-farm.bosch-temp.com -Port 443 | Select-Object ComputerName, RemoteAddress, TcpTestSucceeded

# b) Px 现在是否在运行（True = 在运行，应为 False）
(Test-NetConnection 127.0.0.1 -Port 3128 -WarningAction SilentlyContinue).TcpTestSucceeded

# c) Python 完全不用代理（显示状态码 = 连上了，401/404 也算连上；报错 = 连不上）
& "C:\Users\wdu4fe\.conda\envs\thesis\python.exe" -c "import requests; s=requests.Session(); s.trust_env=False; print(s.get('https://aoai-farm.bosch-temp.com/api', timeout=15).status_code)"

# d) Python 不经 Px、直接用公司代理（407 = 代理要求 Windows 登录）
& "C:\Users\wdu4fe\.conda\envs\thesis\python.exe" -c "import requests; s=requests.Session(); s.trust_env=False; print(s.get('https://aoai-farm.bosch-temp.com/api', proxies={'https':'http://rb-proxy-de.bosch.com:8080'}, timeout=15).status_code)"
```

## 9. 流式输出：文字是逐段到，还是最后一次全到

在程序文件夹里（有 `vector_search.py` 和 `.env` 的那个）打开 PowerShell，和平时一样开着 Px。
两段的结果各拍一张照片。输出里没有密钥。

a) 看以前提问的记录（什么都不发送）：

```powershell
Select-String -Path "AI_Bot_State\logs\assistant.log" -Pattern " stream: |Streaming refused|Farm streaming" | Select-Object -Last 20 | ForEach-Object { $_.Line }
```

b) 直接测 Farm，约 1 分钟，发 4 个很短的请求：

```powershell
@'
import json, time, requests
from pathlib import Path
from dotenv import load_dotenv
import llm_connector_with_prompt_caching as farm
from workbench_startup import FarmEnvironment
ask = "Write about 300 words on how a gripper works."
with FarmEnvironment().use(Path(".env").resolve(), load_dotenv) as key:
    base = farm.farm_base_url().rstrip("/") + "/google/v1/publishers/"
    tests = [
        ("Gemini", base + "google/models/gemini-3.5-flash:streamGenerateContent?alt=sse",
         {"genaiplatform-farm-subscription-key": key},
         {"contents": [{"role": "user", "parts": [{"text": ask}]}]}),
        ("Claude", base + "anthropic/models/claude-haiku-5-5:streamRawPredict",
         {"Authorization": "Bearer " + key},
         {"anthropic_version": "vertex-2023-10-16", "max_tokens": 800, "stream": True,
          "messages": [{"role": "user", "content": ask}]})]
    for name, url, head, body in tests:
        for encoding in ("gzip, deflate", "identity"):
            start = time.monotonic()
            try:
                r = requests.post(url, headers={**head, "Accept": "text/event-stream", "Accept-Encoding": encoding},
                                  json=body, stream=True, timeout=(15, 300), proxies=farm.requests_proxies())
                times = []
                while r.raw.read1(8192):
                    times.append(time.monotonic() - start)
                print(name, encoding, "| HTTP", r.status_code, "| packed:", r.headers.get("Content-Encoding", "no"),
                      "| pieces:", len(times), "| first %.1f s, last %.1f s" % (times[0], times[-1]) if times else "| empty")
            except Exception as error:
                print(name, encoding, "| failed:", type(error).__name__)
'@ | & "C:\Users\wdu4fe\.conda\envs\thesis\python.exe" -
```

- `first` 和 `last` 差几秒、`pieces` 很多：Farm 是逐段发的。
- `first` 和 `last` 几乎一样：Farm 或代理攒到最后才一次发出来。
- 只有 `identity` 那行是逐段的：是压缩造成的，程序里可以改。

结果（2026-12-31，公司电脑，开着 Px）：4 个请求都是 HTTP 200，内容都在最后一次到齐。

| 模型 | Accept-Encoding | 压缩 | 段数 | 第一段 | 最后一段 |
|---|---|---|---|---|---|
| Gemini 3.5 Flash | gzip, deflate | 无 | 2 | 10.2 s | 10.2 s |
| Gemini 3.5 Flash | identity | 无 | 2 | 5.4 s | 5.4 s |
| Claude Haiku 5.5 | gzip, deflate | gzip | 1 | 5.0 s | 5.0 s |
| Claude Haiku 5.5 | identity | 无 | 4 | 5.2 s | 5.2 s |

不是压缩造成的，换请求头没有用。是 Farm 还是中间的代理攒着，还不知道。
a) 只有启动时的 “Farm streaming on”，没有提问记录。

## 10. GPT 处理规则文件时约 30 秒后断开（Px 的空闲时限）

Px 默认在连接 30 秒没有任何数据时断开（设置名 `idle`，默认 30）。GPT-5.5 思考时不发数据，
超过 30 秒就会显示 “Bosch Farm ist nicht erreichbar / Connection error”。

在程序文件夹里打开 PowerShell。下面的命令只读，不改任何东西，输出里没有密钥。

a) 失败的请求各用了多久（看 `failed` 那行和它前面几行的时间）：

```powershell
Get-Content "AI_Bot_State\logs\assistant.log" -Encoding UTF8 | Select-String "gpt-|Connection|ProtocolError|RemoteProtocol" | Select-Object -Last 15 | ForEach-Object { $_.Line }
```

b) 3128 端口上是哪个程序，以及它的 `idle` 设置：

```powershell
$p = Get-NetTCPConnection -LocalPort 3128 -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1 | ForEach-Object { Get-Process -Id $_.OwningProcess }
$p | Select-Object ProcessName, Path | Format-List
"PX_IDLE: " + $env:PX_IDLE
$folders = @("$env:APPDATA\px", "$env:USERPROFILE"); if ($p.Path) { $folders += Split-Path $p.Path }
$folders | ForEach-Object { Join-Path $_ "px.ini" } | Where-Object { Test-Path $_ } | ForEach-Object { "== $_"; Select-String -Path $_ -Pattern "^\s*idle" | ForEach-Object { $_.Line } }
```

- 显示 `idle = 30`，或者什么都没有（用默认值 30）：就是这个原因。
- 显示更大的数：原因在别处，把 a) 的输出拍下来。

c) 文字是陆续到的，还是最后一次到齐（先用 Gemini 或 Claude 在聊天里问过至少一个问题）：

```powershell
Get-Content "AI_Bot_State\logs\assistant.log" -Encoding UTF8 | Select-String "stream: " | Select-Object -Last 10 | ForEach-Object { $_.Line }
```

- `first after` 明显小于 `last after`：陆续到，Px 不会断开。
- 两个数几乎一样：最后一次到齐，等待超过 30 秒就会断。

结果（2026-12-31）：b) 已确认 `C:\Program Files\Px\px.ini` 里是 `idle = 30`。

## 11. 每个模型的快速设置（少思考）Farm 接不接受

用来准备“超时后自动用快速设置重试”。对菜单里的每个模型，用标准设置和快速设置各发一个很短的请求，
只发一道小算术题，不发任何公司资料。约 70 个请求，会花少量费用，几分钟跑完。输出里没有密钥。

在程序文件夹里（有 `.env` 和两个 .html 的那个）打开 PowerShell，开着 Px，整段复制：

```powershell
@'
import time, requests
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from dotenv import load_dotenv
import farm_models
import llm_connector_with_prompt_caching as farm
from workbench_startup import FarmEnvironment
ask = ("A machine has 7 stations. Station k needs 3k+2 seconds; stations 2, 4 and 6 can run in parallel "
       "with the station after them. Find the shortest cycle time and explain it in at most 60 words.")
tool = {"name": "submit_result", "description": "Return the result.", "input_schema": {
    "type": "object", "properties": {"answer": {"type": "string"}}, "required": ["answer"]}}
def fast(m):
    n = m.id
    if m.family == "claude":
        if "sonnet-5-5" in n: return {"thinking": {"type": "between_tools"}}
        if any(x in n for x in ("opus-5-5", "opus-5-6", "sonnet-5-6")): return {"output_config": {"effort": "low"}}
        if any(x in n for x in ("haiku-5", "opus-5", "sonnet-5")): return {"thinking": {"type": "disabled"}}
        return None
    if m.family == "gemini":
        if "2.5" in n: return {"thinkingConfig": {"thinkingBudget": 128}}
        low = any(x in n for x in ("gemini-4", "3.7", "3.8", "pro"))
        return {"thinkingConfig": {"thinkingLevel": "LOW" if low else "MINIMAL"}}
    if n.startswith("gpt-"):
        return {"reasoning_effort": "low" if any(x in n for x in ("astra", "gpt-6.1", "gpt-6.2")) else "none"}
    if "deepseek" in n: return {"thinking": {"type": "disabled"}}
    if n.startswith(("glm", "qwen")): return {"chat_template_kwargs": {"enable_thinking": False}}
    return None
def send(m, extra):
    base = farm.farm_base_url().rstrip("/")
    head = {"genaiplatform-farm-subscription-key": key}
    if m.family == "claude":
        url = base + "/google/v1/publishers/anthropic/models/" + m.path_id + ":rawPredict"
        head = {"Authorization": "Bearer " + key}
        body = {"anthropic_version": "vertex-2023-10-16", "max_tokens": 4000, "tools": [tool],
                "tool_choice": {"type": "tool", "name": "submit_result"},
                "messages": [{"role": "user", "content": ask}], **extra}
    elif m.family == "gemini":
        url = base + "/google/v1/publishers/google/models/" + m.path_id + ":generateContent"
        body = {"contents": [{"role": "user", "parts": [{"text": ask}]}], "generationConfig": extra}
    else:
        url = m.openai_base_url(base) + "/chat/completions"
        if m.wants_api_version: url += "?api-version=2024-08-01-preview"
        body = {"model": m.request_model, "messages": [{"role": "user", "content": ask}], **extra}
        body["max_completion_tokens" if m.id.startswith("gpt-") else "max_tokens"] = 4000
    start = time.monotonic()
    try:
        r = requests.post(url, headers=head, json=body, timeout=(15, 120), proxies=farm.requests_proxies())
        text = "%d %5.1fs" % (r.status_code, time.monotonic() - start)
        return text if r.status_code == 200 else text + " " + " ".join(r.text.split())[:150].replace(key, "***")
    except Exception as error:
        return "%s %.1fs" % (type(error).__name__, time.monotonic() - start)
def test(m):
    f = fast(m)
    return m.id, send(m, {}), "-" if f is None else send(m, f)
with FarmEnvironment().use(Path(".env").resolve(), load_dotenv) as key:
    ids = {x["id"] for g in farm_models.menu() for x in g["models"]}
    models = [m for m in farm_models.listed_models() if m.id in ids]
    print("models in the menu:", len(models))
    with ThreadPoolExecutor(4) as pool:
        for name, normal, quick in pool.map(test, models):
            print("%-30s normal %s | fast %s" % (name, normal, quick), flush=True)
'@ | & "$env:USERPROFILE\.conda\envs\thesis\python.exe" -
```

把全部输出拍下来（第一行是菜单里的模型数量）。

- `normal`：标准设置；`fast`：快速设置。`200` = 接受，后面是用时。
- `fast 400 ...`：Farm 或模型不接受这个设置，后面是原因。
- `fast -`：这个模型默认就不思考，或没有这个设置。
- `ConnectionError 30s` 左右：被 Px 断开。

结果（2026-12-31，菜单里全部 43 个模型，各测一次）：GLM-5.3-Flash 从 22.7 s 到 8.4 s；DeepSeek-V4.1-Flash（16.3 / 16.5 s）、
DeepSeek-V4-Flash（2.6 / 4.2 s）和 Qwen3.8-27B（2.5 / 7.5 s）接受设置，但没有变快；Llama 3.3 标准设置 1.0 s。所有 GPT-5 和 GPT-6 型号以及 DeepSeek-V4-Pro 都接受快速设置；GPT-5 用标准设置
30.2 s 断开，快速 6.4 s；GPT-5.5 从 18.0 s 到 8.9 s，GPT-5.6 Sol 从 8.9 s 到 3.0 s；Gemini 4 Carbon 和 Neon 用标准设置
30.2 s 断开，用快速设置 7.3 s 和 12.5 s；Gemini 4 Hydrogen 反过来（21.2 s，快速 30.2 s 断开）。Haiku 5.5、Opus 5、
Sonnet 5 用快速设置没有变快。Sonnet 5.5 和 Opus 5.5 不接受强制工具（`tool_choice`，400），见第 12 节。

## 12. Sonnet 5.5 和 Opus 5.5：换一种方式要求固定格式

这两个模型不接受程序现在用的“强制工具”。这里试官方的另一种方式（`output_config.format`），每种发两次，
共 12 个短请求，约 2 分钟。只发一个编造的装配体，不发公司资料。输出里没有密钥。

等第 11 节跑完后，在同一个文件夹的 PowerShell 里整段复制：

```powershell
@'
import time, requests
from pathlib import Path
from dotenv import load_dotenv
import llm_connector_with_prompt_caching as farm
from workbench_schemas import answer_schema
from workbench_startup import FarmEnvironment
names = ["Linear unit", "Rotary unit", "Gripper"]
schema = answer_schema({"classes": [{"name": n} for n in names]}, classification_required=True)
def close(node):
    if isinstance(node, dict):
        if "properties" in node: node["additionalProperties"] = False
        for value in list(node.values()): close(value)
    elif isinstance(node, list):
        for value in node: close(value)
close(schema)
ask = ("Classify this invented assembly as Linear unit, Rotary unit or Gripper: a servo motor drives a ball screw; "
       "a carriage moves 400 mm on two rails; two small pneumatic jaws are mounted on the carriage. "
       "Answer as JSON with the fields answer and classification (label, confidence, reasons). Keep it short.")
form = {"format": {"type": "json_schema", "schema": schema}}
def cases(name):
    less = {"thinking": {"type": "between_tools"}} if "sonnet" in name else {}
    low = {} if less else {"effort": "low"}
    yield "as now, no format", {}
    yield "format", {"output_config": form}
    yield "format + fast", {**less, "output_config": {**form, **low}}
with FarmEnvironment().use(Path(".env").resolve(), load_dotenv) as key:
    base = farm.farm_base_url().rstrip("/") + "/google/v1/publishers/anthropic/models/"
    for name in ("claude-sonnet-5-5", "claude-opus-5-5"):
        for label, extra in cases(name):
            for turn in (1, 2):
                start = time.monotonic()
                try:
                    r = requests.post(base + name + ":rawPredict", headers={"Authorization": "Bearer " + key},
                                      json={"anthropic_version": "vertex-2023-10-16", "max_tokens": 8192,
                                            "messages": [{"role": "user", "content": ask}], **extra},
                                      timeout=(15, 120), proxies=farm.requests_proxies())
                    info = "%d %5.1fs" % (r.status_code, time.monotonic() - start)
                    if r.status_code == 200:
                        d = r.json()
                        info += " | output tokens %s | %s | %s" % (d.get("usage", {}).get("output_tokens"), d.get("stop_reason"),
                                                                  "+".join(b.get("type", "?") for b in d.get("content", [])))
                    else:
                        info += " " + " ".join(r.text.split())[:220].replace(key, "***")
                except Exception as error:
                    info = "%s %.1fs" % (type(error).__name__, time.monotonic() - start)
                print("%-18s %-18s %d: %s" % (name, label, turn, info), flush=True)
'@ | & "$env:USERPROFILE\.conda\envs\thesis\python.exe" -
```

把 12 行输出拍下来。

- `format` 是 `200`：可以换成这种方式。`400`：不接受，后面是原因。
- `format + fast` 的用时和 `output tokens` 比 `format` 小：快速设置有用。

结果（2026-12-31）：`format` 和 `format + fast` 都是 400：Farm 的组织策略不允许 Claude 用 `structured_outputs`。
不带格式时两个模型都能用（3.4–7.1 s）。所以程序对这两个模型不再要求固定格式，只在提示词里写 JSON 说明（#115）。

## 13. Sonnet 5.5 和 Opus 5.5 接不接受快速设置（用 #115 之后的压缩包）

用程序自己的连接代码，标准和快速各发一次，共 4 个短请求，不发公司资料。在**新的**程序文件夹里（有 `.env`）
打开 PowerShell，开着 Px，整段复制：

```powershell
@'
import logging, time
from pathlib import Path
from dotenv import load_dotenv
from llm_connector_with_prompt_caching import LLMConnector
from workbench_startup import FarmEnvironment
logging.disable(logging.WARNING)
ask = "A servo motor drives a ball screw that moves a carriage. Linear unit or rotary unit? Answer in one sentence."
with FarmEnvironment().use(Path(".env").resolve(), load_dotenv) as key:
    for name in ("claude-sonnet-5-5", "claude-opus-5-5"):
        for fast in (False, True):
            c, seen, start = LLMConnector(name, key), [], time.monotonic()
            c.slow_models = {name} if fast else set()
            answer = c.ask_about_files([], ask, stream=True, event_handler=lambda kind, text: seen.append(kind))
            print("%-18s %-6s | %s | %.1fs | %s" % (name, "fast" if fast else "normal",
                  "accepted" if c.last_status is None and not answer.startswith(("Error", "HTTP")) else "REFUSED %s" % c.last_status,
                  time.monotonic() - start, " ".join(answer.split())[:90]), flush=True)
'@ | & "$env:USERPROFILE\.conda\envs\thesis\python.exe" -
```

把 4 行输出拍下来。`fast` 那行是 `accepted`：可以用。`REFUSED 400`：不接受，超时后就只显示提示，不会有重试的回答。

结果（2026-12-31）：两个模型都接受快速设置：Sonnet 5.5 标准 2.3 s、快速 2.1 s；Opus 5.5 标准 2.5 s、快速 6.2 s（各一次）。

## 14. 刷新后是不是换了聊天，分隔线是什么时候加的

只读，不发送任何东西。输出里有聊天的内部名字和时间，没有问题内容，没有密钥。
在程序文件夹里打开 PowerShell，整段复制：

```powershell
@'
import json, re
from pathlib import Path
home = Path("AI_Bot_State"); names = {}
for p in home.glob("codebook*.json"):
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
        found = re.findall(r'"locked_at": "([^"]+)"', json.dumps(d))
        if found: print("rules locked at", found[0])
    except ValueError: pass
for p in sorted(home.glob("projects/*/*/state.json")):
    d = json.loads(p.read_text(encoding="utf-8")); names[d.get("session_id", "")] = p.parent.name
    t = p.with_name("transcript.jsonl")
    for line in t.read_text(encoding="utf-8").splitlines() if t.exists() else []:
        r = json.loads(line)
        if r.get("role") in ("user", "divider"):
            print(p.parent.name, "|", r.get("time"), "|", r["content"] if r["role"] == "divider" else "question")
print("--- log")
for line in (home / "logs" / "assistant.log").read_text(encoding="utf-8", errors="replace").splitlines()[-3000:]:
    if "LLMConnector ready" in line or "Question stopped" in line or "assistant starting" in line.lower():
        for key, name in names.items():
            if key: line = line.replace(key, name)
        print(line[:19], line.split("root: ")[-1][:150])
'@ | & "$env:USERPROFILE\.conda\envs\thesis\python.exe" -
```

把输出拍下来（最后约 40 行，加上第一行 `rules locked at`）。

## 15. 手动复制更新后：哪些文件还没换、有没有复制漏

只读，不发送任何东西，不改文件。对照的是 2027-01-01 23:23 的压缩包（#128 之后，程序文件和 22:32 的相同）。
换行方式（CRLF/LF）和文件末尾的空行不影响结果。
在 `program` 文件夹（有 `chat_workbench.py` 的那个）里打开 PowerShell，整段复制：

```powershell
@'
import hashlib
from pathlib import Path
want = """
9141b8af47 Bosch_Assembly_Assistant.bat
155350da25 README_Bosch_Assembly_Assistant.md
dcde8e209e batch_classification.py
a4ef993a2d batch_requests.py
5f84054752 chat_workbench.py
72662609b1 code_chat_agent.py
9afa16eddf evaluation.py
0ad3ac8ab0 evaluation_page.py
4586361316 excel_template.py
2d3916b754 farm_models.json
02fe94dc60 farm_models.py
2557b8100c launcher_messages.txt
4bd5f3a42b lexical_search.py
219e5da9b1 llm_connector_with_prompt_caching.py
b792664075 local_document_library.py
e7ce7d0744 model_page.py
e9caab6770 model_pricing.json
b30a798323 page_presence.py
525541edb1 pdf_compress.py
3981af4f60 price_page.py
a9d55fb34f release_safety.py
fa4b99c814 request_runtime.py
5e1087cd14 requirements.txt
ee0b8208ee rule_documents.py
e4d62430a9 rule_files.py
e6873d2099 static/evaluation.html
adb9d68656 static/workbench.css
84f8e2ba92 static/workbench.html
4a8f1b253e static/workbench.js
6fcb66ff8a vector_search.py
370921e640 workbench_classification.py
832c0efd59 workbench_frontend.py
bbb2d83958 workbench_i18n.json
68262763b0 workbench_i18n.py
dc62a3a8f8 workbench_logging.py
d83c0114d5 workbench_materials.py
de9a9943f1 workbench_messages.py
02a6d55aea workbench_model_calls.py
075e4d86ae workbench_models.py
cca570182c workbench_rules.py
7bb45d88c5 workbench_schemas.py
68745f18c8 workbench_session.py
9edca4391e workbench_startup.py
fcd0032799 workbench_state_files.py
996b953a34 workbench_structured.py
a74cfa6a22 workbench_tasks.py
"""
bad = 0
for line in want.split("\n"):
    if not line: continue
    code, name = line.split(" ", 1)
    p = Path(name)
    if not p.exists(): print("MISSING ", name); bad += 1; continue
    data = p.read_bytes()
    if data[:3] == b"\xef\xbb\xbf": data = data[3:]
    data = data.replace(b"\r\n", b"\n").rstrip()
    if hashlib.sha256(data).hexdigest()[:10] != code: print("REPLACE ", name); bad += 1
print("ALL FILES OK" if not bad else "%d files to replace" % bad)
'@ | & "$env:USERPROFILE\.conda\envs\thesis\python.exe" -
```

先跑一次：`REPLACE` 是内容不同、要换的文件，`MISSING` 是缺少的文件。
全部换完再跑一次：应只显示 `ALL FILES OK`，然后才启动程序。

## 16. 新的文件夹结构：在最外层生成启动文件

先准备好：新文件夹（例如 `BAA_neu`）里有 `program`，它是原来程序文件夹的完整副本。
在 `BAA_neu` 里打开 PowerShell（不是在 `program` 里），整段粘贴。它只新建一个 `.bat`，不改其他文件。

```powershell
& {
if (-not (Test-Path .\program\Bosch_Assembly_Assistant.bat)) { "STOP: folder 'program' not found here" }
elseif (Test-Path .\Bosch_Assembly_Assistant.bat) { "STOP: start file already exists" }
else {
@'
@echo off
rem Starts the Bosch Assembly Assistant.
rem All program files are in the folder "program" next to this file.
if exist "%~dp0program\Bosch_Assembly_Assistant.bat" goto start
echo.
echo   Der Ordner "program" fehlt. Bitte die ZIP-Datei zuerst vollstaendig entpacken.
echo   The folder "program" is missing. Please extract the ZIP file completely first.
echo.
pause
exit /b 1
:start
call "%~dp0program\Bosch_Assembly_Assistant.bat" %*
exit /b %errorlevel%
'@ -split "`r?`n" | Set-Content -Encoding ascii .\Bosch_Assembly_Assistant.bat
"OK: start file created"
}
}
```

显示 `OK: start file created` 后，双击 `BAA_neu` 里的 `Bosch_Assembly_Assistant.bat`。

## 17. 从保存的 Pricing 和 Model Endpoint Reference 网页里找网址

在放着这两个 `.html` 的文件夹里打开 PowerShell（按住 Shift，在空白处点右键，选“在终端中打开”），整段粘贴。
只读文件，不联网，不改任何东西。

```powershell
Get-ChildItem -Path . -Recurse -Depth 2 -Filter '*Bosch Model Farm*.html' | ForEach-Object {
  "== " + $_.Name
  $t = [IO.File]::ReadAllText($_.FullName)
  $m = [regex]::Match($t, 'saved from url=\(\d+\)([^\s]+)')
  if ($m.Success) { "saved from: " + $m.Groups[1].Value } else { "saved from: -" }
  foreach ($n in 'ajs-base-url', 'ajs-page-id', 'ajs-latest-page-id') {
    $m = [regex]::Match($t, 'name="' + $n + '"\s+content="([^"]*)"')
    if ($m.Success) { $n + ": " + $m.Groups[1].Value }
  }
  $m = [regex]::Match($t, '<link[^>]*rel="(?:canonical|shortlink)"[^>]*>')
  if ($m.Success) { $m.Value }
}
```

`saved from:` 后面就是保存时的网址。那里是 `-` 时，用另外两行拼出来：
`<ajs-base-url>/pages/viewpage.action?pageId=<ajs-page-id>`。拼好后先在浏览器里打开，看是不是对的页面。
