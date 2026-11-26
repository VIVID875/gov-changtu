#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""成品自查：尺寸 / 比例 / 主色数 / 安全区 / 色带

用法：
    python verify_shot.py out.png
    python verify_shot.py out.png --canvas 1080 --report check.md
"""
import sys
import argparse
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import numpy as np
from PIL import Image


def hue_families(colors):
    """把主色按色相归族，返回 (家族数, 明细)"""
    fams = []
    out = []
    for cnt, rgb in colors:
        r, g, b = [v / 255 for v in rgb]
        mx, mn = max(r, g, b), min(r, g, b)
        if mx - mn < 0.06:          # 灰阶不参与色相判断
            out.append((cnt, rgb, None))
            continue
        d = mx - mn
        if mx == r:
            hdeg = (60 * ((g - b) / d)) % 360
        elif mx == g:
            hdeg = 60 * ((b - r) / d) + 120
        else:
            hdeg = 60 * ((r - g) / d) + 240
        hit = None
        for f in fams:
            if min(abs(hdeg - f), 360 - abs(hdeg - f)) < 25:
                hit = f
                break
        if hit is None:
            fams.append(hdeg)
            hit = hdeg
        out.append((cnt, rgb, hit))
    return len(fams), out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("png")
    ap.add_argument("--canvas", type=int, default=1080)
    ap.add_argument("--report", default="")
    a = ap.parse_args()

    p = Path(a.png)
    if not p.exists():
        raise SystemExit("文件不存在：" + str(p))

    im = Image.open(p).convert("RGB")
    w, h = im.size
    arr = np.asarray(im).astype(np.int16)
    lines, warns = [], []

    ratio = h / w
    lines.append(f"尺寸        {w} × {h} px")
    lines.append(f"长宽比      {ratio:.2f} : 1")
    if w != a.canvas:
        warns.append(f"画布宽 {w}，与规范画布 {a.canvas} 不一致")
    if ratio < 6:
        warns.append(f"长宽比 {ratio:.1f}:1 偏方，长图建议 ≥6:1")
    if ratio > 15:
        warns.append(f"长宽比 {ratio:.1f}:1 过长，建议加目录或拆图")
    if h > 20000:
        warns.append(f"高度 {h} 超过微信单图上限 20000")

    mb = p.stat().st_size / 1024 / 1024
    lines.append(f"文件大小    {mb:.2f} MB" + ("（超 2 MB）" if mb > 2 else ""))
    if mb > 2:
        warns.append("文件超 2 MB，微信端会二次压缩")

    # 主色
    q = im.quantize(colors=8, method=Image.MEDIANCUT).convert("RGB")
    cols = sorted(q.getcolors(w * h), reverse=True)
    total = w * h
    main = [(c, rgb) for c, rgb in cols if c / total > 0.02]
    fams, detail = hue_families(main)
    lines.append(f"主色家族    {fams} 个" + ("" if fams <= 3 else "（>3，配色发散）"))
    for cnt, rgb, _ in detail:
        lines.append(f"            #{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}  {cnt / total * 100:5.1f}%")
    if fams > 3:
        warns.append(f"主色色相 {fams} 个，规范要求三色封顶（一个浅底 + 一个深主色 + 一个强调）")

    # 安全区：长图的报头/页脚本来就在边缘，只有边缘带被密集内容填满时才提示
    ref_top = np.median(arr[0:6].reshape(-1, 3), axis=0)
    t = int(h * 0.06)
    top_diff = (np.abs(arr[:t] - ref_top).sum(axis=2) > 100).mean()
    ref_bot = np.median(arr[-6:].reshape(-1, 3), axis=0)
    b0 = int(h * 0.95)
    bot_diff = (np.abs(arr[b0:] - ref_bot).sum(axis=2) > 100).mean()
    if top_diff > 0.45:
        warns.append(f"顶部 6% 内容过密（{top_diff * 100:.0f}%），确认无关键信息贴着上边缘")
    if bot_diff > 0.45:
        warns.append(f"底部 5% 内容过密（{bot_diff * 100:.0f}%），确认页脚未被裁切")
    lines.append(f"边缘密度    顶部 {top_diff * 100:.1f}% / 底部 {bot_diff * 100:.1f}%（报头页脚在边缘属正常）")

    # 色带：相邻两行都是近单色，但均色明显跳变
    row_mean = arr.mean(axis=1)
    row_std = arr.std(axis=2).mean(axis=1)
    bands = []
    for y in range(1, h):
        if row_std[y] < 4 and row_std[y - 1] < 4:
            d = float(np.abs(row_mean[y] - row_mean[y - 1]).max())
            if d > 5:
                bands.append((y, d))
    merged = []
    for y, d in bands:
        if merged and y - merged[-1][0] <= 3:
            continue
        merged.append((y, d))
    lines.append(f"色带          {len(merged)} 处横向突变")
    if merged:
        pos = "、".join(f"y={y}(Δ{d:.0f})" for y, d in merged[:5])
        warns.append(f"检测到 {len(merged)} 处横向色带/硬缝：{pos}")
    if not merged:
        lines.append("            无（渐变平滑）")

    print("=" * 56)
    print("成品自查：" + p.name)
    print("=" * 56)
    for x in lines:
        print(x)
    print("-" * 56)
    if warns:
        print(f"需要处理（{len(warns)}）")
        for x in warns:
            print("  ! " + x)
    else:
        print("全部通过。记得再做一次 3 倍缩略图目视终检。")
    print("=" * 56)

    if a.report:
        md = ["# 成品自查", "", f"- 文件：`{p.name}`", ""]
        md += [f"- {x}" for x in lines]
        md += ["", "## 待处理" if warns else "## 结论", ""]
        md += [f"- {x}" for x in warns] or ["全部通过。"]
        Path(a.report).write_text("\n".join(md), encoding="utf-8")
        print("报告：" + a.report)

    return 1 if warns else 0


if __name__ == "__main__":
    sys.exit(main())
