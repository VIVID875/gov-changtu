# H · 亮蓝白卡 v1

> 识别特征：**亮蓝单色底 + 浅底白卡 + 薄荷绿胶囊段标题（无序号）**
> 参照实现：`templates/H.html`（1080 × 8589 实跑成品）
> 录入来源：原图仅 222×1920 缩略图，文字靠 5–10 倍放大逐块识读，尺寸按白色像素包围盒反推

## 一、它和 B / G 的区别

| | B 蓝青卡片 | G 教育蓝白 | **H 亮蓝白卡** |
| --- | --- | --- | --- |
| 底色 | 深蓝渐变（L 0.27–0.55） | 亮蓝渐变 | **亮蓝单色 #0570F0** |
| 卡片 | 深色外框套白内卡 | 白卡浮起 | **浅底白卡，无外框** |
| 段标题 | 圆序号 + 对角圆角标题条 | 编号卡 + 缎带 | **薄荷绿胶囊，压在卡片顶上，无序号** |
| 报头 | 左对齐轨道 | 居中，金色「十五五」 | **居中 + 白色气泡胶囊 + 浅蓝穹顶** |

## 二、色板

```css
--bg:#0570F0;  --bg-deep:#0463E4;
--mint-1:#EFFDF6; --mint-2:#CDF6E3;      /* 段标题胶囊 */
--card:#FCFEFF;
--ink:#0E53A6;  --ink-2:#0B4A9A;          /* 正文 / 加粗 */
--sec:#0A55C8;                            /* 段标题字 */
--tag:#1367E6; --tag-2:#0B51C4;           /* 子框顶部标签 */
--line:#A9CDF7;                           /* 子框边框 */
--bullet:#4C46C8;                         /* 条目三角 */
```

**只有一个色相家族（蓝 210–220）+ 一个点缀（紫蓝 #4C46C8 做三角）。** 薄荷绿只出现在段标题胶囊，用量约 3%，是全篇唯一的"呼吸点"。

## 三、背景配方（直接复制）

```css
background:
  radial-gradient(900px 620px at 50% 0%, rgba(120,190,255,.30), rgba(120,190,255,0) 72%),
  radial-gradient(1500px 1100px at 45% 100%, rgba(126,196,255,.55), rgba(110,180,255,.22) 46%, rgba(100,175,255,0) 74%),
  linear-gradient(180deg,#0570F0 0%,#0569EC 40%,#0A73F1 68%,#1B84F3 88%,#2C90F5 100%);
```

层序不能改：顶部蓝光在上、底部反光在中、基础线性渐变垫底。底部反光是这张图的识别点——不做就成一块死蓝。

## 四、字号阶梯（1080 绝对值）

| 角色 | 字号 | 字重 | 其他 |
| --- | --- | --- | --- |
| 主标题 `title` | **127** | 900 | 行高 1.14，居中，`text-shadow:0 5px 0 rgba(3,66,170,.30),0 14px 34px rgba(2,52,140,.34)` |
| 栏目标签 `badge` | 33 | 400 | 字距 .30em，白 94%，两侧 104×2 横线 |
| 副标气泡 `subtitle` | 50 | 900 | 白胶囊，字 #0B63E6，padding 6/54/14，下带 20px 三角 |
| 导语 `lead` | 57 | 900 | 行高 1.62，居中，白 |
| 下滑提示 `badge` 变体 | 40 | 700 | 3px 白 72% 边框胶囊，底 rgba 白 10% |
| 段标题 `sectionTitle` | **76** | 900 | 字 #0A55C8，胶囊圆角 999，padding 10/52/16 |
| 条目正文 `row` | 48 | 400 | 行高 1.72，字 #0E53A6，左三角 21px |
| 子框内文 `callout` | 45 / 大字 53 | 400/500 | 居中，字 #12579F |
| 子框标签 | 33 | 700 | 白字，蓝渐变底，圆角 10 |
| 页脚 `footer` | 38 | 700 | 白，字距 .06em |

## 五、版式骨架

```
报头    padding-top 48
  kicker        33
  h1            127 × 1–2 行，margin-top 36
  bubble        白胶囊，margin-top 26
  hero          1080 × 440，margin-top 20
  穹顶          ::after 1700×880，top 742，椭圆径向渐变
导语    margin-top 26，57px，2–3 行
  cue           下滑提示胶囊，margin-top 38
正文    padding 56 40 0
  段间距        104
  段标题        胶囊，margin-left 18，margin-top −24（压住卡片顶）
  卡片          圆角 36，padding 56/54/52
页脚    margin-top 44，padding 96/0/104
```

