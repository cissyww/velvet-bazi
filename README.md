# Velvet BaZi · 八字解读

**不算命，帮你选路。** 读懂自己的季节，选最省力的那条路。

*Not fortune-telling. Know your season, take the easier path.*

一个说人话的八字 skill，给 Claude（claude.ai、Claude Code）使用。由 Cissy 创作 · Velvet Oracle

> **English:** A Claude skill for plain-language BaZi (Four Pillars) readings. A tested script computes the chart and the daily, monthly and yearly cycles; a written method derives your favorable and unfavorable elements step by step; Claude interprets with one purpose: see your season, choose the fast path, treat low seasons as part of a cycle rather than the end of the story. Readings are in Chinese with English terms.

**八字是参考，是一种看清自己的语言。它最有价值的地方不在「盘里有什么」，而在落到生活里怎么用：顺势而为。**

1. **看见结构，是为了选路。** 每一股力量都有快路和慢路，解读的终点是帮你看见此刻顺的方向，选快路。
2. **低谷是周期里的一段，不是故事的结局。** 讲到逆风的时候，一定讲清楚它为什么难、为什么正常、什么时候转出去、现在能做什么。
3. **释怀过去，精力放在当下。** 回看过去，是为了明白「原来那时是那样的季节」，从而放下自责；不是为了证明盘有多准。

## 适合谁

**适合：**已经在用 AI、习惯反思自己的人；对星盘、Human Design、Gene Keys 这类自我认知框架有兴趣；做事标准高，容易推着自己走、对自己挑剔，想知道什么时候该往前、什么时候该休息。

**不适合：**想要确定的预测、择日、风水、开运物的人。这个 skill 不做这些。

## 它想带来的那个瞬间

日历提前一天提醒：明天水旺，托住你的那团火会被浇灭，很可能脑子一片空白，什么都写不出来。因为提前知道，你不用硬撑：喝点热的、做点家务、早早睡觉。原本会很难熬的一天，可以过成很舒服的一天。

**提前知道那天是什么季节，就能选那天的快路。**这就是 Velvet BaZi 想做的事。

![顺势日历示例：两天的提醒](assets/flow-calendar.png)

## 三种用法

| 用法 | 你会得到什么 | 你可以这样说 |
|---|---|---|
| **读盘** | 完整解读，分三轮；先讲你是什么结构，再讲大运流年，每个术语先讲清楚再落到你身上 | 发一张测测 App 的「生辰」截图：「帮我看看这个八字」 |
| **顺势** | 这周、这个月、某段时间每天的提醒：可能是什么感觉、心里可能冒出哪句话、怎么化解；家人和宠物一起看 | 「这周每天怎么样？」「把我家狗狗的也一起看，这周怎么照顾它？」 |
| **学习** | 用你自己的盘，一次讲懂一个概念，比如十神是怎么从五行生克里来的 | 「伤官到底是什么？为什么我的伤官这么重？」 |

也可以追问（「那明年事业呢？」）或者两人对照（「我和妈妈的盘有什么不同？」）。

示例见 [`examples/flow-day.md`](examples/flow-day.md)：一张虚构的盘，顺势日历里两天的提醒长什么样。

## 为什么可以信它：三层，各自负责

| 层 | 谁负责 | 怎么保证 |
|---|---|---|
| **排盘**：四柱、节气、大运、流年流月流日、合冲刑害 | 脚本 `scripts/bazi_calc.py`，基于 [lunar-python](https://github.com/6tail/lunar-python) | 模型不心算干支；有测试用例守住已知答案 |
| **规则**：强弱、用神、逐字喜忌 | 喜忌推导法 [`references/xiji-method.md`](references/xiji-method.md) | 固定五步：强弱打分，扶抑，调候（查《穷通宝鉴》原文），交叉核对，输出；查不到的就说查不到 |
| **解读**：落到你的生活 | Claude，按 `SKILL.md` 的原则 | 每个判断写明有几分把握；放到谁身上都成立的话删掉；用你真实过的日子来校准 |

## 设计要点

- **算出来的和读出来的分开**：先给可复核的盘面，再给带推理链的解读，置信度写在句子里。
- **反巴纳姆测试**：放到随便一个别人的盘上也成立的句子，删掉。
- **凶信息不吓人**：按「对方问了吗、能提前准备吗、证据强吗」决定说不说、怎么说。
- **不考你**：读你自己的盘时，不主动出校准题；你讲起往事时，才拿来对照。
- **不卖东西**：不推荐手串、符、法事。能动的杠杆在行为层：选择、时机、习惯。

## 安装

**claude.ai（最简单）**：下载 [`dist/velvet-bazi.zip`](https://github.com/cissyww/velvet-bazi/raw/main/dist/velvet-bazi.zip)，在 Claude 的 skills 设置里上传。只上传 `SKILL.md` 也能用：脚本完整附在附录 B，喜忌推导法的简版在附录 C。

**一行安装（Claude Code、Codex、Cursor 等）**：用 [skills](https://skills.sh) 命令行工具

```bash
npx skills add cissyww/velvet-bazi
```

**Claude Code（手动）**

```bash
git clone https://github.com/cissyww/velvet-bazi ~/.claude/skills/bazi-reading
pip install -r ~/.claude/skills/bazi-reading/requirements.txt
```

安装后 skill 的名字是 `bazi-reading`，Claude 会在你问八字相关的问题时自动调用。

## 让它记住你常读的盘

这个 skill 不存任何人的出生资料。想让「这周怎么样」自动带上你和家人、宠物，就把盘告诉 Claude 的记忆，或者写进项目说明 / `CLAUDE.md`，例如：

> 我的八字是 X X X X。我家狗狗叫小白，八字是 丙申 癸巳 庚戌（没有时柱）。我问这周或这段时间的运势时，两张盘一起读，并写怎么照顾小白。

## 仓库结构

```
SKILL.md                     skill 本体（Claude 读的说明；附录 B 是完整脚本，附录 C 是喜忌推导法简版）
scripts/bazi_calc.py         排盘、流年流月流日、强弱打分的计算脚本
references/xiji-method.md    喜忌推导法（完整版）
tests/                       脚本测试，含黄金用例
examples/                    示例：脚本输出、顺势日历
dist/velvet-bazi.zip         打包好的 skill，可直接上传到 claude.ai
assets/                      首页截图、分享预览图
requirements.txt             Python 依赖
```

## 测试

```bash
python3 tests/test_bazi_calc.py
```

## 致谢

设计时参考了这些开源八字 skill 的思路（没有复制它们的文本或代码）：
[jinchenma94/bazi-skill](https://github.com/jinchenma94/bazi-skill)（脚本排盘为准、用测试锚点守住排盘）、
[xuemian168/bazi-skill](https://github.com/xuemian168/bazi-skill)（标出证据缺口、写出反面证据）、
[dshxliuyu-lang/baziziwei.skill](https://github.com/dshxliuyu-lang/baziziwei.skill)（藏干加权的强弱打分）、
[ruthless-coder-ai/bazi-claude-skill](https://github.com/ruthless-coder-ai/bazi-claude-skill)（两区结构、反巴纳姆、凶信息分流）、
[EnlightenedOwlxiao/bazi-skill-codex](https://github.com/EnlightenedOwlxiao/bazi-skill-codex)（回验点设计）、
[petuniaaa/analyze-mangpai-bazi](https://github.com/petuniaaa/analyze-mangpai-bazi)（四柱自检、逐字喜忌）。

## 声明

八字是传统文化里的一种诠释框架，不是科学预测。涉及健康、法律、财务的决定，请找对应的专业人士。

## License

MIT
