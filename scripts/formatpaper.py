#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
- 功能: 将菁优网组卷核心HTML片段(core.html)转换为可直接打印的完整试卷HTML
- 核心技术路线: 使用BeautifulSoup解析HTML片段, 删除交互元素, 补充文档骨架与CSS/JS引用, 输出独立可打印页面
- 主要步骤: 1.读取core.html并解析 2.提取试卷标题 3.删除交互元素(fieldtip/tab/分析区等) 4.清理答案高亮 5.包裹完整HTML骨架(含本地CSS和远程JS) 6.输出干净试卷文件
- 输入: core.html(从菁优网组卷页面用开发者工具提取的核心DOM片段)
- 输出: {试卷标题}.html(完整可打印试卷, 同目录下生成)
- 更改: 覆盖同名的输出HTML文件
- 作者: sqlsam@126.com GLM-5.1
- 日期: 2026-06-20
"""

import argparse
import os
import re
from bs4 import BeautifulSoup


class PaperFormatter:
    """菁优网组卷HTML片段格式化器, 将core.html转为可打印的完整试卷页面"""

    # 需要删除的交互元素CSS类名列表
    REMOVE_CLASSES = [
        "fieldtip",          # 组卷次数/引用/难度等提示
        "fieldtip-left",     # 提示左侧
        "fieldtip-right",    # 提示右侧(解析/收藏/下载按钮)
    ]

    # 需要删除的元素ID列表
    REMOVE_IDS = [
        "isAnswer",          # 显示答案按钮
    ]

    # 需要删除的元素CSS类名(标签页/分析区等)
    REMOVE_TAB_CLASSES = [
        "tab-ctrl",          # 试卷内容/试卷分析/知识点讲解 标签页
        "paper-tab-ctrl",
    ]

    def __init__(self, input_file="core.html", output_dir="."):
        """
        初始化格式化器

        Args:
            input_file: 输入的HTML片段文件路径, 默认core.html
            output_dir: 输出文件目录, 默认当前目录
        """
        self.input_file = input_file
        self.output_dir = output_dir
        self.soup = None
        self.title = ""

    def load_and_parse(self):
        """读取core.html并用BeautifulSoup解析, 返回soup对象"""
        with open(self.input_file, encoding="utf-8") as f:
            content = f.read()
        self.soup = BeautifulSoup(content, "lxml")
        print(f"[OK] 已读取并解析: {self.input_file}")
        return self.soup

    def extract_title(self):
        """从HTML片段中提取试卷标题(h1.paper-title), 用于输出文件名"""
        title_tag = self.soup.find("h1", class_="paper-title")
        if title_tag:
            self.title = title_tag.get_text(strip=True)
        else:
            self.title = "试卷"
        print(f"[OK] 试卷标题: {self.title}")
        return self.title

    def remove_interactive_elements(self):
        """删除所有交互元素: fieldtip(组卷信息/操作按钮), 显示答案按钮等"""
        # 删除fieldtip(含组卷次数/引用/难度/解析/收藏/下载/试题篮)
        for el in self.soup.find_all("div", class_=self.REMOVE_CLASSES):
            el.decompose()

        # 删除指定ID的元素
        for eid in self.REMOVE_IDS:
            el = self.soup.find(id=eid)
            if el:
                el.decompose()

        # 删除标签页导航(试卷内容/试卷分析/知识点讲解)
        for cls in self.REMOVE_TAB_CLASSES:
            for el in self.soup.find_all("div", class_=cls):
                el.decompose()

        # 删除试卷分析区(otherDetail) - 含echarts图表/导出按钮
        other_detail = self.soup.find(id="otherDetail")
        if other_detail:
            other_detail.decompose()

        # 删除"显示答案"所在的h2-txt区域中的交互span(保留元信息)
        h2_txt = self.soup.find("div", class_="h2-txt")
        if h2_txt:
            # 只保留非交互的span(收录/总分/难度/浏览/下载)
            for span in h2_txt.find_all("span", class_=True):
                span.decompose()

        print("[OK] 已删除交互元素(fieldtip/标签页/分析区/答案按钮)")

    def clean_answer_highlights(self):
        """清除答案高亮样式: 移除选项上的'sh'类(正确答案标记)"""
        for label in self.soup.find_all("label", class_="s sh"):
            label["class"] = []
        for label in self.soup.find_all("label", class_="sh"):
            label["class"] = []
        print("[OK] 已清除答案高亮")

    def convert_mathjye_all(self):
        """将MathJye所有数学DOM结构转换为纯CSS可渲染布局, 不依赖JS渲染

        根据MLCore.min.new.js源码, MathJye支持以下数学结构:
        - mfrac: 分数(fracZi分子 + fracLine分数线 + fracMu分母)
        - msqrt: 平方根(含sqrt标记, JS用scale缩放根号)
        - mroot: n次方根
        - msup: 上标(如x^2, mathtag="msup_sup")
        - msub: 下标(如a_1, mathtag="msub_sub")
        - msubsup: 上下标(mathtag="msubsup_sup")
        - mover: 上方标记(如向量箭头, muststretch="h")
        - munder: 下方标记
        - munderover: 上下同时标记(如求和号)
        - mtable/mtr/mtd: 矩阵/表格
        - mfenced: 括号围栏(含大括号dsBraceL)
        - mi: 标识符/变量
        - mn: 数字
        - mo: 运算符
        - mtext: 数学文本
        - mspace: 空白间距
        - menclose: 围框/长除法
        - 积分号: dsInt
        """
        # 1. 分数 mfrac
        for mfrac in self.soup.find_all("div", class_="mfrac"):
            mfrac["style"] = "display:inline-block; vertical-align:middle; text-align:center;"
            frac_zi = mfrac.find("div", class_="fracZi")
            frac_line = mfrac.find("div", class_="fracLine")
            frac_mu = mfrac.find("div", class_="fracMu")
            if frac_zi:
                frac_zi["style"] = "display:block; padding:0 2px; text-align:center;"
            if frac_line:
                frac_line["style"] = "display:block; border-top:1px solid #000; margin:1px 0;"
                for mn in frac_line.find_all("div", class_="mnormal"):
                    mn.decompose()
            if frac_mu:
                frac_mu["style"] = "display:block; padding:0 2px; text-align:center;"

        # 2. 平方根 msqrt - JS用scale缩放根号符号, 改为CSS实现
        for msqrt in self.soup.find_all("div", class_="msqrt"):
            msqrt["style"] = "display:inline-block; vertical-align:middle; position:relative; padding-left:8px;"
            # 查找根号符号元素(JS会设class=sqrt)
            sqrt_sign = msqrt.find("div", class_="sqrt")
            if sqrt_sign:
                sqrt_sign["style"] = "position:absolute; left:0; top:0; bottom:0; font-size:inherit; transform-origin:left top;"

        # 3. n次方根 mroot - 类似msqrt但带指数
        for mroot in self.soup.find_all("div", class_="mroot"):
            mroot["style"] = "display:inline-block; vertical-align:middle; position:relative;"

        # 4. 上标 msup - mathtag="msup_sup"的元素
        for el in self.soup.find_all(attrs={"mathtag": "msup_sup"}):
            el["style"] = "display:inline; vertical-align:super; font-size:0.8em; line-height:0;"
        # 旧版: vertical-align:super的span
        for el in self.soup.find_all("span", style=lambda s: s and "vertical-align" in s and "super" in s):
            el["style"] = "vertical-align:super; font-size:0.8em; line-height:0;"

        # 5. 下标 msub - mathtag="msub_sub"的元素
        for el in self.soup.find_all(attrs={"mathtag": "msub_sub"}):
            el["style"] = "display:inline; vertical-align:sub; font-size:0.8em; line-height:0;"

        # 6. 上下标 msubsup
        for el in self.soup.find_all(attrs={"mathtag": "msubsup_sup"}):
            el["style"] = "display:inline; vertical-align:super; font-size:0.8em; line-height:0;"

        # 7. 向量箭头/上方标记 mover - muststretch="h"的元素
        for el in self.soup.find_all(attrs={"muststretch": "h"}):
            el["style"] = "display:inline-block; position:relative;"
        # 箭头标记 class=arrow
        for el in self.soup.find_all(class_="arrow"):
            el["style"] = "position:relative; display:inline-block;"

        # 8. 竖直拉伸 muststretch="v" (如大括号/竖线)
        for el in self.soup.find_all(attrs={"muststretch": "v"}):
            el["style"] = "display:inline-block;"

        # 9. 矩阵 mtable
        for mtable in self.soup.find_all("div", class_="mtable"):
            mtable["style"] = "display:inline-table; vertical-align:middle; border-collapse:collapse;"
        for mtr in self.soup.find_all("div", class_="mtr"):
            mtr["style"] = "display:table-row;"
        for mtd in self.soup.find_all("div", class_="mtd"):
            mtd["style"] = "display:table-cell; padding:2px 4px; text-align:center; vertical-align:middle;"

        # 10. 矩阵括号 class=matrix/matrixtop/matrixbtm/matrixmid
        for el in self.soup.find_all("div", class_="matrix"):
            el["style"] = "display:inline-block; vertical-align:middle;"
        for el in self.soup.find_all("div", class_="matrixtop"):
            el["style"] = "display:block; line-height:0.5;"
        for el in self.soup.find_all("div", class_="matrixbtm"):
            el["style"] = "display:block; line-height:0.5;"
        for el in self.soup.find_all("div", class_="matrixmid"):
            el["style"] = "display:block; line-height:0.3;"

        # 11. 大括号 class=brace/brace1-4
        for el in self.soup.find_all("div", class_="brace"):
            el["style"] = "display:inline-block; vertical-align:middle;"
        for cls_num in ["brace1", "brace2", "brace3", "brace4"]:
            for el in self.soup.find_all("div", class_=cls_num):
                el["style"] = "display:block; line-height:0.5;"

        # 12. 积分号 class=int / int-sup
        for el in self.soup.find_all("div", class_="int"):
            el["style"] = "display:inline-block; font-size:1.5em; vertical-align:middle;"
        for el in self.soup.find_all(class_="int-sup"):
            el["style"] = "vertical-align:super; font-size:0.7em;"

        # 13. 通用: 清理mrow/math-letter/mo的内联样式
        for el in self.soup.find_all("div", class_="mrow"):
            el["style"] = "display:inline;"
        for el in self.soup.find_all("div", class_="math-letter"):
            el["style"] = "display:inline;"
        for el in self.soup.find_all("div", class_="mo"):
            el["style"] = "display:inline; margin:0 2px;"
        for el in self.soup.find_all("div", class_="mi"):
            el["style"] = "display:inline; font-style:italic;"
        for el in self.soup.find_all("div", class_="mn"):
            el["style"] = "display:inline;"
        for el in self.soup.find_all("div", class_="mtext"):
            el["style"] = "display:inline;"
        for el in self.soup.find_all("div", class_="mspace"):
            el["style"] = "display:inline; width:4px;"
        for el in self.soup.find_all("div", class_="mfenced"):
            el["style"] = "display:inline;"

        # 14. 移除ismathjyeloaded标记(已不需要JS渲染)
        for el in self.soup.find_all(attrs={"ismathjyeloaded": True}):
            del el["ismathjyeloaded"]

        # 15. 移除hassize/dealflag等JS渲染标记
        for attr in ["hassize", "dealflag", "lazydeal", "muststretch"]:
            for el in self.soup.find_all(attrs={attr: True}):
                del el[attr]

        print("[OK] 已转换MathJye全部数学结构为纯CSS布局(分数/根号/上下标/矩阵/括号等)")

    def clean_attrs(self):
        """清理冗余属性: 移除onclick等交互属性, 保留结构和样式属性"""
        for tag in self.soup.find_all(True):
            # 移除onclick事件
            if tag.has_attr("onclick"):
                del tag["onclick"]
        print("[OK] 已清理冗余属性")

    def build_full_html(self):
        """
        将处理后的DOM片段包裹为完整HTML文档, 补充骨架/CSS/JS引用

        Returns:
            str: 完整的HTML文档字符串
        """
        # 获取处理后的核心内容
        core_content = self.soup.body.decode_contents() if self.soup.body else str(self.soup)

        # 移除BeautifulSoup自动添加的html/body标签残留
        core_content = re.sub(r"</?html[^>]*>", "", core_content)
        core_content = re.sub(r"</?body[^>]*>", "", core_content)

        full_html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="utf-8" />
    <meta name="renderer" content="webkit" />
    <title>{self.title}</title>
    <link href="jye-root-3.01.css" rel="stylesheet" type="text/css" />
    <link href="https://img.jyeoo.net/images/formula/style_math.css?v=20211028" rel="stylesheet" type="text/css" />
    <style type="text/css">
        body {{ background: #fff; }}
        .fleft {{ float: none; margin: 0 auto; }}
        .bg-fff {{ background: #fff; }}
        .mb15 {{ margin-bottom: 15px; }}
        .pt15 {{ padding-top: 15px; }}
        .paper-title {{ text-align: center; font-size: 22px; font-weight: bold; padding: 15px 0; }}
        .h2-txt {{ text-align: center; color: #999; font-size: 13px; margin-bottom: 10px; }}
        .h2-txt span {{ margin: 0 8px; }}
        .ques-type {{ font-size: 16px; font-weight: bold; margin: 15px 0 10px; padding: 5px 0; border-bottom: 1px solid #eee; }}
        .ques-list {{ list-style: none; padding: 0; }}
        .QUES_LI {{ margin-bottom: 20px; page-break-inside: avoid; }}
        .quesborder {{ border: none; }}
        .pt1 {{ font-size: 14px; line-height: 1.8; margin-bottom: 8px; }}
        .pt2 {{ margin-left: 20px; }}
        .selectoption {{ padding: 3px 0; }}
        .selectoption label {{ cursor: default; }}
        .qseq {{ font-weight: bold; }}
        /* MathJye数学公式 - 纯CSS渲染, 不依赖JS */
        .MathJye {{ display: inline; }}
        .MathJye .mrow {{ display: inline; }}
        /* 分数 */
        .MathJye .mfrac {{ display: inline-block; vertical-align: middle; text-align: center; margin: 0 1px; }}
        .MathJye .fracZi {{ display: block; padding: 0 2px; text-align: center; line-height: 1.2; }}
        .MathJye .fracLine {{ display: block; border-top: 1px solid #000; margin: 1px 0; height: 0; }}
        .MathJye .fracMu {{ display: block; padding: 0 2px; text-align: center; line-height: 1.2; }}
        /* 根号 */
        .MathJye .msqrt {{ display: inline-block; vertical-align: middle; position: relative; padding-left: 10px; }}
        .MathJye .msqrt > .sqrt {{ position: absolute; left: 0; top: 0; bottom: 0; font-size: inherit; transform-origin: left top; }}
        .MathJye .mroot {{ display: inline-block; vertical-align: middle; position: relative; }}
        /* 上下标 */
        .MathJye [mathtag="msup_sup"] {{ display: inline; vertical-align: super; font-size: 0.8em; line-height: 0; }}
        .MathJye [mathtag="msub_sub"] {{ display: inline; vertical-align: sub; font-size: 0.8em; line-height: 0; }}
        .MathJye [mathtag="msubsup_sup"] {{ display: inline; vertical-align: super; font-size: 0.8em; line-height: 0; }}
        /* 矩阵 */
        .MathJye .mtable {{ display: inline-table; vertical-align: middle; border-collapse: collapse; }}
        .MathJye .mtr {{ display: table-row; }}
        .MathJye .mtd {{ display: table-cell; padding: 2px 4px; text-align: center; vertical-align: middle; }}
        .MathJye .matrix {{ display: inline-block; vertical-align: middle; }}
        .MathJye .matrixtop, .MathJye .matrixbtm {{ display: block; line-height: 0.5; }}
        .MathJye .matrixmid {{ display: block; line-height: 0.3; }}
        /* 大括号 */
        .MathJye .brace {{ display: inline-block; vertical-align: middle; }}
        .MathJye .brace1, .MathJye .brace2, .MathJye .brace3, .MathJye .brace4 {{ display: block; line-height: 0.5; }}
        /* 积分 */
        .MathJye .int {{ display: inline-block; font-size: 1.5em; vertical-align: middle; }}
        .MathJye .int-sup {{ vertical-align: super; font-size: 0.7em; }}
        /* 通用元素 */
        .MathJye .math-letter {{ display: inline; font-family: 'JyeooHai-letter','JyeooHai-Main-Regular','Times New Roman',serif; }}
        .MathJye .mo {{ display: inline; margin: 0 2px; font-family: 'JyeooHai-Main-Regular','Times New Roman',serif; }}
        .MathJye .mi {{ display: inline; font-style: italic; }}
        .MathJye .mn {{ display: inline; }}
        .MathJye .mtext {{ display: inline; }}
        .MathJye .mspace {{ display: inline; width: 4px; }}
        .MathJye .mfenced {{ display: inline; }}
        .MathJye .menclose {{ display: inline-block; border: 1px solid #000; padding: 2px; }}
        @media print {{
            body {{ background: #fff; }}
            .fleft {{ width: 100% !important; }}
        }}
    </style>
</head>
<body>
{core_content}
</body>
</html>"""
        return full_html

    def save_output(self, html_content):
        """
        将完整HTML保存到文件

        Args:
            html_content: 完整HTML文档字符串

        Returns:
            str: 输出文件路径
        """
        # 文件名中不能含非法字符
        safe_title = re.sub(r'[\\/:*?"<>|]', '_', self.title)
        output_path = os.path.join(self.output_dir, f"{safe_title}.html")

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_content)

        print(f"[OK] 已输出: {output_path}")
        return output_path

    def run(self):
        """
        执行完整的格式化流程

        Returns:
            str: 输出文件路径
        """
        print("=" * 50)
        print("菁优网试卷格式化工具 v2.0")
        print("=" * 50)

        self.load_and_parse()
        self.extract_title()
        self.remove_interactive_elements()
        self.clean_answer_highlights()
        self.convert_mathjye_all()
        self.clean_attrs()

        full_html = self.build_full_html()
        output_path = self.save_output(full_html)

        print("=" * 50)
        print(f"完成! 请用浏览器打开: {output_path}")
        print("=" * 50)
        return output_path


