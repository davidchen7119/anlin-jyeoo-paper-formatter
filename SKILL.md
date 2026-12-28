---
name: anlin-jyeoo-paper-formatter
description: 将菁优网（jyeoo.com）组卷页面转为可直接打印/导出 PDF 的干净试卷，去除交互按钮与答案高亮、把 MathJye 公式转成纯 CSS。当用户提到菁优网组卷、菁优网试卷、组卷导出、试卷格式化/美化、把组卷页面变成可打印试卷时触发。
agent_created: true
---

# 菁优网组卷格式化（anlin-jyeoo-paper-formatter）

把菁优网组卷页面的 HTML 转成干净的、可打印的试卷 HTML（可再导出 PDF）。
清洗掉组卷次数提示、解析/收藏/下载按钮、显示答案按钮、标签页、试卷分析区与答案高亮；MathJye 数学公式转为纯 CSS 布局，不依赖页面 JS。

## 先讲清边界

- 本技能只处理「组卷完成之后」的格式化与导出，不能代替用户登录菁优网、点选题目、生成组卷。
- 输入必须是菁优网组卷页面「试卷核心区域」的 HTML，或用户提供的整页 HTML。
- 输出默认是**不含答案**的干净卷面（原设计会删掉答案高亮），需要答案请让用户提前另存。

## 第一步：确认输入

1. 用户已给 HTML 文件（`core.html` 或整页 `.html`）→ 直接进入「处理流程」。
2. 用户只给了组卷页面 URL / 截图 → 无法直接抓取（需登录态），请用户在两种方式中二选一：
   - **方式 A（推荐，一键）**：用浏览器打开 `<skill_dir>/assets/bookmarklet.html`，把「菁优组卷净化」蓝色按钮拖到书签栏；到菁优网组卷页面点一下该书签，新窗口即干净试卷，直接 Ctrl+P 打印 / 另存 PDF。书签里公式已由原页面 JS 渲染好，零风险。
   - **方式 B（离线/批量）**：组卷页 F12 → 选中最外层试卷容器 → 右键 Copy → Copy outerHTML → 粘贴保存为 `core.html` 交给本技能。

## 第二步：处理流程

1. 运行格式化脚本：
   ```bash
   python "<skill_dir>/scripts/formatpaper.py" "<输入.html>" -o "<输出目录>"
   ```
   - 依赖 `beautifulsoup4`、`lxml`，缺失时先 `python -m pip install beautifulsoup4 lxml`。
   - 脚本提取 `h1.paper-title` 作为试卷标题并输出 `{标题}.html`（文件名非法字符转为 `_`），同时把 `assets/jye-root-3.01.css` 复制到输出目录，保证相对引用可用。
   - 整页 HTML 也能处理（会自动拿 `<body>` 内容并清掉 html/body 残留标签）。
2. （可选）导出 PDF：
   ```bash
   python "<skill_dir>/scripts/to_pdf.py" "<输出.html>"
   ```
   调用本机 Edge/Chrome 无头打印，输出同名 `.pdf`；需联网（公式字体与题目图片来自 img.jyeoo.net）。
3. 用 present_files 把生成的 HTML / PDF 交给用户。回复里说明：已去除答案与交互元素；公式字体/图片为在线引用，离线会缺图；打印前建议在浏览器里 Ctrl+P 预览一次。

## 注意事项

- 不要试图保留答案：移除 `label.s.sh` 答案高亮是设计行为。
- 仅支持新版（div 嵌套）MathJye 公式结构；2022 年旧版（table 实现分数）不保证渲染正确。
- 页面改版时选择器可能失效（定位不到 `div.fleft > div.fleft.bg-fff.pt15` 或公式错乱），此时告知用户并让其提供新的 outerHTML 样本再调。
- 路径含中文/空格时命令要加引号。
- 原始仓库说明与 MathJye 逆向对照表见 `references/README_original.md`；书签页由 `bookmarklet.py` 生成，改书签逻辑时改可读 JS 后重跑该脚本，不要手改压缩后的 `javascript:` 链接。
