#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""建长图项目骨架

用法：
    python new_project.py ./output/长图_示例政策 --style H --name 示例政策图解
"""
import sys
import shutil
import argparse
import datetime
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

SKILL = Path(__file__).resolve().parent.parent
STYLE_INFO = {
    "B": ("蓝青卡片 v2.4", 1080, "深蓝底 + 白框套卡 + 圆序号"),
    "G": ("教育蓝白 v3", 750, "亮蓝底 + 白卡浮起 + 圆形缎带"),
    "H": ("亮蓝白卡 v1", 1080, "亮蓝单色底 + 浅底白卡 + 薄荷胶囊段标题"),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dest")
    ap.add_argument("--style", default="H", choices=list(STYLE_INFO))
    ap.add_argument("--name", default="")
    a = ap.parse_args()

    dest = Path(a.dest).resolve()
    if dest.exists() and any(dest.iterdir()):
        raise SystemExit(f"目录非空：{dest}")
    (dest / "assets").mkdir(parents=True, exist_ok=True)

    tpl = SKILL / "templates" / f"{a.style}.html"
    shutil.copy2(tpl, dest / "index.html")
    shutil.copy2(SKILL / "templates" / "copydeck.template.md", dest / "01-文案稿.md")
    # 模板自带的报头插画占位，随骨架一起拷过去
    for img in (SKILL / "templates" / "assets").glob("*"):
        shutil.copy2(img, dest / "assets" / img.name)

    name, canvas, feat = STYLE_INFO[a.style]
    today = datetime.date.today().isoformat()
    readme = f"""# {a.name or dest.name}

- 样式：{a.style} · {name}（{feat}）
- 画布：{canvas} px
- 建档：{today}

## 进度

- [ ] 01 文案稿（`01-文案稿.md`）确认 —— 停①
- [ ] 02 缺口清单（插画 / logo / 二维码 / 字体）—— 停②
- [ ] 03 首屏样张确认（新样式必做）
- [ ] 04 全篇出图
- [ ] 05 自查 + 交付

## 命令

```bash
python {SKILL.as_posix()}/scripts/check_text.py 01-文案稿.md
python {SKILL.as_posix()}/scripts/render.py index.html out.png
python {SKILL.as_posix()}/scripts/verify_shot.py out.png --canvas {canvas}
```

## 说明

`index.html` 是从模板复制的**参照实现**，含示例内容。改文案时保留结构与 class，只换文字与插画。
"""
    (dest / "README.md").write_text(readme, encoding="utf-8")

    print(f"项目已建：{dest}")
    print(f"  样式 {a.style} · {name} · 画布 {canvas}")
    print("  01-文案稿.md    先写文案，跑体检，发客户确认")
    print("  index.html      参照实现，改内容不改结构")
    print("  assets/         放插画、logo、二维码")
    print()
    print("下一步：python "
          + (SKILL / "scripts" / "check_text.py").as_posix()
          + " 01-文案稿.md")


if __name__ == "__main__":
    main()
