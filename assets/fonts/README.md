# 字体清单

字体文件不随技能分发（体积大且需注册表安装），按需从下列位置取。

| 字体 | 用途 | 本机来源 | 安装位置 |
| --- | --- | --- | --- |
| Noto Sans SC 可变字体 | B/G/H 全部正文与标题 | 系统字体目录（Windows 一般已自带） | 无需安装 |
| YouSheBiaoTiHei 优设标题黑 | G 样式主标题 | 自备字体文件（本技能不随包分发） | `%LOCALAPPDATA%\Microsoft\Windows\Fonts\` + 写 HKCU 注册表 |

## 安装优设标题黑（缺字体时直接做，不用问）

```bash
cp "<你的字体目录>/YouSheBiaoTiHei.ttf" "$LOCALAPPDATA/Microsoft/Windows/Fonts/"
```

注册表项：

```
HKCU\Software\Microsoft\Windows NT\CurrentVersion\Fonts
  YouSheBiaoTiHei (TrueType) = C:\Users\<user>\AppData\Local\Microsoft\Windows\Fonts\YouSheBiaoTiHei.ttf
```

## 三条硬约束

1. **优设标题黑只有 Regular 一个字重，`font-weight` 必须写 400。** 写 900 会触发浏览器合成伪粗体，笔画糊、边缘出毛刺。
2. **不要再加 `skewX`**，字形自带 8° 右倾。
3. **字号按字高换算**：字高 0.72em、单字宽 0.91em。要视觉字高 96px → `font-size:133px`。沿用旧字号会整体缩小约 25%。

## 缺字体时的表现

技能侧的字体检测用 canvas 测宽差，探测串**必须用拉丁字符**（`mmmmmmmmmmlliWwQ@0123`）——汉字在中文字体里恒为 1em，用中文串会让所有字体都被判成缺失。
