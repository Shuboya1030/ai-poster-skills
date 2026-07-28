# 页面版式模式

每一页都是一个 `.poster`，固定 1080×1350。下面是反复用得上的几种版式。

## 通用底座

```css
.poster {
  width: 1080px;
  height: 1350px;
  position: relative;
  overflow: hidden;
  background: var(--bg);
  color: var(--ink);
  padding: 96px 88px;
  display: flex;
  flex-direction: column;
}
```

`padding` 一旦定下来，全套页面不要再改，这是视觉一致性最容易翻车的地方。

## 1. 封面

字号要 dominant，信息密度要低，accent 色块对比要强。封面上的字不超过 12 个。

```css
.cover { justify-content: center; background: var(--accent); color: #fff; }
.cover h1 { font-size: 130px; line-height: 1.28; font-weight: 900; }
.cover h1 em { font-style: normal; background: var(--accentSoft); color: var(--accent); padding: 0 20px; }
```

标题要正面回答这一套海报讲什么，不要只放一个修饰词。

## 2. 纯文字论点页

整页只有一句话，居中，不加任何装饰。用在最想让人记住的那一页。

```css
.statement { justify-content: center; }
.statement .big { font-size: 76px; line-height: 1.52; font-weight: 700; }
.statement .big span { color: var(--accent); }
```

## 3. 标准正文页

kicker（小字英文标签）→ 大标题 → 正文段落 → 页码。

```css
.kicker { font-family: var(--mono); font-size: 26px; letter-spacing: .14em; text-transform: uppercase; }
h2 { font-size: 70px; line-height: 1.34; margin-bottom: 56px; }
p { font-size: 36px; line-height: 2.08; font-weight: 300; }
```

行高不要低于 1.9，中文密排在手机上很难读。

## 4. 图文页（素材图作为图层）

关键点：素材图**不是** grid 里的一个模块，是绝对定位的图层，允许越出画布。

```css
.hero-cutout {
  position: absolute;
  top: -40px;
  right: -30px;
  width: 420px;
  filter: drop-shadow(0 16px 26px rgba(0, 0, 0, .14));
}
```

人物先抠图去背，边缘留一点透明 padding。

## 5. 证据截图页

放已有成品的截图（before / after 对比最有说服力）。用 `height` 约束而不是 `width: 100%`，源图长宽比不可控。

```css
.shot { height: 700px; width: auto; display: block; margin: 0 auto 36px; border: 2px solid var(--line); }
.caption { font-size: 30px; color: var(--inkMute); }
```

## 6. 列表页

不用 `<ul>` 默认符号，用 `▎` 做 bullet，条目之间给足间距。

```css
li { padding-left: 52px; position: relative; margin-bottom: 34px; font-size: 36px; line-height: 1.92; }
li::before { content: "▎"; position: absolute; left: 0; color: var(--accent); }
li strong { font-weight: 500; color: var(--ink); }
```

一页不超过 3 条，超了就拆页。

## 7. 对照表页

左列判定标签、右列内容，横线分隔。用来展示"符合 / 不符合"这类二分。

```css
.row { display: flex; gap: 28px; padding: 26px 0; border-bottom: 1px solid var(--line); }
.mark { flex: 0 0 168px; font-family: var(--mono); font-size: 26px; }
```

## 8. 引用页

用来放真实对话原文，比转述可信得多。

```css
.quote { border-left: 8px solid var(--accent); padding-left: 40px; font-size: 37px; line-height: 1.92; }
.quote .who { display: block; font-family: var(--mono); font-size: 22px; color: var(--inkMute); margin-top: 22px; }
```

引用前一定要交代上下文，否则读者不知道这句话为什么重要。

## 9. 结尾页

跟封面同色，收口一句话 + CTA。不要写 closing fluff。

## 页码

```css
.pagenum { position: absolute; right: 88px; bottom: 76px; font-family: var(--mono); font-size: 26px; color: var(--inkMute); }
```

封面和结尾页不放页码。
