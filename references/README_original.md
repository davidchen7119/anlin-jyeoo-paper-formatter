# 菁优网组卷格式化工具 (jyeoomake)

将菁优网 (jyeoo.com) 组卷页面的 HTML 片段转换为可直接打印的干净试卷。组完就能用，无需付费。

## 两种使用方式

### 方式一：Bookmarklet（推荐）

**无需 Python，无需复制 HTML，点击即用。** 数学公式由浏览器已渲染完成，零风险。

```
1. 用浏览器打开 bookmarklet.html
2. 把蓝色按钮"菁优组卷净化"拖到书签栏
3. 以后在菁优网组卷页面点一下书签 → 新窗口打开干净试卷 → 打印
```

### 方式二：Python 脚本（离线/批量）

需要手动提取 HTML，适合离线使用或批量处理。

```
1. 浏览器打开菁优网组卷页面
2. F12 开发者工具 → 选中试题核心区域 → Copy outerHTML
3. 粘贴保存为 core.html（放在本项目目录下）
4. 运行: python formatpaper.py
5. 输出: {试卷标题}.html（用浏览器打开即可打印）
```

## 两种方式对比

| | Python 脚本 | Bookmarklet |
|---|---|---|
| 公式渲染 | 需逆向 JS，用 CSS 重实现 | 不需要，页面已渲染 |
| 操作方式 | 复制 HTML → 运行脚本 | 点击书签即可 |
| 安装 | pip install | 拖到书签栏 |
| 离线使用 | 可以 | 不行 |
| 批量处理 | 可脚本化 | 不方便 |
| 维护成本 | 高（JS 更新要跟着改） | 低（只提取 DOM） |

## 文件说明

| 文件 | 说明 |
|------|------|
| `bookmarklet.html` | Bookmarklet 安装页面，拖拽蓝色按钮到书签栏即可使用 |
| `bookmarklet.py` | 构建脚本，生成 bookmarklet.html（将可读 JS 压缩为 javascript: URL） |
| `formatpaper.py` | Python 离线处理脚本，读取 core.html 并输出干净试卷 |
| `core.html` | 输入：从菁优网用开发者工具提取的核心 DOM 片段 |
| `jye-root-3.01.css` | 菁优网样式表本地修改版（原版从 CDN 加载，此版改为本地引用） |
| `2026年06月20日金金哥的小学数学组卷.html` | 输出样例 |

### bookmarklet.py 的作用

`bookmarklet.html` 中的书签链接是一个 `javascript:xxx` 格式的 URL，里面的 JS 代码是压缩后的单行字符串，直接手写极易出错。`bookmarklet.py` 的作用是：

1. 用可读格式编写 JS 逻辑
2. 自动压缩为单行 `javascript:` URL
3. 自动嵌入 HTML 安装页面

**修改 Bookmarklet 逻辑时，改 `bookmarklet.py` 中的可读代码，然后运行 `python bookmarklet.py` 重新生成 HTML。** 不要直接编辑压缩后的 `javascript:` URL。

## Bookmarklet 工作原理

```
菁优网组卷页面（JS已执行，公式已渲染）
    │
    ├── 1. querySelector('div.fleft > div.fleft.bg-fff.pt15') 定位核心DOM
    ├── 2. cloneNode(true) 克隆核心内容（不影响原页面）
    ├── 3. 删除克隆内容中的交互元素（fieldtip/答案按钮等）
    ├── 4. 移除 label.s.sh 答案高亮
    ├── 5. 收集原页面所有 CSS 链接和内联样式
    └── 6. 新窗口写入：核心内容 + 样式 → 自动打印
```

核心选择器 `div.fleft > div.fleft.bg-fff.pt15` 对应 DOM 结构：

```
div.fleft (915px宽, 包含标题+试题)
  └── div.fleft.bg-fff.pt15 (915px宽, 包含标签页+试题列表)
```

## Python 脚本处理流程

```
core.html ──→ formatpaper.py ──→ {试卷标题}.html
                  │
                  ├── 1. 读取并解析 HTML
                  ├── 2. 提取试卷标题（用于输出文件名）
                  ├── 3. 删除交互元素（fieldtip/标签页/分析区/答案按钮）
                  ├── 4. 清除答案高亮（移除正确答案的 sh 类标记）
                  ├── 5. 转换 MathJye 数学公式为纯 CSS 布局（不依赖 JS）
                  ├── 6. 清理冗余属性（onclick 等）
                  └── 7. 包裹完整 HTML 骨架 + 输出
```

## 删除的 DOM 元素清单

以下元素在格式化时会被移除（打印试卷不需要）：

