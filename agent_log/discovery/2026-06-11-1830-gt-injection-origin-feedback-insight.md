# GT 注入起源考古与 feedback 机制评估

## 任务

用户问：「当时给 user-sim 加上 GT 的原因是什么？我感觉我是想做 feedback——第一次助手错了，让用户提醒他，看他之后能不能答对。这个 feedback 有 insight 吗？」

## 起源考古

- 机制引入于 **commit d6d594a（2026-02-09）**："feat: 在 trigger_turn 后注入正确记忆到用户提示词，实现累积反馈机制"
- 触及文件：`miletalk/evaluation/agents/user.py`、`miletalk/evaluation/pipeline.py`、`prompts/User/user_memory.md`
- 确认是**有意设计**（累积用户反馈），不是泄漏事故；用户的记忆（想做 feedback）与 git 历史一致
- 注意 `agent_log/updates/2026-03-24-2030-short-smoke-feedback-loop.md` 标题里的 "feedback loop" 与此无关（那是 smoke profile 的测试反馈周期）

## 评估结论

**idea 有 insight，实现方式污染数据。**

- insight 成立的部分：correction uptake（纠错吸收）是真实且少有 benchmark 覆盖的能力维度——用户纠正后助手能否更新记忆并在后续正确，区分"记了但不改"与"改了但忘旧"
- 实现的三宗罪（always-on 注入）：
  1. **回灌污染**：GT 经用户嘴回到对话流，下游所有 recall 测试不再纯净（助手可能是从用户的纠正里学到的，不是从自己记忆里取的）
  2. **不公平**：不同助手收到的纠正暴露量取决于自己犯错多少，错得越多被喂得越多
  3. **方法论自我矛盾**：声称测记忆，却让 oracle 在测试期持续供答案
- 与红队发现（`2026-06-11-1349` 审计的 GT leak，session_runner.py L461-491）是同一机制的两个侧面

## 处方

- 默认模式：**verdict-only**——user-sim 只反馈对/错，不说出正确答案（user_standard.md 加规则 + session_runner 改造），这是主实验数据采集前的铁律项
- feedback 的 insight 单独保留为 **correction-repair 专用测试链**（C3 变体）：在受控位置注入一次显式纠正，只考后续 repair，污染被链路边界圈住；工作量 ~1-1.5 周，弹性项，赶不上就砍

## 下一步

- GT leak 修复在主实验数据生成之前必须落地（四铁律之一）
- correction-repair 链是否进投稿版，按 G1 gate（7/14）决断
