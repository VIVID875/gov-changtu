#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""文案体检：字数预算 / 行长 / 禁用词 / 画幅建议

用法：
    python check_text.py 01-文案稿.md
    python check_text.py 01-文案稿.md --strict

退出码：0 通过（可能有建议项）；1 有必须修改项。
"""
import re
import sys
import argparse
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

MARK_RE = re.compile(r"[（(]\s*\d*\s*/\s*\d+\s*[）)]")   # 去掉（68/90）
SEC_RE = re.compile(r"^##\s*(?:(\d+)\s*[、.．]?\s*)?(.+?)\s*$")
ROW_RE = re.compile(r"^\s*[-*]\s+(.+)$")

BANNED = {
    "高度重视": "删掉，直接写做了什么",
    "狠抓落实": "删掉，写具体动作",
    "进一步加强": "删掉或换成时间节点",
    "切实": "换成结果数字",
    "扎实": "换成结果数字",
    "有力": "换成结果数字",
    "有效": "换成结果数字",
    "全面": "换覆盖范围或时间节点",
    "全力": "换具体动作",
    "持续": "换时间节点",
    "不断": "换时间节点",
    "赋能": "换具体动作",
    "抓手": "换具体动作",
    "闭环": "换具体动作",
    "打通最后一公里": "换具体动作",
    "大幅提升": "给百分比",
    "显著改善": "给百分比或对照值",
}

LIMITS = {
    "title": (1, 12, "主标题"),
    "subtitle": (1, 20, "副标题"),
    "lead": (1, 34, "导语"),
    "sectionTitle": (8, 14, "板块标题"),
    "row": (25, 90, "条目"),
    "closing": (1, 40, "结语"),
}

RATIO_BY_SECTIONS = [(5, "7:1"), (7, "10:1 ~ 12:1"), (9, "15:1"), (99, "20:1（建议加目录）")]

# 命中这些搭配时不算禁用词（如「有效期」不是空转表述）
SAFE_PHRASES = {
    "有效": ["有效期", "有效性", "有效证件", "有效身份", "长期有效"],
    "全面": ["全面深化改革", "全面从严治党", "全面建设社会主义现代化"],
    "持续": ["可持续发展"],
}


def count_banned(text: str, word: str) -> int:
    t = text
    for s in SAFE_PHRASES.get(word, []):
        t = t.replace(s, "")
    return t.count(word)


def clean(s: str) -> str:
    return MARK_RE.sub("", s).strip()


def cn_len(s: str) -> int:
    """中文字符按 1 计，ASCII 连续串按 0.5 计（近似视觉宽度）"""
    s = clean(s)
    width = 0.0
    buf = 0
    for ch in s:
        if ord(ch) < 128:
            buf += 1
        else:
            if buf:
                width += max(1, buf * 0.5)
                buf = 0
            width += 1
    if buf:
        width += max(1, buf * 0.5)
    return int(round(width))


def parse(md: str):
    data = {"title": "", "badge": "", "subtitle": "", "lead": "",
            "sections": [], "closing": "", "footer": []}
    lines = md.splitlines()
    cur = None

    def flush(c):
        if not c:
            return
        if c["type"] == "lead":
            data["lead"] += c["text"]
        elif c["type"] == "closing":
            data["closing"] += c["text"]

    for raw in lines:
        line = raw.rstrip()
        if not line.strip():
            continue
        if line.startswith("# ") and not data["title"]:
            data["title"] = clean(line[2:])
            continue
        m = re.match(r"^>\s*栏目标签[：:]\s*(.+)$", line.strip())
        if m:
            data["badge"] = clean(m.group(1))
            continue
        m = re.match(r"^>\s*副标题[：:]\s*(.+)$", line.strip())
        if m:
            data["subtitle"] = clean(m.group(1))
            continue
        if line.startswith("<!--") or line.startswith("-->"):
            continue
        if line.startswith("## "):
            flush(cur)
            m = SEC_RE.match(line)
            idx, name = (m.group(1) or "").strip(), m.group(2).strip()
            if name.startswith("导语"):
                cur = {"type": "lead", "text": ""}
            elif name.startswith("落款") or name.startswith("结尾"):
                cur = {"type": "footer"}
            elif "结语" in name:
                cur = {"type": "closing", "text": ""}
            else:
                cur = {"type": "section", "index": idx, "title": clean(name), "rows": []}
                data["sections"].append(cur)
            continue
        if cur is None:
            continue
        if cur["type"] == "lead":
            if not line.startswith(">") and not line.startswith("<!--"):
                cur["text"] += line.strip()
        elif cur["type"] == "closing":
            cur["text"] += line.strip()
        elif cur["type"] == "section":
            m = ROW_RE.match(line)
            if m:
                cur["rows"].append(clean(m.group(1)))
        elif cur["type"] == "footer":
            if line.startswith("监制") or "制图" in line or "来源" in line:
                data["footer"].append(line.strip())
    flush(cur)
    return data


def check(md: str, strict=False):
    d = parse(md)
    fails, warns = [], []

    def chk(kind, text, label=None):
        lo, hi, name = LIMITS[kind]
        n = cn_len(text)
        label = label or name
        if n == 0:
            fails.append(f"{label} 缺失")
        elif n > hi:
            fails.append(f"{label} {n} 字，上限 {hi}：{text[:20]}…")
        elif n < lo:
            warns.append(f"{label} {n} 字，偏短（建议 {lo}–{hi}）")

    if d["title"]:
        chk("title", d["title"])
    else:
        fails.append("未找到主标题（首行需为 `# 标题`）")
    if d["subtitle"]:
        chk("subtitle", d["subtitle"])
    if d["lead"]:
        chk("lead", d["lead"], "导语")
    else:
        fails.append("导语为空")

    if not d["sections"]:
        fails.append("没有任何板块（需 `## 01 标题`）")

    for s in d["sections"]:
        t = s["title"]
        n = cn_len(t)
        if n > 14:
            fails.append(f"板块标题 {n} 字，上限 14：{t}")
        elif n < 8:
            warns.append(f"板块标题 {n} 字，建议 8–14：{t}")
        if not s["rows"]:
            warns.append(f"板块「{t}」没有条目")
        for r in s["rows"]:
            rn = cn_len(r)
            head = r[:18] + ("…" if len(r) > 18 else "")
            if rn > 90:
                fails.append(f"条目 {rn} 字，上限 90：{head}")
            elif rn < LIMITS["row"][0]:
                warns.append(f"条目 {rn} 字，偏短（建议 {LIMITS['row'][0]}–90）：{head}")
            if rn and "对照" not in r and not re.search(r"[%％]|同比|占比|较上年|增长|下降|万|亿", r):
                pass  # 数据对照由人工核，不在此硬判

    # 超长无标点片段
    body = d["lead"] + "".join("".join(s["rows"]) for s in d["sections"])
    for seg in re.split(r"[，。；：、！？,.;:!?\n]", body):
        if cn_len(seg) > 26:
            warns.append(f"单句 {cn_len(seg)} 字无停顿，建议断句：{seg[:20]}…")

    # 禁用词
    hit = {}
    all_text = md
    for w, tip in BANNED.items():
        c = count_banned(all_text, w)
        if c:
            hit[w] = (c, tip)
    for w, (c, tip) in hit.items():
        warns.append(f"禁用词「{w}」×{c} → {tip}")

    # 编号一致性
    idxs = [s.get("index") for s in d["sections"] if s.get("index")]
    if idxs:
        styles = {"pad": all(len(i) == 2 for i in idxs),
                  "bare": all(len(i) == 1 for i in idxs)}
        if not (styles["pad"] or styles["bare"]):
            fails.append(f"板块编号格式不统一：{idxs}")
        if styles["pad"]:
            expect = [f"{i:02d}" for i in range(1, len(idxs) + 1)]
            if idxs != expect:
                warns.append(f"编号不连续：{idxs}，应为 {expect}")

    n_sec = len(d["sections"])
    ratio = next(r for n, r in RATIO_BY_SECTIONS if n_sec <= n)
    est_h = int(1080 * float(ratio.split(":")[0].split(" ")[0]))
    return d, fails, warns, ratio, est_h


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("md")
    ap.add_argument("--strict", action="store_true", help="把建议项也当失败")
    a = ap.parse_args()
    p = Path(a.md)
    if not p.exists():
        print(f"文件不存在：{p}")
        return 2
    d, fails, warns, ratio, est_h = check(p.read_text(encoding="utf-8"), a.strict)

    print("=" * 56)
    print(f"文案体检：{p.name}")
    print("=" * 56)
    print(f"主标题      {d['title']}（{cn_len(d['title'])} 字）")
    print(f"板块数      {len(d['sections'])}  → 建议画幅 {ratio}")
    print(f"预计高度    ≈ {est_h} px（1080 宽）")
    print(f"条目总数    {sum(len(s['rows']) for s in d['sections'])}")
    print("-" * 56)
    if fails:
        print(f"必须修改（{len(fails)}）")
        for x in fails:
            print("  ✗ " + x)
    if warns:
        print(f"建议调整（{len(warns)}）")
        for x in warns:
            print("  ! " + x)
    if not fails and not warns:
        print("全部通过，可以直接发客户。")
    elif not fails:
        print("无硬性问题，建议项可酌情取舍。")
    print("=" * 56)
    return 1 if (fails or (a.strict and warns)) else 0


if __name__ == "__main__":
    sys.exit(main())