| 元素 | 说明 |
|------|------|
| `div.fieldtip` | 组卷次数/引用次数/难度系数 |
| `div.fieldtip-left` | 提示信息左侧 |
| `div.fieldtip-right` | 解析/收藏/下载/试题篮按钮 |
| `#isAnswer` | "显示答案"按钮 |
| `div.tab-ctrl` | 试卷内容/试卷分析/知识点讲解 标签页 |
| `#otherDetail` | 试卷分析区（echarts 图表/导出按钮） |
| `label.s.sh` | 正确答案高亮样式 |

***

## MathJye 数学公式渲染技术细节

### 背景

菁优网使用自研的 `MathJye` 数学公式渲染系统，核心 JS 库为 `MLCore.min.new.js`。该系统的工作原理是：

1. 服务端输出 MathML 风格的 DOM 结构（`<div class="MathJye" mathtag="math">`）
2. 页面加载后，`MLCore.min.new.js` 遍历所有 `mathtag="math"` 元素
3. JS 动态计算每个元素的尺寸，设置精确的内联样式（padding-top/height/top 等）
4. 对于根号、矩阵、大括号等复杂结构，JS 动态生成 DOM 并用 CSS transform 缩放

**问题**：脱离菁优网环境（无 JS 执行条件），这些公式全部无法正确渲染。

**Python 脚本的解决方案**：在 Python 端预处理，将 JS 动态样式替换为纯 CSS 布局，使输出 HTML 不依赖任何 JS。

**Bookmarklet 的解决方案**：直接在浏览器中操作，公式已被 JS 渲染完毕，克隆到新窗口即可，无需任何逆向。

### MathJye 数学结构与 CSS 类名对照表

以下对照表来自对 `MLCore.min.new.js` 源码的逆向分析（仅 Python 脚本需要，Bookmarklet 不需要）：

#### 分数（mfrac）

| 类名 | 含义 | 纯 CSS 实现 |
|------|------|-------------|
| `mfrac` | 分数容器 | `display:inline-block; vertical-align:middle; text-align:center;` |
| `fracZi` | 分子（"子"=分子） | `display:block; padding:0 2px; text-align:center;` |
| `fracLine` | 分数线 | `display:block; border-top:1px solid #000; margin:1px 0;` |
| `fracMu` | 分母（"母"=分母） | `display:block; padding:0 2px; text-align:center;` |
| `mnormal` | 分数线内占位空 div | 删除（由 border-top 替代） |

#### 根号（msqrt / mroot）

| 类名/属性 | 含义 | JS 行为 | 纯 CSS 实现 |
|-----------|------|---------|-------------|
| `msqrt` | 平方根容器 | JS 用 `transform:scale(1,y)` 缩放根号符号 | `display:inline-block; position:relative; padding-left:10px;` |
| `div.sqrt` | 根号符号 √ | JS 动态生成并缩放 | `position:absolute; left:0;` |
| `mroot` | n 次方根容器 | 类似 msqrt | `display:inline-block; position:relative;` |

JS 源码关键逻辑（`dsSqrt` 函数）：

```javascript
function dsSqrt(node){
    $(node).parent().css({"vertical-align":"top","position":"relative","font-size":"14px"});
    $(node).addClass("sqrt").html("&#X221A");  // √ 符号
    var scale = node.parentNode.offsetHeight / node.offsetHeight;
    node.style.transform = "scale(1," + scale;  // 纵向拉伸根号
}
```

#### 上下标（msup / msub / msubsup）

| mathtag 属性值 | 含义 | JS 行为 | 纯 CSS 实现 |
|---------------|------|---------|-------------|
| `msup_sup` | 上标（如 x²） | JS 计算 `verticalAlign = parentHeight * 3/4` | `vertical-align:super; font-size:0.8em;` |
| `msub_sub` | 下标（如 a₁） | JS 设置 `verticalAlign: -100%` | `vertical-align:sub; font-size:0.8em;` |
| `msubsup_sup` | 上下标中的上标 | JS 计算间距 | `vertical-align:super; font-size:0.8em;` |

JS 源码关键逻辑：

```javascript
function dsup(node){
    var ph = getHeight(node.n.parentNode);
    setStyle(node.n, "verticalAlign", ph * 3/4 + "px");
}
function dsub(node){
    setStyle(node.n, "verticalAlign", "-100%");
}
```

#### 上方/下方标记（mover / munder / munderover）

| 属性/类名 | 含义 | JS 行为 |
|----------|------|---------|
| `muststretch="h"` | 水平拉伸（如弧线 ⌢） | JS 用 `transform:scaleX(ratio)` 拉伸 |
| `muststretch="v"` | 垂直拉伸（如竖线/大括号） | JS 均分高度 |
| `class="arrow"` | 向量箭头 → | JS 生成 `<i></i><span>→</span>` |
| `class="arc"` | 弧线标记 ⌢ | JS 用 scaleX 拉伸 |