**关键几何**：段标题胶囊比卡片顶端高出 24px（`margin-top:-24px`），所以胶囊是"骑"在卡片上沿的。这个压盖关系是 H 的识别点，不能改成上下排列。

## 六、组件规格

**薄荷胶囊段标题**
```css
.sechead{
  display:inline-block; margin-left:18px; margin-top:-24px;
  padding:10px 52px 16px; border-radius:999px;
  background:linear-gradient(112deg,#EFFDF6 0%,#E2FBF0 46%,#CDF6E3 100%);
  font-size:76px; font-weight:900; line-height:1.24; color:#0A55C8;
  box-shadow:0 10px 24px rgba(2,52,140,.20), inset 0 3px 0 rgba(255,255,255,.95);
}
```
胶囊底是浅绿、字是深蓝，二者对比约 7:1。**不要把它做成白底蓝字**——白底会和白卡糊成一片。

**白卡**
```css
.card{
  border-radius:36px; padding:56px 54px 52px;
  background:linear-gradient(180deg,#FFFFFF 0%,#F2F8FF 100%);
  box-shadow:0 0 0 4px rgba(255,255,255,.16), 0 24px 48px rgba(3,45,120,.22);
}
```
外圈 4px 白 16% 环 + 蓝投影，是"浮"起来的关键。去掉环就贴死在蓝底上。

**子框（带骑顶标签）**
```css
.box{ border:3.5px solid #A9CDF7; border-radius:20px; background:#fff; padding:38px 32px 28px; }
.box .lab{ position:absolute; left:50%; top:-27px; transform:translateX(-50%);
  background:linear-gradient(180deg,#2C86F6,#1058D2); color:#fff; border-radius:10px; padding:4px 26px 8px; }
```

**报头穹顶**：`.masthead::after` 一个 1700×880 的椭圆，径向渐变从 rgba(176,219,255,.55) 收到 0（74% 处）。**渐隐必须收在报头高度以内**，否则椭圆底缘与报头底边重合会露出横向硬缝。

## 七、约束与踩坑

1. **无序号。** H 不用 01/02/03，靠胶囊段标题本身分节。若要加序号，等于改样式。
2. **插画用内联手写 SVG，不用 AI 生图。** 参考实现里是文件夹 / 写字板 / 白色检测器三个 2.5D 小图标，各带模糊投影；AI 生图做不出这种成组的干净小图标。
3. **导语是白字压在蓝底上，不是卡片。** 想要浅底卡片导语，那是 G 的做法。
4. **该样式没有落地动作条 / 清单行 / 箭头流程。** 内容里有这类信息时，折成 `row` 条目或 `callout` 子框。
5. 底色是单色亮蓝，白字对比 4.6:1 刚过线，**主标题必须 900 且带投影**，否则细笔画会发飘。

## 八、验收清单

- [ ] 底色是亮蓝单色，底部有反光（不是纯平色块）
- [ ] 段标题是薄荷绿胶囊，且压在卡片上沿 24px
- [ ] 全篇无序号
- [ ] 白卡有 4px 白 16% 外环 + 蓝投影
- [ ] 报头穹顶渐隐收在报头内，无横向硬缝
- [ ] 子框有骑顶蓝色标签
- [ ] 正文每行 ≤18 字
- [ ] 页脚有署名，底部 5% 无关键信息

## 九、内容替换

```html
<section class="sec">                      <!-- 一个板块 -->
  <div class="sechead">谁能参保</div>       <!-- 薄荷胶囊段标题，无序号 -->
  <div class="card">                        <!-- 白卡 -->
    <div class="item"><i class="tri"></i><p>条目文字…</p></div>   <!-- 三角条目 -->
    <div class="dash"></div>                                   <!-- 可选：虚线分隔 -->
    <div class="box"><span class="lab">覆盖范围</span><p>子框文字…</p></div>  <!-- 子框 -->
  </div>
</section>
```

- **加一段**：整段复制 `<section class="sec">…</section>`，改 `.sechead` 文字。
- **删一段**：整段删掉，检查上一段底部有没有多出 104px 的段间距（多余就删）。
- **换插画**：替换 `.hero` 里的内联 SVG。没有 SVG 素材时，改成 `<img class="hero-img" src="assets/xxx.png">`，宽 1080、高 440、`object-fit:contain`。
- **加子框**：`<div class="box">` 可连续叠多个，第二个起 `margin-top:40px` 已由 `.boxes .box + .box` 处理。
- **没有序号可改**：这张样式不使用 01/02/03；需要序号说明这不是 H，换 B 或 G。
