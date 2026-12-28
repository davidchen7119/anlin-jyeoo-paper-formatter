---
name: anlin-jyeoo-paper-formatter
description: 将菁优网（jyeoo.com）组卷页面转为可直接打印、导出 PDF 的干净试卷 HTML，去除交互按钮与答案高亮、把 MathJye 数学公式转成纯 CSS 布局。当用户提到菁优网、菁优网组卷、菁优网试卷、组卷导出、试卷净化、试卷格式化/美化、把组卷页面变成可打印试卷、试卷转 PDF 时触发。
agent_created: true
---

# 菁优网组卷格式化（anlin-jyeoo-paper-formatter）

把菁优网组卷完成页的 HTML，清洗成一份**干净、可打印、可导出 PDF** 的试卷 HTML：
- 删除组卷次数提示、解析/收藏/下载/试题篮等交互按钮、标签页导航、试卷分析区、显示答案按钮；
- 清除正确答案高亮（`label.s.sh` / `label.sh` 的 `sh` 类）；
- 把 MathJye 数学公式（分数、根号、上下标、矩阵、括号、积分等）逐项转成**纯 CSS 布局**，不依赖页面原有的 `MLCore.min.new.js` 渲染脚本；
- 自动附带本地样式表 `jye-root-3.01.css`，保证打印版式稳定。

## 一、能力边界（先讲清楚，避免误用）

| 项目 | 说明 |
|---|---|
| 负责范围 | 「组卷完成之后」的页面清洗、公式还原、打印与 PDF 导出 |
| 不负责 | 登录菁优网、点选题目、生成组卷、联网抓取需登录态的页面 |
| 输入要求 | 菁优网组卷页「试卷核心区域」的 outerHTML 片段，或整页 `.html` |
| 答案处理 | 输出**不含答案**的干净卷面（移除答案高亮是设计行为）；需要答案请用户事先另存 |
| 公式兼容 | 仅支持**新版 div 嵌套** MathJye 结构；2022 年旧版（table 实现分数）不保证正确 |
| 联网需求 | 公式字体与题目图片来自 `img.jyeoo.net`，PDF 导出/完整显示需联网；离线会缺字体/缺图 |

## 二、目录结构

```
<skill_dir>/
├── SKILL.md                      # 本说明
├── scripts/
│   ├── formatpaper.py            # 清洗 HTML + MathJye 公式转纯 CSS
│   └── to_pdf.py                 # 调用本机 Edge/Chrome 无头打印 PDF
├── assets/
│   ├── bookmarklet.html          # 一键书签安装页（浏览器打开后拖按钮到书签栏）
│   └── jye-root-3.01.css         # 本地样式表（脚本自动复制到输出目录）
└── references/
    └── README_original.md        # 原仓库说明 + MathJye 公式逆向对照表
```

## 三、环境准备

- Python 3.8+
- 依赖包：`beautifulsoup4`、`lxml`（缺失时运行 `python -m pip install beautifulsoup4 lxml`）
- PDF 导出：本机需安装 Microsoft Edge 或 Google Chrome；也可用环境变量 `JYEOO_BROWSER` 指定浏览器 exe 路径
- 无需显卡、无需额外模型、无需 API Key

## 四、操作流程

### 第 0 步：确认输入形态

1. **用户已提供 HTML 文件**（`core.html` 或整页 `.html`）→ 直接跳到「第 2 步」。
2. **用户只给了 URL / 截图** → 说明无法代替登录抓取，请用户在下面两种采集方式里二选一：
   - **方式 A（推荐，一键书签）**：浏览器打开 `<skill_dir>/assets/bookmarklet.html`，把「菁优组卷净化」蓝色按钮拖到书签栏（拖不动就右键复制链接地址 → 手动新建书签粘贴）；登录菁优网、组卷完成后在组卷页点一下该书签，会弹出新窗口显示干净试卷，直接 Ctrl+P 打印 / 另存 PDF。
     - 原理：菁优网页面加载时 JS 已把 MathJye 公式渲染成 DOM，书签脚本只 clone 核心内容、删交互元素、连同 CSS 复制到新窗口，公式无需再渲染，零风险。
   - **方式 B（离线/批量）**：组卷页按 F12 → 用元素选择器选中最外层试卷容器（通常含 `h1.paper-title` 与题目列表）→ 右键 Copy → Copy outerHTML → 粘贴保存为 `core.html` 交给本技能。适合离线处理、批量导出或需要二次编辑。

### 第 1 步（仅方式 A）：书签安装与一键净化

无需运行脚本。若用户反馈书签点击后无反应，多半是页面改版导致选择器失效，请其提供新的 outerHTML 样本，转用方式 B 并反馈待修。

### 第 2 步（方式 B）：运行格式化脚本