#### 矩阵（mtable）

| 类名 | 含义 | 纯 CSS 实现 |
|------|------|-------------|
| `mtable` | 矩阵容器 | `display:inline-table; border-collapse:collapse;` |
| `mtr` | 矩阵行 | `display:table-row;` |
| `mtd` | 矩阵单元格 | `display:table-cell; padding:2px 4px;` |
| `matrix` | 矩阵括号容器 | `display:inline-block;` |
| `matrixtop` | 左/右大括号顶部 ⎛ ⎞ | `display:block; line-height:0.5;` |
| `matrixbtm` | 左/右大括号底部 ⎝ ⎠ | `display:block; line-height:0.5;` |
| `matrixmid` | 左/右大括号中部 ⎜ ⎟ | `display:block; line-height:0.3;` |
| `flipv` | 右括号（垂直翻转） | CSS `transform:scaleY(-1)` |

#### 大括号（brace）

| 类名 | 含义 | Unicode |
|------|------|---------|
| `brace` | 大括号容器 | — |
| `brace1` | 上部 ⎧ | U+23A7 |
| `brace2` | 中间延伸 ⎨ | U+23AA |
| `brace3` | 中间拐点 ⎬ | U+23A8 |
| `brace4` | 下部 ⎭ | U+23A9 |

#### 积分号（int）

| 类名 | 含义 |
|------|------|
| `int` | 积分号 ∫ 容器 |
| `int-sup` | 积分上限 |

#### 通用元素

| 类名 | 含义 | MathML 对应 | 纯 CSS |
|------|------|-------------|--------|
| `mrow` | 行/分组容器 | `<mrow>` | `display:inline;` |
| `mo` | 运算符 (+, -, =, ×, ÷) | `<mo>` | `display:inline; margin:0 2px;` |
| `math-letter` | 数字/字母 | `<mn>`/`<mi>` | `display:inline;` |
| `mi` | 标识符/变量 (x, y, sin) | `<mi>` | `display:inline; font-style:italic;` |
| `mn` | 数字 | `<mn>` | `display:inline;` |
| `mtext` | 数学文本 | `<mtext>` | `display:inline;` |
| `mspace` | 空白间距 | `<mspace>` | `display:inline; width:4px;` |
| `mfenced` | 括号围栏 | `<mfenced>` | `display:inline;` |
| `menclose` | 围框/长除法 | `<menclose>` | `display:inline-block; border:1px solid #000;` |

#### JS 渲染标记属性

| 属性 | 含义 | 处理方式 |
|------|------|---------|
| `ismathjyeloaded="true"` | 标记公式已被 JS 渲染 | 删除 |
| `hassize` | 标记需要尺寸计算的元素 | 删除 |
| `dealflag` | 标记需要布局更新的元素 | 删除 |
| `lazydeal` | 延迟处理标记 | 删除 |
| `muststretch` | 拉伸方向标记 (h/v) | 删除（处理完样式后） |

### 外部依赖

| 资源 | URL | 本地替代 |
|------|-----|---------|
| 全局样式 | `https://img.jyeoo.net/jye-root-3.0.css` | `jye-root-3.01.css`（本地修改版） |
| 数学样式 | `https://img.jyeoo.net/images/formula/style_math.css` | 仍引用远程（含字体定义） |
| 数学字体 | `JyeooHai-*` 系列（woff/ttf/eot） | 由 style_math.css 从 CDN 加载 |
| 公式渲染 JS | `https://img.jyeoo.net/scripts/MLCore.min.new.js` | Python: 不再依赖（已转为纯 CSS）; Bookmarklet: 不需要 |
| jQuery | `https://img.jyeoo.net/scripts/jquery1.7.2.js` | 不再依赖 |
| 试题图片 | `https://img.jyeoo.net/quiz/images/...` | 保持在线引用 |

### 两种 MathJye 渲染模式

**模式 A — 新版（div 嵌套 + 内联样式）**：当前 core.html 使用此模式，MLCore.js 已在浏览器端执行过，DOM 中包含精确的内联样式。

**模式 B — 旧版（table 实现分数）**：2022 年的旧页面使用 `<table>` 实现分数，结构如下：

```html
<span class="MathJye" mathtag="math">
  <table cellpadding="-1" cellspacing="-1">
    <tr><td style="border-bottom:1px solid black">2</td></tr>
    <tr><td>3</td></tr>
  </table>
</span>
```

当前脚本仅处理模式 A。如需兼容旧版，需额外处理 table 分数结构。

***

## 依赖

### Python 脚本

- Python 3.x
- beautifulsoup4
- lxml

```
pip install beautifulsoup4 lxml
```

### Bookmarklet

无依赖，任何现代浏览器均可使用。
