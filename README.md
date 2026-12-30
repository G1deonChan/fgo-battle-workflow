# FGO Battle Workflow

Fate/Grand Order 实战与羁绊周回 Agent Skill · v0.3.1

把选队、伤害与羁绊核验、单场试跑、有限批次、异常停机和交接记录整理成可复用的 Agent Skill。**不是游戏客户端、自动战斗引擎或 FGO 数据查询 Skill。**

## 特点

- 国服实况优先，日服资料仅参考；使用实际队伍、关卡、礼装与授权数据。
- Chaldea 伤害复核、最低乱数检查、按成员计算有效羁绊（排除好友）。
- 支持用户已有的 MaaFgo / BBchannel 工作流：核对控制状态、单场验证、有限批次与满绊停机。
- 离线 Python 工具根据经核实的每场羁绊和剩余上限计算安全批次上限；不连接游戏、不发送点击、不消费资源。
- 不附带账号、Box、抓包、截图、游戏资源、识别模板、私人预设或固定坐标。

- 本地脱敏监察：任务身份核验、日志与通关双信号、暂停/续跑剩余量、轮换前的独立确认。不启动游戏或通知服务。
- 以 [队伍与策略约束](references/team-and-policy.md) 复核真实助战硬条件、低 COST 组合及资源保留规则。

- 新增 [数据与经验](references/data-and-exp.md)：先核实黑话/图鉴身份、最新抓包与当前持有实例；基于已核实经验库存和实测掉落估算周回数。
- 仅监工模式：用户已配好 BBC 时只观察，不重开、不并发 GUI。
- BBC 槽位绑定检查：只绑定实际依赖身份的战斗成员，纯羁绊乘客不锁定名字；六人编队与作业分离，便于轮换。

## 安装

下载仓库，把完整的 `fgo-battle-workflow` 文件夹（包含 SKILL.md、references/、scripts/）放进你所用 Agent 的技能目录。

- Codex 项目：`<project>/.agents/skills/fgo-battle-workflow/`。
- Claude Code 项目：`<project>/.claude/skills/fgo-battle-workflow/`。
- Hermes 或其他 Agent：按宿主版本的 Agent Skills 导入方式安装该文件夹。

先检查同名 Skill，避免覆盖。可通过宿主提供的 Skill 调用方式，或请 Agent 读取 SKILL.md 来使用。不会自行安装 MaaFgo、Chaldea 或模拟器，也不会获得额外权限。

示例请求：「只做离线规划，根据已确认的每场羁绊、剩余上限和可用 AP，算出下一批周回次数，不要操作游戏。」

## 离线规划

Python 3.10+，无第三方依赖。

```bash
python scripts/plan_batch.py examples/batch.json
python scripts/assess_run.py examples/run-observation.json
python scripts/plan_exp.py examples/exp-plan.json
python scripts/check_bbc_bindings.py examples/bbc-bindings.json --bind 0 1 2
python -m unittest discover -s tests -v
```

示例输出推荐 4 场，甲实际获得 38,000 羁绊，溢出 10,000。详见 [批次计算](references/batch-planning.md) 和 [BBC 与现场检查](references/emulator-and-presets.md)。

## 实现来源

参考 [SkadiRepository/MaaFgo-Agent](https://github.com/SkadiRepository/MaaFgo-Agent) 的架构思路：任务身份绑定、分离日志和成功局计时、滚动候补、仅恢复剩余次数、事件和通知分离。其许可为 AGPL-3.0；本项目不复制或执行其代码，新增实现及原有仓库保留 MIT。Chaldea、MaaFgo/BBchannel 与可选 FGOBondApp 由用户单独使用，不捆绑安装或数据。

## 验证范围

- Codex Skill 结构校验、离线计算、边界条件、CLI UTF-8、250 组随机回归测试。
- 实机工作流已用于国服一次活动周回，分别完成手动和自动单场验证，并继续执行有界批次。
- 不把上述实测解释为所有关卡、模拟器版本、所有编队或所有 Agent 宿主已兼容。Codex、Claude Code、Hermes 的完整独立加载与跨平台实机测试尚未覆盖。

游戏操作仅在玩家明确授权、符合当地规则及服务条款时使用。遇到状态不明、账号安全、资源告警、用户接管时停止。该项目非游戏官方出品，与游戏或第三方工具的权利人无隶属关系。Fate/Grand Order 及相关商标归各自权利人所有。

## English summary

A portable Agent Skill for planning and validating FGO farming, based on verified quest/party data. It includes an offline bond-cap batch planner; it does not ship a game bot, account data, private presets or copyrighted game assets. See SKILL.md for the workflow. Code and original documentation are MIT licensed; game and third-party tool rights remain with their owners.
