#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把格式化后的试卷 HTML 用本机 Edge/Chrome 无头打印成 PDF。

用法:
    python to_pdf.py <input.html> [-o output.pdf]

依赖: 本机已安装 Microsoft Edge 或 Google Chrome（无需额外 pip 包）。
注意: 公式字体与题目图片来自 img.jyeoo.net，需要联网才能完整渲染。
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile


def find_browser():
    """返回可用的 Chromium 内核浏览器路径，找不到返回 None。"""
    candidates = [
        os.environ.get("JYEOO_BROWSER"),
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ]
    for c in candidates:
        if c and os.path.isfile(c):
            return c
    for name in ("msedge", "chrome"):
        p = shutil.which(name)
        if p:
            return p
    return None


def html_to_pdf(html_path, pdf_path=None):
    html_path = os.path.abspath(html_path)
    if not os.path.isfile(html_path):
        raise FileNotFoundError(f"找不到 HTML 文件: {html_path}")
    if pdf_path is None:
        pdf_path = os.path.splitext(html_path)[0] + ".pdf"
    pdf_path = os.path.abspath(pdf_path)

    browser = find_browser()
    if not browser:
        raise RuntimeError("未找到 Edge/Chrome，请安装其中一个，或用环境变量 JYEOO_BROWSER 指定浏览器 exe 路径")

    url = "file:///" + html_path.replace("\\", "/")
    profile_dir = tempfile.mkdtemp(prefix="jyeoo_pdf_")
    cmd = [
        browser,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        f"--user-data-dir={profile_dir}",
        "--run-all-compositor-stages-before-draw",
        "--virtual-time-budget=8000",
        "--print-to-pdf-no-header",
        f"--print-to-pdf={pdf_path}",
        url,
    ]
    try:
        subprocess.run(cmd, check=True, timeout=120,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    finally:
        shutil.rmtree(profile_dir, ignore_errors=True)

    if not os.path.isfile(pdf_path) or os.path.getsize(pdf_path) == 0:
        raise RuntimeError(f"PDF 生成失败: {pdf_path}（可能页面过大、超时或被拦截）")
    return pdf_path


def main():
    parser = argparse.ArgumentParser(description="把试卷 HTML 打印成 PDF")
    parser.add_argument("input", help="格式化后的试卷 HTML 文件")
    parser.add_argument("-o", "--output", default=None, help="输出 PDF 路径，默认与 HTML 同名")
    args = parser.parse_args()
    try:
        out = html_to_pdf(args.input, args.output)
    except Exception as e:
        print(f"[ERROR] {e}", file=sys.stderr)
        sys.exit(1)
    print(f"[OK] PDF 已生成: {out} ({os.path.getsize(out)} bytes)")


if __name__ == "__main__":
    main()
