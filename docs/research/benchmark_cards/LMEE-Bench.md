# LMEE-Bench

> **一句话**：LMEE = Long-term Memory Embodied Exploration。把 **Multi-goal Navigation** 与 **Memory-based QA** 绑在同一探索流程里——先在未知环境多目标导航积累 on-the-fly memory，再回答记忆问题，holistically 评 episodic memory 的构建与检索。explore-memory-QA 范式值得借。
>
> 论文：arXiv:2601.10744（CVPR 2026）｜代码：github.com/wangsen99/LMEE（MIT, ~29 star）｜单位：华东师大 + 上海AI Lab

---

## 1 领域
室内 embodied exploration/navigation + 记忆推理 QA（sim）。单 agent，输出 `(S,F,A)`（action/frontier/answer）。

## 2 工具/动作
动作：move forward(0.25m)/turn left(30°)/turn right(30°)。obs：三方向 multi-view。模型生成代码调用外部 **memory retrieval tool R** 返回 multimodal memories。导航改位姿 + memory bank 增长，无操纵/开门动作。

## 3 动静态（Dynamics）
- **3A = live**：未知环境中先多目标导航再 QA。
- **3B = 在线**：agent rollout 生成 trajectory + on-the-fly memory（训练数据可离线）。
- **3C = off-policy**：指令/QA 数据构造阶段由 Qwen 生成，评测固定，无 user language 自适应。

## 4 记忆类型
**episodic memory**（导航中收集 obs 建 memory bank）+ **spatial**（memory bank 含 position，距离项参与检索打分）。例：指令"Check Christmas tree and dryer, then bedroom nightstand"完成后问"Is the washing machine door closed or open?"（需回忆探索过程）。

## 5 评分 + ground truth
两轴：① multi-goal navigation 的 success rate + efficiency（SR/SPL）；② memory-based QA accuracy（open-ended 用 MLLM-Score，多选用 Acc）。QA GT 由 VLM 生成，聚焦 navigation targets 提升可验证性。

## 6 数据构造
pipeline：task instruction gen → exploration trajectory gen → memory-based QA gen。HM3DSem（145 train + 36 test scenes）。full 1,982 tasks / 377,311 entries（1,816 train + 166 test）。LMEE-Bench 166 tasks（评测用 58 子集）。

## 7 开源
github ~29 star MIT。ECNU + 上海AI Lab。CVPR 2026。

## 8 时间尺度 + 防泄漏
multi-goal long-horizon。HM3DSem train/test scenes 划分（145 vs 36）。

## 9 被测对象 + baseline
MLLM-based framework（task instruction + multi-view obs + question + memory M → action/frontier/answer）。baseline：Explore-EQA / 3D-Mem / RA-Mem。逐行数值（Table 2 SR/SPL/QA）未完整抽取（二手转写 MemoryExplorer SR 23.53/SPL 14.99/QA Acc 65.52，待核）。

## 10 失败归因
有 Failure Case Analysis 章节，具体类型本次未抓到正文。

## 11 语言 / 多模态
多模态：multi-view images + text + memory bank（CLIP image/text features）。自然语言指令/问题。

## 12 难度分层 / 抗饱和
easy/medium/difficult（按 regions/goals 数量 + 起终点距离）。问题 5 类（attribute/counting/location/relationship/state）。

## 13 insight
批评现有 one-shot embodied tasks "emphasize outcomes while neglecting the exploration process"，提出把 process(memory) 与 outcome(goal) 统一评测（unifying exploration with memory-based reasoning）。

## 14 对比表反向分析
- **wins**：explore-memory-QA coupling（先导航积累 memory 再 QA 反向检验）；episodic+spatial memory bank（含位置）；active memory retrieval as tool-use；难度分层；dual-axis scoring（nav + QA）。
- **没列（= MileTalk 入口）**：nav-only 无 manipulation；on-policy user；cross-session。

## vs MileTalk
- **3 动静态**：live / 在线 / off-policy。
- **可借**：**explore-memory-QA 范式**（同 episode 内 QA 反向检验记忆）+ memory retrieval tool-use correctness + dual-axis 评分。
- **差异**：导航导向非 manipulation；off-policy。
