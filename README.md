# anlin-jyeoo-paper-formatter

菁优网（jyeoo.com）组卷页面 → 可直接打印/导出 PDF 的干净试卷。

去除交互按钮与答案高亮，把 MathJye 数学公式转成纯 CSS 布局，不依赖页面 JS。

## 安装为 WorkBuddy 技能

将本仓库内容放到 `~/.workbuddy/skills/anlin-jyeoo-paper-formatter/`（或用 git clone 到该目录）。

## 用法

1. **一键书签（推荐）**：浏览器打开 `assets/bookmarklet.html`，把蓝色按钮拖到书签栏；在菁优网组卷完成页点一下，弹出干净试卷，Ctrl+P 打印或另存 PDF。
2. **离线脚本**：组卷页 F12 复制试卷核心区域 outerHTML 存为 `core.html`，然后：
   ```bash
   pip install beautifulsoup4 lxml
   python scripts/formatpaper.py core.html -o out
   python scripts/to_pdf.py "out/{试卷标题}.html"
   ```

## 目录结构

- `SKILL.md` — 技能说明与触发词
- `scripts/formatpaper.py` — 清洗 HTML + MathJye 公式转纯 CSS
- `scripts/to_pdf.py` — 调用本机 Edge/Chrome 无头打印 PDF
- `assets/bookmarklet.html` — 一键抓取书签安装页
- `assets/jye-root-3.01.css` — 本地样式表
- `references/README_original.md` — 原仓库说明与公式逆向对照表

## 边界

- 只处理「组卷完成之后」的格式化与导出，不代替登录菁优网、点选题目。
- 输出不含答案（会移除答案高亮）。
- 仅支持新版 div 嵌套 MathJye 公式；公式字体/图片为在线引用，离线会缺图。
