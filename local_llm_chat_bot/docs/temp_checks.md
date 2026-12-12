# 临时查问题用的命令

查完可以删掉这个文件。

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

## 7. Prompt für Gemini: drei Batch-Skripte zusammenfassen

把三个脚本和它们用到的 prompt 文件、配置文件一起交给 Gemini，然后粘贴下面的提示词。输出按编号分段，每段拍一张照片；prompt 原文太长时，直接拍 prompt 文件本身也可以。

```text
You get three Python batch-classification scripts (PDF input, text input, image input) plus the prompt and config files they use. Another developer must rebuild exactly the same behaviour and the same Excel output in a different program WITHOUT seeing the code. Write a precise technical specification in English, in numbered sections exactly as below. Rules: copy every prompt text, column header, sheet name, constant, regex, file pattern and default value VERBATIM in code blocks (do not paraphrase or shorten them); write "NOT IN CODE" when something is not defined; write "UNCLEAR" with the line number when you are unsure; replace API keys, passwords and internal hostnames with <REDACTED>. Describe the three scripts side by side and state every difference between them explicitly.

1. Overview: purpose of each script, command-line arguments and their defaults, config constants, environment variables, input and output paths.
2. Input discovery: folder structure expected, what counts as one item (one Baugruppe / one file / one folder), file extensions and filename patterns, sorting order, files that are skipped, how already processed items are detected (resume/skip).
3. Preprocessing per mode: PDF (sent as file or as text? page limits, page selection, rendering to images, DPI, size limits), text (extraction library, encoding, truncation length, cleaning), image (formats, resizing, compression, maximum number of images). Exact numbers.
4. Classification rules / Codebook: which file, how it is loaded and inserted into the prompt (full text or excerpt), list of allowed class names and how it is built.
5. Prompts: the exact system prompt and user prompt templates VERBATIM, every placeholder, and how each placeholder is filled. Few-shot examples if any.
6. Model call: the connector class and method, model name, temperature, max output tokens, thinking setting, response schema or JSON mode, number of calls per item, retries and waits, timeouts, parallelism, delays between calls, caching.
7. Output parsing: the expected model answer format, how it is parsed (JSON keys, regex), validation against the allowed classes, what happens on parse failure or invalid label (retry, default value, error text).
8. Excel output: file name pattern, sheet names, ALL column headers in exact order, and for each column what it contains and how it is computed; one row per what; formatting (column widths, wrap, colours, freeze panes, filters, number formats); summary or statistics sheets; whether an existing file is appended to or replaced; how errors appear in the sheet.
9. Logging and costs: log files, token usage or cost columns, progress output.
10. Dependencies: imported packages and any version-specific behaviour.
11. Differences between the three scripts: a table with one row per aspect above.
```
