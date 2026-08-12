# 彩色邮票旅行海报

[English](README.md) | [简体中文](README.zh-CN.md)

把一张照片变成像素级对齐的旅行海报：整幅画面转为灰白，只有带齿孔的邮票窗口保留原始色彩。

![彩色邮票海报示例](examples/demo-poster.png)

## 示例画廊

以下四张海报都由本 Skill 在本地确定性处理。四个虚构场景专门为本仓库制作，不含重新分发的第三方图库照片。

| 纵向街景 | 横向山地铁路 |
| --- | --- |
| ![虚构城市街道海报](examples/demo-poster.png) | ![虚构山地铁路海报](examples/alpine-landscape-poster.png) |

| 雨夜街巷 | 方形海岸公路 |
| --- | --- |
| ![虚构雨夜街巷海报](examples/rainy-alley-portrait-poster.png) | ![虚构海岸公路海报](examples/coast-square-poster.png) |

这个效果不是重新绘制照片。脚本会复用原图同一坐标的像素，因此彩色邮票与灰白背景严格对齐；整个过程在本地完成，不调用网络服务。

## 功能

- 纵向、横向和方形三种邮票布局
- 灰白背景与彩色窗口像素级对齐
- 米白邮票纸边、规则齿孔及轻柔阴影
- 可选日期、标签、城市名与本地语言标题
- 支持无文字纯画面版本
- 输入 JPG、JPEG、PNG、WEBP，输出 RGB PNG
- 基于 Pillow，本地处理
- 内含 Codex Skill 元数据

## 安装为 Codex Skill

将仓库克隆到 Codex Skills 目录：

```powershell
git clone https://github.com/MickeyWzt/make-color-stamp-poster.git "$HOME/.codex/skills/make-color-stamp-poster"
python -m pip install -r "$HOME/.codex/skills/make-color-stamp-poster/requirements.txt"
```

然后在新的 Codex 任务中调用：

```text
使用 $make-color-stamp-poster 把这张照片制作成旅行海报。
使用纵向邮票，日期 2026.08，城市 CHENGDU，本地标题 成都。
```

## 直接运行脚本

```powershell
python scripts/make_color_stamp_poster.py input.jpg output.png `
  --stamp-mode portrait `
  --stamp-center-x 0.58 --stamp-center-y 0.52 --stamp-width 0.54 `
  --focus-x 0.55 --focus-y 0.50 `
  --date "2026.08" --label "TRAVEL NOTES" `
  --city "TOKYO" --local-title "东京"
```

使用 `--no-text` 可生成无文字版本。运行 `python scripts/make_color_stamp_poster.py --help` 查看全部参数。

## 隐私与图片权利

脚本不上传图片，也不导入网络请求库。你仍需确保自己有权处理和发布输入照片；已有的版权标识默认会保留。

仓库示例场景由 OpenAI 图像生成工具专门为此项目制作，不指向真实地点或可识别人物。仓库没有打包第三方图库照片。第一张示例保留了原始文件，便于复现本地处理过程；为了控制仓库体积，其余画廊项目只保留处理后的成品。

## 许可证

代码和 Skill 说明使用 [MIT License](LICENSE)。
