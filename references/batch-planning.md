# 周回批次规划

脚本只接收已由对应区服 Chaldea 计算或实机核实的「每场个人羁绊」；不复刻 Chaldea 公式。成员上限剩余值由当场截图或已校验 Box 提供。好友不纳入 members。倍率（例如茶壶）若影响收益，应在提供输入前按真实机制及取整算好。

输入 JSON：
```json
{
  "max_runs": 50,
  "resource_limits": {"AP budget": 10, "teapots": 8},
  "members": [
    {"name": "自有甲", "gain": 12000, "remaining": 38000},
    {"name": "自有乙", "gain": 9000, "remaining": 280000}
  ]
}
```
执行：`python scripts/plan_batch.py input.json`（Python 3.10+，仅标准库）。也可 `python scripts/plan_batch.py -` 从标准输入读 JSON。结果 recommended_runs 为最早到顶那一场（向上取整），同时不超过用户次数和各资源允许局数。示例甲第4场到顶，本轮4场；甲实际38000而非48000，末场溢出10000。已满或无有效剩余上限成员返回0，需要换人。未核实剩余上限不能填0冒充已满，必须先核实。

resource_limits 是本次已授权可再使用的资源所支持的局数，不是 AP/果实名义数量。先根据关卡 AP、自然回复、果实实际恢复、剩余茶壶/计划次数算好可跑局数；未授权的资源不能纳入。不要把自然回复当成已经到账。用户说“50次”且首局试跑已完成，则 max_runs 填49，并更新所有成员 remaining 与资源余量。

输出包含 projected_effective_total、projected_overflow_total、每成员收益与限制项。用它对各可通关方案比较已有阵容中的有效收益，而不是默认某张礼装总加成最大的队伍一定最好。计划是静态估计，活动增益、礼装、茶壶或关卡改变立即重新计算。每个批次需要实机确认。
