# 出图与测量

## 一、页面自报高度（必须做）

长图页在 `</body>` 前加一行，把真实高度写进标题，供 headless 读取：

```html
<script>document.title='H'+document.documentElement.scrollHeight;</script>
```

`scrollHeight` 比 `body.offsetHeight` 准——body 背景会传播到 canvas 铺满视口，用 body 高度会把空白算进去。

## 二、截图三步

```bash
# 1) 取高度
chrome --headless=new --disable-gpu --hide-scrollbars --allow-file-access-from-files \
  --user-data-dir=<独立目录> --force-device-scale-factor=2 \
  --window-size=1080,1400 --virtual-time-budget=4000 --dump-dom "file:///<项目绝对路径>/index.html"

# 2) 按高度整页截图（--screenshot 必须给绝对路径）
chrome ... --window-size=1080,<H> --virtual-time-budget=4000 \
  --screenshot=<项目绝对路径>/_shot.png "file:///<项目绝对路径>/index.html"

# 3) LANCZOS 缩到 1080 宽
```

2 倍图再降采样，字明显更锐——比直接 1 倍截清晰一个档次。`scripts/render.py` 已封装。

### 出图的四个坑

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 报「拒绝访问 (0x5)」 | `--screenshot` 用了相对路径或中文路径 | 一律绝对路径；中文目录换成英文临时目录 |
| 截图高度对但底部一大片空白 | 裁高判据错 | `html{background:#fff}` 让 body 渐变不传播，再扫 x=5 白色行 |
| 改了 CSS 但截图不变 | Chrome 缓存了 file:// 页面 | 每次换 `--user-data-dir`，或在 URL 后加 `?v=时间戳` |
| 截出来是半张 | `--virtual-time-budget` 太短，字体/图片没加载完 | 提到 6000；本地字体优先 `<link>` 外部字体 |

## 三、探针优于目视

要确认字号、位置、溢出，**不要靠看截图**，让页面自己报：

```html
<pre id="RPT" style="display:none"></pre>
<script>
const el=document.querySelector('.title'), cs=getComputedStyle(el), r=el.getBoundingClientRect();
RPT.textContent = `title|${cs.fontSize}|${r.left.toFixed(1)}|${r.top.toFixed(1)}|${r.width.toFixed(1)}`
  + (el.scrollWidth>el.clientWidth ? '|OVERFLOW' : '|ok');
</script>
```

`--dump-dom` 抓出来正则解析。溢出判断用 `scrollWidth - clientWidth`，注意右侧三角装饰会造成 16px 的「假溢出」。

## 四、从参考图反推尺寸

只有一张缩略图时按这个顺序做，别凭眼估：

1. **先放大再读字**：缩略图 5–10 倍 LANCZOS 放大，分段切图逐块识读文字。222×1920 的图也能读出标题。
2. **字号用白色像素包围盒算**：扫一行找出文字墨迹的左右边界，得到「N 字占 X px」。
   - 实测例：标题 7 字占 183px（原图 222 宽）→ 按 1080 换算 ≈ 127px
   - 中文黑体数字字形高 ≈ 0.74×font-size；优设标题黑字高 ≈ 0.72em、单字宽 0.91em
3. **块级尺寸用原图，字号必须用高倍裁切图**。用 `lum>235` 找卡片边界会被 JPEG 糊边骗（实测 43% vs 实际 57%）。
4. **比例反推**：能从 2x 截图量到「条 704×109」，就按 h/w=0.155 换算到目标画布，而不是猜。
5. **形制要逐像素扫**：圆角就扫每行边界的变化位置（左边界 103→144 = 左下圆角 44）；曲线就采样 9 个点解方程（斜椭圆残差为 0 才算拟合对）。
6. 换算系数：`目标宽 / 原图宽`。168→750 是 4.464，222→1080 是 4.865。

## 五、字体确认

```html
<canvas id="c"></canvas>
<script>
// 探测串必须用拉丁字符！汉字在中文字体里恒为 1em，用中文串测所有字体宽度都一样，会全部误判缺失
const t="mmmmmmmmmmlliWwQ@0123";
```

判据：字体不存在时，monospace / serif / sans-serif 三个基准下宽度都等于基准值；存在时至少一个不同。

**先用 `_m.html` 量字形再定字号**：用 200px 渲染目标字符，截图后按墨迹 bbox 算 em 比例，比从小图反推可靠。

## 六、出图后自查

```bash
python scripts/verify_shot.py <out.png> --canvas 1080
```

检查项：实际宽高、长宽比、是否超 20000px、主色数量（>4 个色相报「配色发散」）、顶部 6% 与底部 5% 是否有高对比内容、横向是否出现可疑色带（相邻行均色差突变）。

**缩略图终检**：把成品缩到 3 倍小，看有没有脏块、断线、标签压字。缩略图上才看得出来的问题，读者也会看到。
