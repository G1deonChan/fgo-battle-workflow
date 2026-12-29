# 周回监察与恢复（离线审查）

本项目只提出决策建议，不自动控制设备、注册调度器或发送通知。灵感来自 [MaaFgo-Agent](https://github.com/SkadiRepository/MaaFgo-Agent) 的任务身份、独立进度信号及恢复分流设计；该仓库 AGPL-3.0，本项目代码/文字独立编写，MIT 不变。

## 从批次到批次
- 开始前记录本轮任务标识（客户端无 ID 时使用经人工核对的本轮本地别名），配置、关卡、计划次数、开始前成功计数、每项资源预算和用户暂停条件。不可将前一个任务的日志或进度合并到新任务。实际完成数以独立结算/客户端事件核验；同一成功局不能根据重复日志重复计数。
- 日志无更新与成功局无增长独立判断，正常加载和搜助战可能长时间无日志，频繁识别失败却可能有日志。阈值按近期实测延迟选择，不能以一个固定时长代替现场判断。没有可验证的成功日志时不要填猜测的时间或计数。
- 监听/调度失败并不代表 BBC 战斗失败。先查 BBC 任务、实际画面和新结算；仍运行时只读，无并发输入，无重复启动。停止原因未知、用户手动暂停、任务变更、关卡已结束、预算不足时不自动续刷。
- 一次批次结束，区分真实完成、识别停机、满羁绊停机、找不到助战和观察任务失败；通过指定的用户消息渠道反馈已完成/待完成、直接观测的停止原因、队伍轮换和下一步。任务标识与事件类型/已完成局数用于去重；通知不等于恢复授权。若采用外部回调/通知，确认渠道和信息范围，排除原日志/截图/Box/凭据；不得自动安装监听或外部通知服务。

## assess_run.py
读取独立核实的脱敏 JSON；所有 v1 字段使用明确信息，未知不能写成已确认。使用 `python scripts/assess_run.py examples/run-observation.json`。脚本不会联网或写文件，也不调用 BBC。输入与输出约定：

- expected_task/observed_task：字符串，必须对应同一个逻辑批次。
- status：running/stopped/completed/failed/unknown；requested/completed：本轮累计场数；completion_verified：已独立核对；manual_stop：明确不是人工停止才写 false。
- 正在运行：可提供 log_age_s/log_limit_s 与 clear_age_s/clear_limit_s（从最后新日志/新成功记录起的秒数与各自阈值）；没有可信信号就省略。阈值为正整数；返回 observe_only，即便触发告警也必须复核而非重启。
- 已停止：observation_fresh、cause、cause_resolved、resume_authorized、safe_screen、controller_idle、resource_verified 均据现场确认。cause 只支持明确列出的原因（见脚本）；其余人工复核。next_batch_limit 来自 plan_batch.py 的新计划，包含本轮剩余预算；first_battle_verified 应是本配置已完成并核实首场的证据，换阵、战斗打法或支援条件改变须重置。清除旧任务监听，避免重复提交。
- done：成功次数已满足且不再运行；hold：保持停止；review：信息矛盾或不足；trial_review：已满足明确的恢复前提但仍需一场试跑；resume_review：可考虑续刷至 next_runs；所有输出都只是建议，执行前再次确认任务身份、现场和授权。

## 只监工

用户已自行编队/配置并提出接手监工时，保持作业与次数原样，只读取 BBC 已核实的本地状态、成功计数、错误及资源变化；GUI 仅在关键信号缺失或出现异常需要确认时查看，不能干预运行任务。输入 `monitor_only: true`，停机后返回 hold，即使其他续刷条件都满足也不会生成 next_runs；任务成功已达目标且已停止则正常 done。用户另外明确授权续刷后重新采集独立证据，不复用旧输入。

### 可选 MaaFgo 集成状态接口

只在确认为已安装且用户授权的 MaaFgo BBC 集成版本时复用本机回环状态接口；它不是原版 BBC 必然具有的功能。其 `bbcdll/bbc_tcp_server.py`（部分发行包文件名仍为 `bbc_tcp_server.py`）提供的协议可为四字节大端长度 + UTF-8 JSON，请先读实际版本确认再按帧收发（如只读 `{\"cmd\":\"get_status\"}`）。优先读 `get_ui_status` 中实际运行状态、剩余次数文字（如 top_label）与 `device_running`/`battle_running`，用前后独立观测核验；`get_config` 可核对当前手编预设和满羁绊停止选项（如 `fullFriendshipStop=1`）。`get_settings` 可能因 CT 未初始化报 NoneType；`get_status` 的 `battle_settings={}` 也不等于停机，不能据此重启或改变配置。若接口不可用按已有本地日志/安全低频截图复核，禁止探测或连接未知端口、发送写入命令、重复启动。不要把集成能力宣传为所有 BBC 版本兼容。
