# anlin-jyeoo-paper-formatter

把 **菁优网（jyeoo.com）组卷页面** 一键转换成可直接打印 / 导出 PDF 的干净试卷：自动去除交互按钮与答案高亮，把 MathJye 数学公式转成纯 CSS 布局，不依赖页面 JS。

同时可作为 WorkBuddy 技能使用（触发词：菁优网、菁优网组卷、组卷导出、试卷格式化、试卷转 PDF 等）。

## 特性

- **一键净化**：书签点一下即可弹出干净试卷，无需安装 Python，公式已由原页面渲染好，零风险。
- **离线批处理**：也可复制试卷核心区域 HTML，用脚本离线清洗、导出 PDF，适合批量与二次编辑。
- **公式还原**：分数、根号、n 次方根、上下标、矩阵、括号围栏、积分号等 MathJye 结构逐项转纯 CSS，不依赖 `MLCore.min.new.js`。
- **版式稳定**：附带本地样式表 `jye-root-3.01.css`，打印版式不受网页改版影响。
- **答案不泄露**：默认移除正确答案高亮与「显示答案」按钮，输出适合直接发给学生。

## 目录结构

```
anlin-jyeoo-paper-formatter/
├── SKILL.md                      # WorkBuddy 技能说明与触发词
├── README.md                     # 本说明
├── scripts/
│   ├── formatpaper.py            # 清洗 HTML + MathJye 公式转纯 CSS
│   └── to_pdf.py                 # 调用本机 Edge/Chrome 无头打印 PDF
├── assets/
│   ├── bookmarklet.html          # 一键书签安装页
│   └── jye-root-3.01.css         # 本地样式表
└── references/
    └── README_original.md        # 原仓库说明 + MathJye 公式逆向对照表
```

## 安装

### 作为 WorkBuddy 技能

把本仓库克隆或复制到 WorkBuddy 用户级技能目录 `<用户主目录>/.workbuddy/skills/anlin-jyeoo-paper-formatter/`，新开会话即可通过触发词调用。

### 作为独立命令行工具

需要 Python 3.8+，安装两个依赖：

```bash
pip install beautifulsoup4 lxml
```

PDF 导出还需本机已安装 Microsoft Edge 或 Google Chrome（无需额外 pip 包）。

## 用法

### 方式 A：一键书签（推荐，零依赖）

1. 用浏览器打开 `assets/bookmarklet.html`。
2. 把页面上的蓝色按钮「菁优组卷净化」拖到书签栏；若拖不动，右键按钮 → 复制链接地址 → 手动新建书签并粘贴到 URL。
3. 登录菁优网，正常组卷，进入组卷完成页。
4. 点击一下该书签，会弹出新窗口显示干净试卷。
5. 直接 `Ctrl+P` 打印，或「另存为 PDF」。

> 原理：菁优网页面加载时 JS 已把公式渲染成 DOM，书签脚本只复制试卷核心内容、去掉交互元素并连同 CSS 写入新窗口，公式无需重新渲染。

### 方式 B：离线脚本 / 批量

1. 在菁优网组卷完成页按 `F12` → 元素选择器选中最外层试卷容器（通常含 `h1.paper-title` 与题目列表）→ 右键 `Copy` → `Copy outerHTML`。
2. 粘贴保存为 `core.html`。
3. 运行格式化脚本：

```bash
python scripts/formatpaper.py core.html -o out
```

输出 `out/{试卷标题}.html` 和 `out/jye-root-3.01.css`。整页 HTML 同样支持（会自动取 `<body>` 内容）。

4. （可选）导出 PDF：

```bash
python scripts/to_pdf.py "out/{试卷标题}.html"
```

生成同名 `.pdf`（需联网加载公式字体与题目图片）。

### 命令行参数

| 脚本 | 参数 | 说明 |
|---|---|---|
| `formatpaper.py` | `input` | 输入 HTML 文件，默认 `core.html` |
| | `-o / --output` | 输出目录，默认当前目录 |
| | `--css` | 可选，手动指定 `jye-root-3.01.css` 路径（默认自动探测） |
| `to_pdf.py` | `input` | 格式化后的试卷 HTML |
| | `-o / --output` | 输出 PDF 路径，默认与 HTML 同名 |
| | 环境变量 `JYEOO_BROWSER` | 指定 Edge/Chrome 可执行文件路径 |

## 清洗规则

| 处理项 | 目标 |
|---|---|
| 组卷提示、解析/收藏/下载/试题篮按钮 | `div.fieldtip`、`fieldtip-left`、`fieldtip-right` |
| 显示答案按钮 | `id="isAnswer"` |
| 标签页导航 | `div.tab-ctrl`、`div.paper-tab-ctrl` |
| 试卷分析区（含图表/导出按钮） | `id="otherDetail"` |
| 元信息区交互元素 | `div.h2-txt` 内带 class 的 span |
| 正确答案高亮 | `label.s.sh`、`label.sh` 移除 `sh` 类 |

MathJye 公式转换覆盖 `mfrac`（分数）、`msqrt`/`mroot`（平方根 / n 次方根）、`msup`/`msub`/`msubsup`（上下标）、`mover`/`munder`/`munderover`（上下标记、求和号）、`mtable`/`mtr`/`mtd`（矩阵）、`mfenced`（括号围栏、大括号）、`menclose`（围框/长除法）、积分号 `dsInt` 等；完整 DOM 对照见 `references/README_original.md`。

## 常见问题

| 现象 | 原因 / 处理 |
|---|---|
| 排版错乱或定位不到试卷容器 | 菁优网页面改版导致选择器失效，需按新 outerHTML 更新规则 |
| 分数/根号显示异常 | 输入为 2022 年旧版 table 结构，本工具仅支持新版 div 嵌套结构 |
| PDF 缺公式字体或题目图片 | 离线或 `img.jyeoo.net` 不可达，联网重试即可 |
| 提示未找到浏览器 | 安装 Edge/Chrome，或设置 `JYEOO_BROWSER` |
| 找不到文件 | 路径含中文/空格时加双引号，建议使用绝对路径 |
| 书签点击无反应 | 页面改版或浏览器拦截 `javascript:` 书签，改用方式 B 并反馈新样本 |

## 边界与说明

- 本工具只处理**组卷完成之后**的格式化与导出，不代替登录菁优网、点选题目或生成组卷。
- 输出默认为**不含答案**的干净卷面；如需答案请事先自行保存。
- 公式字体与题目图片为在线引用（`img.jyeoo.net`），离线环境会缺字体/缺图。
- 页面结构或 MathJye 类名改版后可能失效，届时需提供新的 outerHTML 样本调整选择器。
- 本工具不含任何登录凭据，不采集、不上传、不存储个人信息或账号数据。

## 来源

基于开源项目 `xmisland/jyeoo-paper-formatter` 改造封装，增加离线脚本参数化、PDF 导出脚本与 WorkBuddy 技能说明。按原仓库用途供学习与学生试卷排版使用。
