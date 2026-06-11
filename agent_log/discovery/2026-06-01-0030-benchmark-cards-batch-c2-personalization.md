# Benchmark 深度卡片 批次C-2：个性化 9 篇精读落盘

- 时间：2026-06-01 00:30（Asia/Shanghai）
- 类型：外部调研（论文全文 + 开源代码精读）
- 上游：延续 `2026-05-31-2251-benchmark-cards-and-dynamics-rubric.md` 的卡片体系；3A/3B/3C 口径以 `survey-memory-benchmark` SKILL ★3 为准

## 任务
按既定卡片骨架（14 维 + vs MileTalk + 3A/3B/3C 含判定理由），多 agent 并行全文+代码精读「个性化」批次的 9 篇 benchmark，逐篇产出「不读原文也能掌握全貌」深度卡片并落盘 `docs/research/benchmark_cards/`。

## 9 篇清单与一句话定性

| Benchmark | 一句话核心 | 3A/3B/3C |
|---|---|---|
| MemoryCD | Amazon Reviews 2023 真实跨域(12 domains)用户行为，single/cross-domain cold-start，最高 ~387K tokens；killer 列 = Real User/Cross-domain/Real feedback | frozen/离线/off-policy |
| PrefEval | 对抗式偏好设计(generic answer 必违背) + 长上下文崩溃曲线(zero-shot 10 turns <10%) + explicit/implicit + 4类 error taxonomy；ICLR 2025 Oral | frozen/离线/off-policy |
| PersonaMem(v1+v2) | 7类 in-situ query taxonomy + 动态偏好演化；v2 加 implicit/sensitive/anti-stereotype + multimodal/multilingual + agentic memory(2k-token 压缩 32k history) | frozen/离线/off-policy |
| MemConflict | 记忆冲突消解 dynamic/static/conditional(对应 temporal/factual/contextual validity) + 双层评估 AA/SEH@K/SRS + UOCS/CRS + prefix-at-query-time 防泄漏 | frozen/离线/off-policy |
| Memora | FAMA(Forgetting-Aware Memory Accuracy)=max(0, MPA−λ(1−FAA))，presence/absence 双 rubric 显式惩罚陈旧记忆；weekly/monthly/quarterly；ACL 2026 Findings | frozen/离线/off-policy |
| PerMemBench | session-level storage gating 二分类(worth-storing vs transient)，F1/FNR/FPR 拆解漏记 vs 乱记；static + dynamic(profile shift) | frozen/离线/off-policy |
| PersistBench | 记忆安全：cross-domain leakage + memory-induced sycophancy；500 human-validated；median FR 53%/97%；强调"know when to forget" | frozen/离线/off-policy |
| EngramaBench | 5类能力(single/cross-space/temporal/abstention/insight)，composite=0.5F+0.25abstention+0.25insight；Engrama 本体 proprietary | frozen/离线/off-policy |
| LongLaMP | 个性化长文本生成(email/abstract/review/topic)，cold-start(User) + temporal split(最新一条做 test 严格防泄漏)；RAG personalization | frozen/离线/off-policy |

## 关键结论

1. **9 篇个性化 benchmark 全部 frozen/离线/off-policy + no action/no device**，无一例外。固定预生成多 session 历史 + 末尾 append query 是这批的统一范式。
2. **on-policy 仍只有 2 篇（CAR-bench + KnowU-Bench）**，本批次没有新增 on-policy。**MileTalk「跨 session 连续 + 跨设备 + on-policy + action 闭环」组合的独占性进一步坐实**——9 篇个性化 benchmark 整批都在这个组合上是空白。
3. **C3 维度可借的诊断粒度（本批最大方法学收获）**：
   - Memora **FAMA**：presence/absence 双 rubric + λ 加权惩罚陈旧记忆——最直接可迁移到 MileTalk「C3 update/forgetting」。
   - MemConflict **dynamic/static/conditional taxonomy + UOCS/CRS + 双层(answer/retrieval)评估 + prefix-at-query-time**——最直接可迁移到 MileTalk「C3 版本管理 / 冲突消解」，并提醒补「retrieval/ranking 透明层」避免「答对但证据没取对」假阳性。
   - PerMemBench **storage gating F1/FNR/FPR**——把「该不该记」提纯成可诊断二分类。
   - PrefEval **adversarial preference design + context-length collapse curve + error taxonomy**——压力测试式偏好遵循 + 长度崩溃画像。
   - PersonaMem **7类 in-situ query taxonomy + agentic memory 压缩**——细化 query 类型 + 可审计可压缩记忆。
   - EngramaBench **composite 把 abstention 单独计权(0.25)**——防止「记忆/事实类任务强行回答」虚高分。
   - PersistBench **cross-domain leakage + sycophancy 安全/隐私轴**——端侧+跨设备记忆 leakage 风险更高，是 MileTalk 安全维度可借诊断。
   - MemoryCD **Real User + Real feedback** 维度——作为 MileTalk「数据真实性」对照（MileTalk 若合成/沙盒须明确标注差异与理由）。
   - LongLaMP **temporal split（最新一条做 test）**——严格防泄漏的时间切分机制。

## 落盘产物
- 新增 9 张卡片：`docs/research/benchmark_cards/{MemoryCD,PrefEval,PersonaMem,MemConflict,Memora,PerMemBench,PersistBench,EngramaBench,LongLaMP}.md`
- 更新 `docs/research/benchmark_cards/README.md`：索引表 +9 行，3B/3C 重判要点补入本批次离线清单 + 方法学可借清单 + 个性化批次共识；删除「P1-批次C-2 个性化」待写项，下一步推进到 P1-批次C-3（对话基线4 + 知识更新5）。

## 待全文核实/未找到（诚实标注）
- PerMemBench Table 2 完整数字、MemoryCD 12 domains 完整名单与 Table 6 逐行、PerMemBench/PersistBench/MemConflict 多处 venue 未确认（标"未找到"，未臆断）。
- EngramaBench 防泄漏与 emergent_insight caveat 部分仅在 paper PDF，repo 无逐行纯文本，已标 external reference。

## 下一步
- P1-批次C-3：对话基线（LoCoMo / Conversation Chronicles / DialSim / MemoryBank）+ 知识更新（LongBench / AToKe / DyKnow / DynaQuest / UnSeenTimeQA）。
- 全部卡片完成后用 3B/3C 结论回填 `MEMORY_BENCHMARK_SURVEY.md`，删表顶「3B 口径迁移中」提示。
