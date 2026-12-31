# Bosch Assembly Assistant auf einem neuen Rechner / on a new PC / 在新电脑上使用

Deutsch · English · 中文 – gleicher Inhalt / same content / 内容相同.

---

## Deutsch

**Kurz:** RB Local Proxy Manager starten → `.env` in den Programmordner legen →
`Bosch_Assembly_Assistant.bat` doppelklicken → beim ersten Mal **Y** drücken.

1. **RB Local Proxy Manager starten.** Der Bosch-Proxy lässt Python nur über Px
   (127.0.0.1:3128) ins Internet; ohne Px schlagen Farm-Anfragen und das
   Installieren der Pakete mit Fehler 407 fehl.
2. **Zip entpacken** an einen Ort, an dem Sie schreiben dürfen (z. B. Dokumente).
3. **`.env` in den entpackten Ordner legen** mit dem Farm-Schlüssel:
   `BOSCH_FARM_SUBSCRIPTION_KEY=...`. Den Schlüssel nicht per Mail oder Chat
   weitergeben.
4. **`Bosch_Assembly_Assistant.bat` doppelklicken.** Das Fenster
   - prüft, ob Px läuft (sonst: R = erneut prüfen, C = ohne Px öffnen (Modelle nicht erreichbar), Q = beenden),
   - sucht ein Python mit den Paketen (auch Anaconda/conda, ohne `conda activate`),
   - bietet sonst an, im Ordner eine eigene Umgebung `.venv` anzulegen:
     **Y** drücken; die Pakete werden über Px installiert (einige Minuten),
   - startet das Programm und öffnet den Browser.
5. **Fenster offen lassen** – schließen beendet das Programm. Spätere Starts:
   nur noch Doppelklick (das gefundene Python wird gemerkt).

**Mit eigener Anaconda-Umgebung statt `.venv`** (optional, in der Anaconda
Prompt, Px läuft):

```
set HTTPS_PROXY=http://127.0.0.1:3128
set HTTP_PROXY=http://127.0.0.1:3128
conda create -n bosch_assistant python=3.11 -y
conda activate bosch_assistant
pip install -r "C:\...\Bosch_Assembly_Assistant\requirements.txt"
```

Wenn `conda create` scheitert (Standard-Kanal gesperrt):
`conda create -n bosch_assistant -c conda-forge python=3.11 -y`.

**Probleme**
- *407 / „Proxy authentication required“*: Px läuft nicht → RB Local Proxy Manager starten.
- *„Kein Python 3 gefunden“*: Python 3.10+ oder Anaconda installieren.
- *Paketinstallation scheitert*: Px läuft? Dann Fenster schließen, `.venv`-Ordner löschen, neu starten.
- Bitte ein Foto des schwarzen Fensters schicken, wenn etwas nicht klappt.

---

## English

**Short:** start RB Local Proxy Manager → put `.env` into the program folder →
double-click `Bosch_Assembly_Assistant.bat` → press **Y** the first time.

1. **Start RB Local Proxy Manager.** The Bosch proxy lets Python out only
   through Px (127.0.0.1:3128); without Px, Farm requests and installing the
   packages fail with error 407.
2. **Unzip** to a place you can write to (e.g. Documents).
3. **Put `.env` into the unzipped folder** with the Farm key:
   `BOSCH_FARM_SUBSCRIPTION_KEY=...`. Do not send the key by mail or chat.
4. **Double-click `Bosch_Assembly_Assistant.bat`.** The window
   - checks that Px runs (otherwise: R = check again, C = open without Px (models not reachable), Q = quit),
   - looks for a Python with the packages (also Anaconda/conda, no `conda activate`),
   - otherwise offers to create a private environment `.venv` in the folder:
     press **Y**; the packages are installed through Px (a few minutes),
   - starts the program and opens the browser.
5. **Keep the window open** – closing it stops the program. Later starts:
   just double-click (the Python found is remembered).

**With your own Anaconda environment instead of `.venv`** (optional, in the
Anaconda Prompt, Px running):

```
set HTTPS_PROXY=http://127.0.0.1:3128
set HTTP_PROXY=http://127.0.0.1:3128
conda create -n bosch_assistant python=3.11 -y
conda activate bosch_assistant
pip install -r "C:\...\Bosch_Assembly_Assistant\requirements.txt"
```

If `conda create` fails (default channel blocked):
`conda create -n bosch_assistant -c conda-forge python=3.11 -y`.

**Problems**
- *407 / "Proxy authentication required"*: Px is not running → start RB Local Proxy Manager.
- *"No Python 3 was found"*: install Python 3.10+ or Anaconda.
- *Package installation fails*: is Px running? Then close the window, delete the `.venv` folder, start again.
- Please send a photo of the black window if something goes wrong.

---

## 中文

**简单说：** 打开 RB Local Proxy Manager → 把 `.env` 放进程序文件夹 →
双击 `Bosch_Assembly_Assistant.bat` → 第一次按 **Y**。

1. **打开 RB Local Proxy Manager。** 公司代理只允许 Python 通过 Px
   （127.0.0.1:3128）上网；没有 Px，Farm 请求和安装软件包都会报错 407。
2. **解压** 到有写入权限的位置（例如“文档”）。
3. **把 `.env` 放进解压后的文件夹**，里面写 Farm 密钥：
   `BOSCH_FARM_SUBSCRIPTION_KEY=...`。不要通过邮件或聊天发送密钥。
4. **双击 `Bosch_Assembly_Assistant.bat`。** 窗口会：
   - 检查 Px 是否在运行（没运行时：R = 重新检查，C = 不用 Px 打开（连不上模型），Q = 退出）；
   - 查找装好软件包的 Python（也包括 Anaconda / conda 环境，不需要 `conda activate`）；
   - 找不到时询问是否在文件夹里新建独立环境 `.venv`：按 **Y**，软件包会通过 Px 安装（约几分钟）；
   - 启动程序并自动打开浏览器。
5. **保持窗口开着**，关闭窗口程序就停止。以后启动只需双击（找到的 Python 会被记住）。

**用自己的 Anaconda 环境代替 `.venv`**（可选，在 Anaconda Prompt 里运行，Px 要开着）：

```
set HTTPS_PROXY=http://127.0.0.1:3128
set HTTP_PROXY=http://127.0.0.1:3128
conda create -n bosch_assistant python=3.11 -y
conda activate bosch_assistant
pip install -r "C:\...\Bosch_Assembly_Assistant\requirements.txt"
```

如果 `conda create` 失败（默认下载源被限制）：
`conda create -n bosch_assistant -c conda-forge python=3.11 -y`。

**常见问题**
- *407 / “Proxy authentication required”*：Px 没有运行 → 打开 RB Local Proxy Manager。
- *“没有找到 Python 3”*：先安装 Python 3.10 以上或 Anaconda。
- *安装软件包失败*：确认 Px 在运行，然后关闭窗口、删除 `.venv` 文件夹、重新双击。
- 出问题时，请把黑色窗口拍照发过来。
