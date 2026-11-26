#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""长图渲染：headless Chrome 全页截图 + 2 倍降采样

用法：
    python render.py index.html out.png
    python render.py index.html out.png --scale 2
    python render.py index.html out.png --height 9000

页面无需改动：脚本会自动注入「自报高度」探针（写进 title），
渲染完删除临时文件，不改动源 HTML。
"""
import os
import re
import sys
import shutil
import tempfile
import subprocess
import argparse
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]

PROBE = (
    "<script>setTimeout(function(){document.title="
    "'H'+document.documentElement.scrollHeight+'W'+document.body.offsetWidth;},0);</script>"
)

MAX_H = 20000


def find_chrome():
    for p in CHROME_CANDIDATES:
        if os.path.exists(p):
            return p
    raise SystemExit("未找到 Chrome / Edge，请安装或用 --chrome 指定路径")


def run_common(chrome, profile):
    return [
        chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars",
        "--no-first-run", "--no-default-browser-check",
        "--allow-file-access-from-files",
        "--user-data-dir=" + profile,
    ]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html")
    ap.add_argument("out")
    ap.add_argument("--scale", default="2", help="设备像素比，2 出图更锐")
    ap.add_argument("--width", type=int, default=0, help="目标宽度，0 表示按页面自动")
    ap.add_argument("--height", type=int, default=0, help="手动指定页面高度")
    ap.add_argument("--crop", type=int, default=0,
                    help="只保留顶部 N px（出首屏样张用，建议 1600）")
    ap.add_argument("--chrome", default="")
    ap.add_argument("--keep", action="store_true", help="保留临时文件")
    a = ap.parse_args()

    src = Path(a.html).resolve()
    if not src.exists():
        raise SystemExit("HTML 不存在：" + str(src))
    out = Path(a.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)

    chrome = a.chrome or find_chrome()
    tmpdir = Path(tempfile.mkdtemp(prefix="ct_"))
    profile = str(tmpdir / "profile")
    os.makedirs(profile, exist_ok=True)

    # 在同目录生成带探针的临时副本（保证相对资源仍可加载）
    probe_html = src.with_name("_render_" + src.name)
    html_text = src.read_text(encoding="utf-8", errors="ignore")
    if "</body>" in html_text:
        html_text = html_text.replace("</body>", PROBE + "\n</body>", 1)
    else:
        html_text += PROBE
    probe_html.write_text(html_text, encoding="utf-8")

    url = "file:///" + str(probe_html).replace("\\", "/")
    common = run_common(chrome, profile) + ["--force-device-scale-factor=" + a.scale]

    try:
        if a.height:
            h = a.height
            w = a.width or 1080
            print(f"使用指定高度：{h}")
        else:
            r = subprocess.run(
                common + ["--window-size=1080,1400", "--virtual-time-budget=6000",
                          "--dump-dom", url],
                capture_output=True, text=True, encoding="utf-8", errors="ignore")
            m = re.search(r"<title>H(\d+)(?:W(\d+))?</title>", r.stdout)
            if not m:
                tail = re.sub(r"\s+", " ", r.stdout[-600:])
                raise SystemExit("未取到页面高度，可能页面报错。DOM 尾部：\n" + tail)
            h = int(m.group(1))
            w = int(m.group(2)) if m.group(2) else 1080
            print(f"页面高度 {h} px，画布宽 {w} px")

        if h > MAX_H:
            print(f"[警告] 高度 {h} 超过 {MAX_H}，微信会压缩严重，建议拆图或减少段数")

        shot = tmpdir / "shot.png"
        if shot.exists():
            shot.unlink()
        subprocess.run(
            common + [f"--window-size={w},{h}", "--virtual-time-budget=6000",
                      "--screenshot=" + str(shot).replace("\\", "/"), url],
            capture_output=True, text=True)

        if not shot.exists():
            raise SystemExit("截图失败，检查 Chrome 输出路径与页面是否有 JS 报错")

        from PIL import Image
        im = Image.open(shot)
        raw = im.size
        target_w = a.width or w
        if im.width != target_w:
            im = im.resize((target_w, int(im.height * target_w / im.width)), Image.LANCZOS)
        im = im.convert("RGB")
        if a.crop and a.crop < im.height:
            im = im.crop((0, 0, im.width, a.crop))
            print(f"首屏裁切：保留顶部 {a.crop} px")
        if out.suffix.lower() in (".jpg", ".jpeg"):
            im.save(out, quality=90, optimize=True, progressive=True)
        else:
            im.save(out, optimize=True)

        size_mb = out.stat().st_size / 1024 / 1024
        print(f"原始截图 {raw}  →  输出 {im.size}  {size_mb:.2f} MB")
        if size_mb > 2:
            if out.suffix.lower() == ".png":
                print("[建议] 换 .jpg 输出（quality 90），长图体积通常降到 1MB 以内且肉眼无差")
            else:
                print("[建议] 体积仍超 2 MB，降低 quality 到 85 或减少段数")
        print("输出：" + str(out))
    finally:
        if not a.keep:
            try:
                probe_html.unlink()
            except OSError:
                pass
            shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == "__main__":
    main()
