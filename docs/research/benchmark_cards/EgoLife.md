# EgoLife (EgoLifeQA)

> **一句话**：用 Meta Aria 可穿戴眼镜记录 **6人7天/约266小时**真实第一人称多模态+第三人称多视角生活，构建 **EgoLifeQA（3K 多选题）** 评测 life assistant 的超长时序回忆/习惯洞察/社交关系/任务建议。真实可穿戴 lifelog 基座（LifeDialBench EgoMem 依托它），QA only 无 action。
>
> 论文：arXiv:2503.03803（CVPR 2025）｜项目页：egolife-ai.github.io｜代码：github.com/EvolvingLMMs-Lab/EgoLife｜单位：NTU S-Lab / LMMs-Lab

---

## 1 领域
可穿戴真实生活 lifelog / egocentric AI assistant。多用户（6人同住一周，interpersonal dynamics），但问题通常以某佩戴者视角发问。

## 2 工具/动作
**QA（多选题），非可执行动作闭环**。论文系统 EgoButler 含 EgoRAG（检索记忆+生成回答）。无真实环境动作执行的评测闭环（TaskMaster 任务也是 QA 形式）。

## 3 动静态（Dynamics）
- **3A = frozen**：基于已录制一周视频与标注构建 benchmark。
- **3B = 离线**：历史视频/检索证据→回答问题，agent 不在线生成 trajectory（EgoRAG 做 time-range retrieval 支撑 QA）。
- **3C = off-policy**：固定 QA 集（多选题），非用户实时改写适配。

## 4 记忆类型（5 类，每类带 blog 例子）
1. **EntityLog**（物品日志：last use/location/price）：例 "What is the price of the yogurt?"
2. **EventRecall**（事件回忆）：例 "What did I eat for lunch this week?"
3. **HabitInsight**（习惯洞察，跨天总结偏好）：例 "What is my favorite vegetable?"
4. **RelationMap**（社交关系/人物识别）：例 "Who was missing from the party?"
5. **TaskMaster**（任务管理/补货建议）：例 "What else should I buy? I used out of something..."

## 5 评分 + ground truth
多选题准确率。GT 从 EgoLife 标注 + 人工筛选 QA（生成 distractors）。有 supporting evidence timestamps（query↔evidence 弧线连接）。

## 6 数据构造
真实采集：6人同住 7天（EgoHouse），266 hours retained footage，EgoLifeQA 3,000 QA。多模态多视角：Meta Aria egocentric（video/gaze/IMU）+ 15 个第三人称 GoPro + 2 mmWave。流水线含同步/隐私处理/dense caption/转写。语言中英混合。

## 7 开源
项目页 + github（EvolvingLMMs-Lab/EgoLife）+ HF collection。License 未找到。CVPR 2025。

## 8 时间尺度 + 防泄漏
周级（7天）+ 小时级 look-back（66% 问题 >2h，>15% >24h）。防泄漏：区分 EgoGPT 训练数据版本（EgoIT only vs +EgoLife Day1）做公平比较，严格泄漏控制细则未找到。

## 9 被测对象 + baseline
VLM（Gemini-1.5-Pro/GPT-4o/LLaVA-OV/EgoGPT variants）。关键（Table 5）：Gemini-1.5-Pro avg 36.9 / GPT-4o 36.2 / LLaVA-OV 30.8 / EgoGPT(EgoIT-99K) 33.1 / +D1 36.0。EgoRAG 在更长 certificate length 提升明显。

## 10 失败归因
speech understanding 不完整（laughter/emotions 难懂）；identity recognition 易对早期观察过拟合误认；EgoRAG 缺 multi-step reasoning（直接检索证据不足时失败）。

## 11 语言 / 多模态
**真实多模态**：第一人称 video+audio+gaze+IMU + 第三人称多机位 + mmWave + 文本标注（transcripts/dense captions/每30秒 long caption）。

## 12 难度分层 / 抗饱和
按 certificate length（look-back 时长）分层（Below 2h / Over 2h）+ 5 类任务能力分解。saturation 论断未找到。

## 13 insight
life assistant 愿景：基于习惯给 food suggestions、提醒下班购买等，需理解超长行为模式 + 社交互动。现有 egocentric 数据集受限于录制短、单人视角，难覆盖 habits/social dynamics。

## 14 对比表反向分析
- **wins**：真实可穿戴（Meta Aria）+ 多模态（audio/gaze/IMU）+ 多视角（15 exo cams）+ 多人同住；超长单 clip（44.3h/clip，266h 总）；以 life assistant 需求组织 QA + 大量跨小时/跨天回看。
- **没列（= MileTalk 入口）**：no action/无闭环执行（long-context video QA 多选题）；领域集中可穿戴家庭室内（非开放世界多域，有 minimal interventions 非完全 in-the-wild）；off-policy。

## vs MileTalk
- **3 动静态**：frozen / 离线 / off-policy。
- **定位**：真实 wearable lifelog 基座数据 + QA benchmark；LifeDialBench 的 EgoMem 依托它（inferred）。
- **差异**：不提供 action-evaluation（无工具调用/任务执行闭环）——MileTalk 须标注 QA only/no actions。
- **可借**：真实可穿戴/多模态/多视角/多人长时程生活数据，作为"外部记忆/事件证据"真实 grounding 参照（纯文本对话基准缺失这类）。
