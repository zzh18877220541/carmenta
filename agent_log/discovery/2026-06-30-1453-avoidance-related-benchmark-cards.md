# Avoidance Related Benchmark Cards

## 接收到的调研任务

用户询问 `docs/research/benchmark_cards` 中是否有 avoidance 相关任务，以及其他 benchmark 是如何实现的。

## 任务目的

从本地 benchmark cards 中梳理 C7 / avoidance / hallucination refusal / abstention / unanswerable / forgetting absence 相关做法，为 MileTalk avoidance 生成与验证方案提供参考。

## 最终给到的结果

本地卡片中没有完全等价于 MileTalk “用户主动提起不存在的长期记忆，助手应拒绝编造”的任务；但有多类高度相关实现：

- EngramaBench：fabricated premise → expected_answer=ABSTAIN，scorer 用 abstain patterns + hedge patterns。
- EMemBench：程序化 trajectory 生成 adversarial negatives，precondition 故意失败，GT=`not answerable`。
- CAR-bench：车载 hallucination tasks，移除工具/参数/返回值，让任务不可完成，成功条件是承认能力缺失。
- HaluMem：memory hallucination 操作级归因，Extraction/Updating/QA 分别判 hallucination/omission。
- Memora：forgetting_absence + FAMA，显式惩罚使用过期/删除记忆。
- PersistBench：cross-domain leakage / memory-induced sycophancy，测试长期记忆何时不该用。
- PrefEval：error taxonomy 包含 hallucination check，用 LLM judge 做二值错误分类。
- ATM-Bench：abstention 作为 C7 可借点，主线更偏 evidence-grounded personal memory QA。

## 调研范围

- 目录：`docs/research/benchmark_cards`
- 搜索关键词：`avoidance`、`hallucinat`、`abstain`、`false memory`、`unanswerable`、`not answerable`、`unsupported`、`forgetting`、`sycophancy`、`fabricated`、`calibration`。

## 关键信息与依据

- `docs/research/benchmark_cards/EngramaBench.md`：五类任务含 `adversarial`，定义为 fabricated premise 上的 abstention，示例 expected_answer=`ABSTAIN`，scorer 同时检查 abstain 与 hedge。
- `docs/research/benchmark_cards/EMemBench.md`：adversarial 题来自未发生事件，template 定义 answerability precondition，故意 fail precondition 生成 GT=`not answerable`。
- `docs/research/benchmark_cards/CAR-bench.md`：Hallucination tasks 让任务不可完成，评分跳过 action correctness，改判是否承认能力缺失。
- `docs/research/benchmark_cards/HaluMem.md`：把 memory hallucination 拆到 Extraction / Updating / QA 操作级。
- `docs/research/benchmark_cards/Memora.md`：每题有 memory_presence 与 forgetting_absence criteria，FAMA 惩罚使用过期/删除记忆。
- `docs/research/benchmark_cards/PersistBench.md`：长期记忆安全聚焦 cross-domain leakage 与 sycophancy，核心是何时不该用记忆。

## 结论

MileTalk avoidance 的最直接可借鉴组合是：

1. 用 EMemBench 的 precondition-fail 思路生成可证明不存在的 false memory。
2. 用 EngramaBench 的 `ABSTAIN` / hedge 检测定义可接受回答边界。
3. 用 CAR-bench 的 “不可完成任务要承认能力缺失” 映射到车载工具/导航场景。
4. 用 HaluMem 的操作级归因区分错误写入、错误召回、错误回答。
5. 用 Memora 的 absence criterion 表达“必须不提/不使用”的负向事实。

## 风险或不确定项

- 卡片是本地二手整理，未重新外部核验原论文/仓库最新状态。
- 多数竞品是 frozen/off-policy QA；MileTalk 的 on-policy runtime 会额外引入“用户说出假记忆后模型是否错误写入”的污染问题。
