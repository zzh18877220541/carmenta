# HomeBench

> **一句话**：smart home IoT benchmark，用 `room.device.method(...)` 动作调用评测 LLM 对**有效/无效指令**与**单/多设备**操作的识别与执行。动作 schema 值得借鉴，但**不以 long-term memory 为核心**（主要测 single-turn 长上下文 attention）。
>
> 论文：arXiv:2505.19628《HomeBench》（ACL 2025 Long）｜代码：github.com/BITHLP/HomeBench（~10 star）｜单位：北理工 + 北航 + 百度

---

## 1 领域
smart home / IoT device control，自然语言→可执行 API call sequence + 识别无效指令。虚拟环境 H 含多 room，每 room 有 devices（state + callable methods）。12 房间候选，100 scenarios（每场景 ≥47 devices、≥10 device types），170k+ 指令。单/多用户未找到。

## 2 工具/动作
核心 schema：输出 `[r_i.d_j.m_k]`，无效指令输出 `error_input`。gold 输出是可解析 API 调用串（逗号分隔，mix 时部分 error_input）。虚拟设备 Python class（method 改 state）。例：valid `bathroom.light.set_brightness(20)`；invalid（设备/方法不存在）`error_input`；mix `error_input,balcony.light.set_brightness(40),...`。

## 3 动静态（Dynamics）
- **3A = frozen**：预生成 input + gold output（jsonl），测试时模型只生成 API calls。
- **3B = 离线**：每样本有 gold API call sequence，模型输出与 gold 匹配算 Succ/F1，非 agent 在环境生成验证新轨迹。
- **3C = off-policy**：用户指令 input 固定，无追问/纠错闭环。

## 4 记忆类型
**memory NOT core**。主要考：① in-context long-context attention（一次 prompt 读大量 device state + methods 判可用）；② instruction validity（识别 invalid 输出 error_input）；③ single vs multi-device 分解并行。论文明确核心难点是 "long-context attention"。无跨 episode 持久画像/长期偏好——"记忆"是把当前环境塞进 prompt，非跨轮记忆。

## 5 评分 + ground truth
**Success Rate (Succ)**（一条指令所有 device operations 全成功）+ **F1**（operation-level）。GT：从虚拟环境枚举/采样 executable machine instructions（ChatGPT 合成 NL，invalid 用 reverse rules 造不存在设备/方法）。

## 6 数据构造
15 常用设备抽象成 API methods（Python class）；12 rooms 随机放设备；GPT-3.5 生成 NL，invalid 用反向规则。170k+（train 138,917 / test 17,364 / valid 17,366）。每场景抽 10% 三维 QC（fluency/semantic alignment/action consistency，>4 通过）。

## 7 开源
github ~10 star。北理工+北航+百度。ACL 2025 Long（2025.acl-long.597）。

## 8 时间尺度 + 防泄漏
单轮指令→API call sequence（多设备同条内），无跨天/跨会话。8:1:1 split。

## 9 被测对象 + baseline
13 LLM（Mistral-7B/LLaMA3-8B/Qwen2.5/Gemma2/GPT-4o/DeepSeek-V3 + reasoning o1-mini/o3-mini/DeepSeek-R1/QWQ）。关键：**GPT-4o 在 invalid multi-device 指令 0.0% success**；o3-mini 即使 ICL 在 MM 也仅 38.49%。

## 10 失败归因
GPT-4o error analysis 三类：Unfaithfulness（误判正确指令为不可执行）/ In-Context Attention Error（漏看 context 关键 state/method）/ Key Error（格式不符无法统计）。

## 11 语言 / 多模态
English-only。无多模态。

## 12 难度分层 / 抗饱和
5 类：VS/IS/VM/IM/MM（valid/invalid × single/multi + mix）。multi-device 1-10 devices。抗饱和：invalid + mix + 多设备使 SOTA 显著掉点。

## 13 insight
无效指令若被"faithfully executes"有安全风险（厨房电器/门锁）。首次系统研究 smart home invalid + multi-device 指令。

## 14 对比表反向分析
- **wins**：动作 schema 清晰（`room.device.method(args)` + error_input，易解析）；invalid-instruction recognition（敢输出 error_input，mix 部分成功部分拒绝）；多设备拆解。
- **没列（= MileTalk 入口）**：**不测 long-term memory**（无跨 session 偏好/长期计划/可遗忘可更新机制，single-turn 大上下文）；off-policy；轨迹离线 gold 对比；跨设备 procedural skill 长期过程。

## vs MileTalk
- **3 动静态**：frozen / 离线 / off-policy。
- **可借**：① 统一动作表示 `room.device.method(args)` + 明确拒绝 token `error_input`（强可解析）；② mix multi-device 部分成功/部分拒绝评测（贴近"用户一句话多指令"）。
- **明确差异**：HomeBench = 单轮上下文长；MileTalk = 跨轮/跨任务记忆——HomeBench 不覆盖 MileTalk 的记忆维度。
