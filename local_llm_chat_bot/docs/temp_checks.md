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
