---
name: social-header
description: Build fixed-size social header images (WeChat official account covers, LinkedIn page header, avatar) from a single HTML file and export them to exact-pixel PNGs with Playwright. Use when the user asks for a WeChat cover, LinkedIn banner, or a set of platform header images.
---

# Social Header Skill

> 公开分享版。这是我小红书「AI 观察日记」那一期文章配套的通用化 skill，从一次真实的品牌物料项目里抽出来，去掉了具体品牌信息。
> 原项目的定制版本另存，本文件不与之共享任何路径或品牌常量。

做各平台的固定尺寸头图：公众号封面、LinkedIn header、头像。跟 `poster-carousel` 是一套方法，区别是这里每个尺寸都是单张、且平台对尺寸的容错为零。

## 什么时候用

用户要公众号封面、LinkedIn banner、社媒头图、头像。要多页翻阅的内容图用 `poster-carousel`。

## 尺寸表

| target | 尺寸 | 用途 |
|---|---|---|
| `wechat-900` | 900 × 383 | 公众号首条封面 |
| `wechat-1283` | 1283 × 383 | 公众号首条封面（大图版） |
| `wechat-200` | 200 × 200 | 公众号次条缩略图 / 头像 |
| `linkedin-header` | 600 × 322 | LinkedIn 页面 header |

尺寸必须精确。平台会按这个比例硬裁，差几个像素就会切掉字。

## 核心原则

1. **一个 HTML 装全部尺寸。** 每个尺寸一个 `<main data-target="...">`，共用同一套 CSS 变量。改品牌色只改一处。
2. **每个尺寸单独排版，不要缩放同一个设计。** 900×383 是宽扁的，200×200 是正方形，同一套版式塞进去必然出事。200×200 通常只放 logo 或两三个字。
3. **安全区。** 公众号封面在列表里会被裁成方形预览，关键信息放中间；LinkedIn header 左下角会被头像盖住，那块别放字。
4. **文字不压 logo。**

## SOP

### 1. 读配置

```json
{
  "brand": {
    "name": "Your Brand",
    "colors": {
      "bg": "#F5F2EC",
      "ink": "#1F1B16",
      "accent": "#2E5D3C",
      "accentSoft": "#A9D2AF"
    },
    "fonts": {
      "display": "Noto Serif SC, serif",
      "body": "Noto Sans SC, sans-serif"
    },
    "logo": "./assets/logo.svg"
  },
  "targets": {
    "wechat-900":      { "width": 900,  "height": 383 },
    "wechat-1283":     { "width": 1283, "height": 383 },
    "wechat-200":      { "width": 200,  "height": 200 },
    "linkedin-header": { "width": 600,  "height": 322 }
  },
  "paths": { "assetsDir": "./assets", "outDir": "./output" }
}
```

### 2. 写 HTML

```html
<main data-target="wechat-900">…</main>
<main data-target="wechat-1283">…</main>
<main data-target="wechat-200">…</main>
<main data-target="linkedin-header">…</main>
```

```css
main {
  position: relative;
  overflow: hidden;
  display: block;
  margin: 0 auto 40px;
}
main[data-target="wechat-900"]  { width: 900px;  height: 383px; }
main[data-target="wechat-1283"] { width: 1283px; height: 383px; }
main[data-target="wechat-200"]  { width: 200px;  height: 200px; }
main[data-target="linkedin-header"] { width: 600px; height: 322px; }
```

### 3. 先做一个尺寸给用户看

不要一次做四个。先做最主要的那个（通常是 `wechat-900`），确认方向再铺开。用户看到实物之后提的意见，往往会改掉整套的排版逻辑。

### 4. 导出

```bash
python scripts/export_headers.py --config header.config.json --target all
python scripts/export_headers.py --config header.config.json --target wechat-900
python scripts/export_headers.py --config header.config.json --target all --overwrite
```

`--target` 接受配置里的任一 key、`wechat-all`（全部 wechat 开头的）、或 `all`。

默认拒绝覆盖已有文件。

### 5. 校验

导出后逐个确认：

- [ ] 每个 PNG 的像素尺寸精确等于配置值
- [ ] 公众号封面中间方形区域内包含全部关键信息
- [ ] LinkedIn header 左下角没有关键内容（会被头像盖住）
- [ ] 200×200 里的字在实际显示尺寸下还能看清
- [ ] logo 没有拉伸变形
- [ ] 无浏览器边框、滚动条、白边

### 6. 收尾

把最终采用的版本、素材路径、色号写回项目文档。

## 注意点

- 截 `main` 节点，不是截浏览器窗口。
- `device_scale_factor` 用 1，不用 2。这些尺寸是平台规定的绝对像素，2× 会被平台再压一次反而糊。如果要高清版另存一份带 `@2x` 后缀的，不要覆盖标准版。
- 等 `document.fonts.ready` 再截。
- 200×200 里字号不要小于 28px。

## 参考

- `scripts/export_headers.py`
- `header.config.example.json`
