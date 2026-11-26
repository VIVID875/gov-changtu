# 政务长图复刻 · Gov Infographic Replica

给一张参考长图 + 一段文案，产出一张**同版式、可直接发布**的政务信息长图（一图读懂 / 政策图解）PNG，并附可交付客户自行修改的 HTML 源码。

不是"设计一套新样式"，而是**复刻**：参考图决定版式，文案决定内容，缺的素材回头要。已内置三套实测样式，可直接套用；第四种起先做参数测绘，确认后才渲染。

![B 蓝青卡片](examples/B.jpg)
![G 教育蓝白](examples/G.jpg)
![H 亮蓝白卡](examples/H.jpg)

> 以上三张为模板自带示例，文字与数字均为**虚构示意**，不含任何真实单位、文件或数据。

## 三套内置样式

| 代号 | 样式 | 画布 | 识别特征 | 参数文档 |
| --- | --- | --- | --- | --- |
| **B** | 蓝青卡片 v2.4 | 1080 | 深蓝渐变底 + 白框套卡 + 大圆序号 + 对角圆角标题条 + 斜椭圆白环 | `references/styles/B-blue-card.md` |
| **G** | 教育蓝白 v3 | 750（可 ×1.44 到 1080） | 亮蓝底 + 白卡浮起 + 圆形缎带分隔 + 编号卡 | `references/styles/G-edu-blue.md` |
| **H** | 亮蓝白卡 v1 | 1080 | 亮蓝单色底 + 浅底白卡 + 薄荷绿胶囊段标题（无序号） | `references/styles/H-blue-white.md` |

## 参考图库（100 张）

`refs/` 里放了 100 张公开发布的政务长图（中国政府网 24 / 教育部 22 / 国家发展改革委 20 / 生态环境部 16 / 应急管理部 14 / 省级媒体 4），用于**版式测绘**：判断新参考图归属哪套样式、反推画布宽度与字号阶梯、核对分区节奏。

> 图片版权归原发布机构，仅作研究学习样本，**不授权商用或二次发布**；MIT 不覆盖 `refs/`。详见 `refs/README.md`。

## 工作流（三次停顿，不擅自往下）

```
第 0 步  判样式（对照三套特征，都不像走慢车道测绘）
第 1 步  出文案稿 md        ← 停①：等确认或改
第 2 步  缺口清单（素材/口径/署名） ← 停②：等素材到位
第 2.5步 新样式测绘单        ← 停②.5：等参数确认
第 3 步  首屏样张           ← 停③：等方向确认
第 4 步  全篇出图
第 5 步  双清单验收交付
```

## 目录

```
SKILL.md                        技能主文件：流程、铁律、文件地图
references/spec.md              通则：六段骨架、字号阶梯、五色板、十条硬规则
references/regions.md           17 类区域角色词典（命名唯一来源）
references/content-rules.md     文案字数换算、禁用词、md 模板说明
references/render.md            出图参数、裁高、探针、从参考图反推尺寸
references/pitfalls.md          踩坑总表，按症状索引
references/styles/*.md          三套样式的完整参数与验收清单
templates/B|G|H.html            三套参照实现（复制后改内容，不是空占位）
templates/assets/               模板自带插画占位
scripts/check_text.py           文案体检（字数/段数/行宽）
scripts/new_project.py          建项目骨架
scripts/render.py               全页截图 / 首屏裁切（2 倍图降采样）
scripts/verify_shot.py          像素自查（尺寸/长宽比/色相/安全区）
assets/                         字体说明与安装方法
examples/                       三套样式成品预览（虚构示例）
refs/                           100 张公开政务长图样本（版式测绘用，版权归原机构）
```

## 快速开始

把整个仓库放进技能目录（WorkBuddy / Claude 类技能通用）：

```bash
git clone <this-repo> ~/.workbuddy/skills/gov-changtu
```

然后按对话触发即可（"一图读懂""政策图解""照这张长图做"）。命令行单独用：

```bash
# 建项目骨架（拷模板 + assets）
python scripts/new_project.py ./output/长图_示例政策 --style B

# 文案体检
python scripts/check_text.py 01-文案稿.md

# 出图（2 倍渲染再降采样，字更锐）
python scripts/render.py index.html out.jpg

# 只出首屏样张
python scripts/render.py index.html preview.png --crop 1600

# 成品自查
python scripts/verify_shot.py out.jpg --canvas 1080
```

依赖：Python 3.9+、Pillow、本机 Chrome 或 Edge（headless 截图）。

## 字体

字体不随仓库分发（体积大且需注册表安装）：

| 用途 | 字体 | 说明 |
| --- | --- | --- |
| 正文 / 段标题 | Noto Sans SC（可变字重） | 900 是真 Black，不会触发伪粗体 |
| G 样式主标题 | 优设标题黑 YouSheBiaoTiHei | **font-weight 必须 400**，禁 skewX，字高 0.72em |

自备字体文件后复制到 `%LOCALAPPDATA%\Microsoft\Windows\Fonts\` 并写 HKCU 注册表，详见 `assets/fonts/README.md`。

## 说明与边界

- 仓库内所有示例文字、数字、署名（××市 / ××融媒体中心）均为**虚构示意**，不代表任何真实文件或单位。
- 样式参数来自对公开政务长图的像素级测绘，仅用于版式学习与自有内容制作；套用他人版式对外发布前，请自行确认授权与署名要求。
- `refs/` 内 100 张参考图版权归原发布机构，仅作研究样本；MIT 仅覆盖代码与文档，不覆盖这些图片。
- 插画由需求方提供（2.5D 等距、无文字），本技能不生成插画。

## License

MIT © 2026 VIVID