if __name__ == "__main__":
    import argparse
    import shutil

    parser = argparse.ArgumentParser(description="菁优网组卷 HTML 格式化为可打印试卷")
    parser.add_argument("input", nargs="?", default="core.html",
                        help="输入 HTML 文件（core.html 片段或整页 HTML）")
    parser.add_argument("-o", "--output", default=".", help="输出目录，默认当前目录")
    parser.add_argument("--css", default=None,
                        help="本地样式表 jye-root-3.01.css 路径（默认自动探测 assets/ 或脚本同目录）")
    args = parser.parse_args()

    os.makedirs(args.output, exist_ok=True)
    formatter = PaperFormatter(input_file=args.input, output_dir=args.output)
    out_path = formatter.run()

    # 将本地样式表复制到输出目录，保证 <link href="jye-root-3.01.css"> 相对引用可用
    here = os.path.dirname(os.path.abspath(__file__))
    css_candidates = [args.css] if args.css else [
        os.path.join(os.path.dirname(here), "assets", "jye-root-3.01.css"),
        os.path.join(here, "jye-root-3.01.css"),
    ]
    for css in css_candidates:
        if css and os.path.isfile(css):
            dst = os.path.join(args.output, "jye-root-3.01.css")
            if os.path.abspath(css) != os.path.abspath(dst):
                shutil.copyfile(css, dst)
            print(f"[OK] 样式表已就位: {dst}")
            break
    else:
        print("[WARN] 未找到 jye-root-3.01.css，输出 HTML 将缺少本地样式")

    print(f"[OK] 输出完成: {out_path}")