```bash
python "<skill_dir>/scripts/formatpaper.py" "<输入.html>" -o "<输出目录>"
```

参数说明：
- 位置参数 `input`：输入 HTML 文件，默认 `core.html`；片段或整页均可（整页会自动取 `<body>` 内容并清掉 html/body 残留标签）。
- `-o / --output`：输出目录，默认当前目录；不存在会自动创建。
- `--css`：可选，手动指定 `jye-root-3.01.css` 路径；默认自动探测 `<skill_dir>/assets/` 或脚本同目录。

脚本行为：
- 提取 `h1.paper-title` 作为试卷标题，输出 `{标题}.html`（文件名非法字符替换为 `_`）；找不到标题时用「试卷」。
- 把 `assets/jye-root-3.01.css` 复制到输出目录，保证 `<link href="jye-root-3.01.css">` 相对引用可用。
- 控制台会依次打印各清洗步骤的 `[OK]` 日志，便于核对。

### 第 3 步（可选）：导出 PDF

```bash
python "<skill_dir>/scripts/to_pdf.py" "<输出.html>"
```

- 位置参数 `input`：第 2 步生成的试卷 HTML。
- `-o / --output`：可选，输出 PDF 路径，默认与 HTML 同名同目录。
- 使用 `--headless=new --print-to-pdf-no-header --virtual-time-budget=8000` 调用本机 Edge/Chrome，临时 profile 用完即清理。
- 需要联网才能加载公式字体与题目图片。

### 第 4 步：交付

用 `present_files` 把生成的 HTML / PDF 交给用户，并在回复中说明：
- 已去除答案高亮与交互元素，输出为不含答案的干净卷面；
- 公式字体/题目图片为在线引用，离线打开会缺图；
- 打印前建议在浏览器里 Ctrl+P 预览一次版式。

## 五、清洗规则明细（排障时对照）

| 处理项 | 目标选择器 / 规则 |
|---|---|
| 组卷提示与操作按钮 | `div.fieldtip`、`fieldtip-left`、`fieldtip-right` |
| 显示答案按钮 | `id="isAnswer"` |
| 标签页导航 | `div.tab-ctrl`、`div.paper-tab-ctrl` |
| 试卷分析区 | `id="otherDetail"`（含 echarts 图表、导出按钮） |
| 元信息区交互 span | `div.h2-txt` 内带 class 的 span（保留非交互元信息） |
| 答案高亮 | `label.s.sh`、`label.sh` 移除 `sh` 类 |

MathJye 公式转换覆盖：`mfrac`（分数）、`msqrt`（平方根）、`mroot`（n 次方根）、`msup`/`msub`/`msubsup`（上下标）、`mover`/`munder`/`munderover`（上下标记、求和号）、`mtable`/`mtr`/`mtd`（矩阵/表格）、`mfenced`（括号围栏、大括号 `dsBraceL`）、`mi`/`mn`/`mo`/`mtext`/`mspace`、`menclose`（围框/长除法）、积分号 `dsInt`。详细的 DOM 结构对照见 `references/README_original.md`。

## 六、常见问题与处理

| 现象 | 原因 | 处理 |
|---|---|---|
| 输出 HTML 排版错乱 / 定位不到试卷容器 | 菁优网页面改版，选择器失效 | 让用户提供新的试卷核心区域 outerHTML，据此更新 `REMOVE_CLASSES` 等规则 |
| 分数/根号显示异常 | 输入是 2022 年旧版 table 结构 | 本技能不支持旧结构，建议重新组卷获取新版页面 |
| PDF 缺公式字体或缺题目图片 | 离线或 `img.jyeoo.net` 不可达 | 联网后重试；或先在浏览器确认图片能正常加载 |
| `to_pdf.py` 报未找到浏览器 | 未装 Edge/Chrome 或不在默认路径 | 安装其一，或设置 `JYEOO_BROWSER` 指向浏览器 exe |
| 命令报找不到文件 | 路径含中文/空格未加引号，或相对路径基准不对 | 路径一律加双引号，优先使用绝对路径 |
| 书签点击无反应 | 页面改版或浏览器拦截 `javascript:` 书签 | 改用方式 B 离线脚本，并反馈新样本 |

## 七、维护说明

- 书签页 `assets/bookmarklet.html` 由构建脚本 `bookmarklet.py`（原仓库内）把可读 JS 压缩成 `javascript:` URL 生成；**改书签逻辑要改可读 JS 后重跑构建脚本，不要手改压缩后的链接**。
- 原仓库说明与 MathJye 逆向对照表见 `references/README_original.md`。
- 本技能为独立封装版，不含登录凭据、不读写游戏/网站账号数据，也不在文档中记录任何本机路径或个人信息。
