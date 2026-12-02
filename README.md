# Velvet BaZi · 八字解读

**不算命，帮你选路。** 一个说人话的八字 skill，给 Claude（claude.ai、Claude Code）使用。

由 Cissy 创作 · Velvet Oracle

> **English:** A Claude skill for plain-language BaZi (Four Pillars) readings. A deterministic script computes the chart and daily/monthly cycles; Claude interprets with a clear purpose: see the structure, choose the fast path, treat low seasons as part of a cycle rather than the end of the story, and put your energy into the present. Readings are in Chinese with English terms.

**八字是参考，是一种看清自己的语言。它最有价值的地方不在「盘里有什么」，而在落到生活里怎么用：顺势而为。**

1. **看见结构，是为了选路。** 每一股力量都有快路和慢路，解读的终点是帮你看见此刻顺的方向，选快路。
2. **低谷是周期里的一段，不是故事的结局。** 讲到逆风的时候，一定讲清楚它为什么难、为什么正常、什么时候转出去、现在能做什么。
3. **释怀过去，精力放在当下。** 回看过去，是为了明白「原来那时是那样的季节」，从而放下自责；不是为了证明盘有多准。

## 作者的话

> 八字对我最有用的时候，不是它「算准」了什么，而是它让我看懂自己正在经历的季节。看懂了，就知道什么时候往前，什么时候休息；走到低谷的时候，也知道这不是故事的结局。
>
> 我希望它也帮你做到这件事：释怀过去，把力气放在当下，在快路和慢路之间，选那条更顺的路。
>
> Cissy · Velvet Oracle

## 它能做什么

| 场景 | 你可以这样说 |
|---|---|
| 完整解读（分三轮，每个术语先讲清楚再落到你身上） | 发一张测测 App 的「生辰」截图：「帮我看看这个八字」 |
| 时段运势（这周、这个月、某段时间） | 「这周怎么样？」「十二月要注意什么？」 |
| 家人、宠物一起看 | 「把我家狗狗的也一起看，这周怎么照顾它？」 |
| 追问 | 「那明年事业呢？」「这个伤官见官怎么理解？」 |
| 两人对照 | 「我和她合作合不合？」 |

## 设计要点

- **排盘交给脚本**：`scripts/bazi_calc.py` 基于 [lunar-python](https://github.com/6tail/lunar-python) 计算四柱、大运、流年、流月、流日，以及和原局的合冲刑害、三合三会、空亡、伏吟、天克地冲。模型只负责解读，不心算干支。
- **算出来的和读出来的分开**：先给可复核的盘面，再给带推理链的解读，置信度写在句子里。
- **反巴纳姆测试**：放到随便一个别人的盘上也成立的句子，删掉。
- **凶信息不吓人**：按「对方问了吗、能提前准备吗、证据强吗」决定说不说、怎么说。
- **不考你**：读你自己的盘时，不主动出校准题；你讲起往事时，才拿来对照。
- **不卖东西**：不推荐手串、符、法事。能动的杠杆在行为层：选择、时机、习惯。

## 安装

**Claude Code**

```bash
git clone https://github.com/cissyww/velvet-bazi ~/.claude/skills/bazi-reading
pip install -r ~/.claude/skills/bazi-reading/requirements.txt
```

安装后 skill 的名字是 `bazi-reading`，Claude 会在你问八字相关的问题时自动调用。

**claude.ai**：把这个文件夹打包成 zip，在 skills 设置里上传。只上传 `SKILL.md` 也能用：脚本完整附在 `SKILL.md` 的附录 B 里，Claude 会在需要时自己写出来再运行。

## 让它记住你常读的盘

这个 skill 不存任何人的出生资料。想让「这周怎么样」自动带上你和家人、宠物，就把盘告诉 Claude 的记忆，或者写进项目说明 / `CLAUDE.md`，例如：

> 我的八字是 X X X X。我家狗狗叫小白，八字是 丙申 癸巳 庚戌（没有时柱）。我问这周或这段时间的运势时，两张盘一起读，并写怎么照顾小白。

## 仓库结构

```
SKILL.md                 skill 本体（Claude 读的说明，附录 B 含完整脚本）
scripts/bazi_calc.py     排盘与流年流月流日的计算脚本
tests/                   脚本测试
examples/                示例输出
requirements.txt         Python 依赖
```

## 测试

```bash
python3 tests/test_bazi_calc.py
```

## 致谢

设计时参考了这些开源八字 skill 的思路（没有复制它们的文本或代码）：
[jinchenma94/bazi-skill](https://github.com/jinchenma94/bazi-skill)（脚本排盘为准）、
[ruthless-coder-ai/bazi-claude-skill](https://github.com/ruthless-coder-ai/bazi-claude-skill)（两区结构、反巴纳姆、凶信息分流）、
[EnlightenedOwlxiao/bazi-skill-codex](https://github.com/EnlightenedOwlxiao/bazi-skill-codex)（回验点设计）、
[petuniaaa/analyze-mangpai-bazi](https://github.com/petuniaaa/analyze-mangpai-bazi)（四柱自检、逐字喜忌）。

## 声明

八字是传统文化里的一种诠释框架，不是科学预测。涉及健康、法律、财务的决定，请找对应的专业人士。

## License

MIT
