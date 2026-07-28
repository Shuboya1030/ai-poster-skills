# 用 AI 做社媒海报的两个 skill

这是我小红书「AI 观察日记」那一期文章配套的开源版本。

原始版本是我给一个具体品牌做全套物料时沉淀下来的，里面写死了那个品牌的颜色、本地绝对路径和活动的内部规则，别人拿去用不了。这里放的是通用化之后的版本：品牌色、文案来源、素材目录全部抽成配置项。

## 两个 skill

**`poster-carousel-skill/`** — 多页翻阅式内容海报，1080×1350。Instagram、LinkedIn、小红书都能用。

**`social-header-skill/`** — 固定尺寸头图。公众号封面三个尺寸（900×383、1283×383、200×200）和 LinkedIn header（600×322）。

## 装法

复制到 Claude Code 的 skills 目录：

```bash
cp -r poster-carousel-skill ~/.claude/skills/poster-carousel
cp -r social-header-skill  ~/.claude/skills/social-header
```

然后在你的项目里放一份配置：

```bash
cp ~/.claude/skills/poster-carousel/poster.config.example.json ./poster.config.json
```

改掉里面的颜色、字体、素材目录和文案来源就能跑。

## 依赖

```bash
pip install playwright pillow
playwright install chromium
```

## 方法论

这两个 skill 背后是同一套流程，五步：

1. 写 success criteria，并且让 AI 复述一遍。复述过程会暴露条目之间的矛盾。
2. 先做 2–3 页 MVP。你在看到实物之前不知道自己在乎什么，criteria 靠 MVP 补全。
3. 用 HTML 固定画布批量生成。不要在拍平的 PNG 上局部修补。
4. Playwright 截节点导出，脚本自动校验，人眼看 contact sheet。
5. 收尾时让 AI 整理这次的资产和记忆，沉淀成下次可复用的东西。

其中第一步和第二步是全部价值所在。跟 AI 协作做有审美要求的东西，真正的工作是把脑子里那个模糊的「好看」拆成机器能判定的标准，拆不出来的部分靠 MVP 去逼。

完整的踩坑过程写在那篇小红书里。

## 一条经验

自动校验全 PASS 不等于视觉合格。validator 只能挡住尺寸错、禁词、语种残留这类硬错误，「这页留白太多」「这两页用了同一张图」它判不出来。每次导出后先打开 contact sheet 扫一遍。
