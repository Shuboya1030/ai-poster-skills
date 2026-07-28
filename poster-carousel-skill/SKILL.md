---
name: poster-carousel
description: Build multi-page 1080x1350 social carousel posters (Instagram / LinkedIn / Xiaohongshu) from HTML fixed canvases, export to PNG with Playwright, and validate automatically. Use when the user asks for a set of content posters, a carousel, or multi-page social images for a campaign.
---

# Poster Carousel Skill

> 公开分享版。这是我小红书「AI 观察日记」那一期文章配套的通用化 skill，从一次真实的品牌物料项目里抽出来，去掉了具体品牌信息。
> 原项目的定制版本另存，本文件不与之共享任何路径或品牌常量。

做一整套多页翻阅式内容海报（1080×1350），用 HTML 固定画布搭版、Playwright 导出 PNG、脚本自动校验。

## 什么时候用

用户要一套内容页海报、carousel、多图长图；平台是 Instagram / LinkedIn / 小红书；页数通常 8–20 页。

单张封面、公众号头图、LinkedIn header 不用这个 skill，用 `social-header` skill。

## 核心原则

1. **不要在拍平的 PNG 上局部修补。** 所有版式都用 HTML + CSS 描述，PNG 只是导出产物。改需求时改的是几行 CSS，其他部分一个像素不动。
2. **画布写死，不用响应式。** 根容器固定 `width: 1080px; height: 1350px; overflow: hidden;`，不依赖浏览器窗口尺寸。
3. **素材图是图层，不是模块。** 人物图先抠出来，用绝对定位压在页面边缘，允许越出画布被裁掉。写成 grid 里的一个 `<img>` 会立刻变成 SaaS 后台卡片。
4. **先 MVP 再批量。** 先做 2–3 页给用户看，根据反馈补 success criteria，再生成剩下的。
5. **不覆盖旧版本。** 每一轮大改另开一个 `-v2` / `-v3` 目录，旧版 HTML 和 PNG 全部保留。混血版本（取 A 版字体 + B 版风格）经常是最终采用的那个。

## SOP

### 0. 读配置

项目根目录放一份 `poster.config.json`，所有品牌相关的东西都在这里，skill 本身不硬编码任何颜色和路径：

```json
{
  "brand": {
    "name": "Your Brand",
    "colors": {
      "bg": "#F5F2EC",
      "card": "#FFFFFF",
      "ink": "#1F1B16",
      "inkSoft": "#4A443C",
      "accent": "#2E5D3C",
      "accentSoft": "#A9D2AF"
    },
    "fonts": {
      "display": "Noto Serif SC, serif",
      "body": "Noto Sans SC, sans-serif",
      "mono": "JetBrains Mono, monospace"
    }
  },
  "canvas": { "width": 1080, "height": 1350 },
  "paths": {
    "copySource": "./copy/source.md",
    "assetsDir": "./assets",
    "outDir": "./output"
  },
  "copyRules": {
    "language": "en",
    "verbatim": true,
    "forbiddenTerms": []
  }
}
```

`copyRules.verbatim` 为 true 时，禁止改写、润色、精简原文；文字放不下要靠拆页面和调字号解决。

### 1. 跟用户确认 success criteria，并复述

写一份 `SUCCESS_CRITERIA.md`，四类，全部落成可勾选条目：

- **尺寸与导出**：每张 PNG 精确等于配置里的画布尺寸；无浏览器边框、滚动条、白边；无缩放模糊。
- **文案**：语言符合 `copyRules.language`；`verbatim` 为 true 时逐字来自 `copySource`；不出现 `forbiddenTerms`；页面上无其他语种正文残留。
- **视觉一致性**：主题色取自配置；同类页面版式一致；logo 和二维码不拉伸变形、不被裁切。
- **可读性**：手机端可读；文字不压在照片和 logo 上；无 overlap。

写完之后**让 AI 复述一遍**，逐条讲怎么满足。复述过程会暴露条目之间的矛盾（最常见的是"原文不许改"和"文字不许溢出"打架），当场补规则。

### 2. MVP：先做 2–3 页

挑最有代表性的：一页纯文字、一页图文、一页列表。导出给用户看。

用户看到实物之后提出的约束，全部补进 `SUCCESS_CRITERIA.md` 再继续。这一步跳过的话，后面十几页都要按错误假设重做。

### 3. 批量生成 HTML

所有页面写在**一个** HTML 文件里，每页一个 `.poster`：

```css
.poster {
  width: 1080px;
  height: 1350px;
  position: relative;
  overflow: hidden;
}
```

版式模式见 `references/page-patterns.md`。

### 4. 导出

```bash
python scripts/export_posters.py --config poster.config.json
python scripts/export_posters.py --config poster.config.json --overwrite
```

默认拒绝覆盖已有 PNG，跟"不覆盖旧版本"配套。

### 5. 校验

```bash
python scripts/validate_posters.py --config poster.config.json
```

产出三样：`render-check.json`（尺寸/文件完整性）、`qa-checklist.md`（人工勾选项）、`contact-sheet.png`（所有页面拼图）。

**先看 contact sheet。** 一眼扫过去哪页留白突兀、哪页字号不一致，比一张张点开快得多。自动校验全 PASS 不等于视觉合格，它只能挡硬错误。

### 6. 收尾：整理资产和记忆

项目结束时，把这次的素材路径、最终采用的版本、新加的 criteria、踩过的坑写回项目自己的文档。下次不用从"我上次是怎么跟你说的来着"开始。

## 输出目录结构

```
output/
  assets/    抠好的素材图
  html/      posters.html
  png/       poster-01.png ... poster-NN.png
  qa/        render-check.json / qa-checklist.md / contact-sheet.png
```

## 注意点

- 截图必须截 `.poster` 节点，不是截浏览器窗口。
- `device_scale_factor=2`，否则手机上看糊。
- 等 `document.fonts.ready` 再截，中文字体加载慢，早截会掉字重。
- 素材图用 `height` 约束而不是 `width: 100%`，源图长宽比不可控。
- 抠图边缘留一点透明 padding，压在深色背景上不会有白边。

## 参考

- `references/page-patterns.md` — 常用页面版式
- `references/validation-checklist.md` — 完整验收清单
- `scripts/export_posters.py`
- `scripts/validate_posters.py`
