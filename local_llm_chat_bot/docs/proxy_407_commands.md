# 代理 407 故障：可直接复制的命令

现象：模型测试失败，`Error after 3 attempts: ProxyError`；黑色窗口里是
`407 Proxy authentication required`，开头一行显示
`HTTPS_PROXY=http://rb-proxy-de.bosch.com:8080`。

原因：程序直接连公司代理，没有认证。能用的 VS Code 终端走的是本地代理
`http://127.0.0.1:3128`（它替程序完成 Windows 认证）。目标：让程序也走
`127.0.0.1:3128`。

所有命令都在 **PowerShell** 里运行（VS Code 终端或开始菜单里的 PowerShell 都可以）。
每一步先运行第 0 步那一行，设置软件文件夹路径。

## 0. 设置软件文件夹（每次新开 PowerShell 先运行）

```powershell
$A = "C:\Users\wdu4fe\Documents\Python_Projects\BoschTools\Bosch_Assembly_Assistant"
```

## 1. 本地代理是否在运行

```powershell
Test-NetConnection 127.0.0.1 -Port 3128 -InformationLevel Quiet
Get-NetTCPConnection -LocalPort 3128 -State Listen -ErrorAction SilentlyContinue | ForEach-Object { Get-Process -Id $_.OwningProcess } | Select-Object Id, ProcessName, Path
```

- `True` 并列出一个进程：本地代理在运行，继续第 2 步。
- `False`：本地代理没运行，先启动它（VS Code 里能用说明平时它会运行）。

## 2. 经本地代理能否到达 Farm

```powershell
curl.exe -s -o NUL -w "%{http_code}`n" -x http://127.0.0.1:3128 https://aoai-farm.bosch-temp.com/api
curl.exe -s -o NUL -w "%{http_code}`n" -x http://rb-proxy-de.bosch.com:8080 https://aoai-farm.bosch-temp.com/api
```

- 第一行应是 `401`、`404` 之类（不是 `407`、不是 `000`）：本地代理能用。
- 第二行应是 `407`：证明直连公司代理就是故障原因。

## 3. 代理设置从哪里来

```powershell
Select-String -Path "$A\.env" -Pattern "PROXY"
"User:    " + [Environment]::GetEnvironmentVariable("HTTPS_PROXY", "User")
"Machine: " + [Environment]::GetEnvironmentVariable("HTTPS_PROXY", "Machine")
```

Windows 设置的 `HTTPS_PROXY` 优先于 `.env` 里的 `HTTPS_PROXY`，所以修复用的是
`WORKBENCH_PROXY`（第 4 步），它只对这个程序生效，并且优先于 Windows 设置。

## 4. 在软件的 `.env` 里设置 WORKBENCH_PROXY（需要 2026-12-10 之后的版本）

```powershell
Copy-Item "$A\.env" "$A\.env.bak" -Force
$lines = Get-Content "$A\.env" | Where-Object { $_ -notmatch '^\s*WORKBENCH_PROXY\s*=' }
$lines + @("WORKBENCH_PROXY=http://127.0.0.1:3128") | Set-Content "$A\.env" -Encoding utf8
Select-String -Path "$A\.env" -Pattern "PROXY"
```

最后一行应显示 `WORKBENCH_PROXY=http://127.0.0.1:3128`。key 那一行不会被改动。然后双击
`Bosch_Assembly_Assistant.bat` 重新启动，黑色窗口开头应显示
`WORKBENCH_PROXY=http://127.0.0.1:3128, HTTPS_PROXY=http://127.0.0.1:3128`，再点“模型测试”。

恢复原来的 `.env`：

```powershell
Copy-Item "$A\.env.bak" "$A\.env" -Force
```

## 5. 临时办法：在设置好代理的 PowerShell 里启动软件

不改任何文件，只对这个 PowerShell 窗口有效：

```powershell
$env:HTTPS_PROXY = "http://127.0.0.1:3128"
$env:HTTP_PROXY  = "http://127.0.0.1:3128"
& "$A\Bosch_Assembly_Assistant.bat"
```

## 6. 查看日志

```powershell
Select-String -Path "$A\AI_Bot_State\logs\assistant.log" -Pattern "network:" | Select-Object -Last 1
Get-Content "$A\AI_Bot_State\logs\assistant.log" -Tail 30
```

第一行显示程序启动时看到的代理；第二行是最近 30 行日志（不含 key 和文档内容，可以直接发给 Claude）。

## 7. 只在确认需要时：把 Windows 用户变量改成本地代理

会影响这台电脑上所有读取 `HTTPS_PROXY` 的程序；改完要重新登录或重开终端。先记下第 3 步的原值。

```powershell
[Environment]::SetEnvironmentVariable("HTTPS_PROXY", "http://127.0.0.1:3128", "User")
[Environment]::SetEnvironmentVariable("HTTP_PROXY",  "http://127.0.0.1:3128", "User")
```
