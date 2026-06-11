# on-policy 记忆评测广覆盖扫描：修正「只有 4 篇」的偏低结论

- 时间：2026-06-01 03:00（Asia/Shanghai）
- 类型：外部调研（5 路并行广扫 + 4 路精读核实）
- 触发：用户质疑「on-policy 只有这么点吗？」——承认此前「4 篇」不可信（原横扫 `bg_67acfc65` fallback 模型空返回，重做 `bg_a8280148` 只实锤 4 个已知候选未广扫）
- 口径：严格对话 user-language on-policy（评测时 user 下一句据被测 agent 输出生成）；范围限定记忆/长期个性化专项 benchmark

## 背景：为什么之前偏少
1. 横扫任务事故：原 `bg_67acfc65` 三次重试落 fallback `gpt-5.4-nano` 返回空内容；重做的 `bg_a8280148` 只聚焦引用网络点名的 4 个候选，未做广覆盖。
2. 样本偏差：已精读 44 篇以个性化/对话类为主（天然 off-policy 回放），on-policy user-sim 高发区（proactive、tool-use、中文圈、企业工作流）采样不足。

## 5 路广扫结果
| 路 | 范围 | 结论 |
|---|---|---|
| A 对话记忆(bg_a89aa103) | LoCoMo/MemoryBank/MSC/ConvChronicles/MemoryAgentBench/LongMemEval-V2 | **全部 off-policy**(代码级证据);传统对话记忆 benchmark 无一 on-policy |
| B 个性化(bg_fb70e1d2) | PersonaMem/PrefEval/Memora/MemConflict/MemoryCD/PerMemBench | 多数 off-policy;**新发现 PERMA on-policy** |
| C agent+user-sim(bg_771a6725) | MemGym/MemoryArena/EMemBench/MemGround/RealUserSim | **新发现 STATE-Bench(代码实锤 on-policy)**;tau2-bench 本体应单列;EMemBench/MemGround/MemoryArena=env-loop非对话 |
| D proactive(bg_c6b42c2c) | π-Bench/PERMA/Pare/VitaBench2.0/MemCog/ENPMR/STEM/ProAgent | **新发现 π-Bench、PERMA、Pare-Bench on-policy**;多数 proactive-memory(MemCog/ENPMR/STEM/ProAgent)其实 off-policy |
| E 中文/车载端侧(bg_e134745f) | LifeSim/PAL-Bench/VehicleMemBench/MemHome/SimuHome/PersonalHomeBench/HomeBench | **新发现 LifeSim-Eval、PAL-Bench(中文)on-policy**;车载/IoT(VehicleMemBench/MemHome/SimuHome等)全 off-policy |

## 修正结论：on-policy 远不止 4 个
### 此前已确认 4 个
CAR-bench、KnowU-Bench、AMemGym、MemGym(τ²-bench track)

### 本轮新增（按证据强度分级）
| 新增 | 链接 | 证据强度 | 记忆专项? | 跨session | 跨设备 | 状态 |
|---|---|---|---|---|---|---|
| PERMA | arXiv:2603.23231 | quoted(双路确认:B+D) | 是(persona/偏好) | 是 | 否 | 精读中 bg_5314bffc |
| STATE-Bench | github.com/microsoft/STATE-Bench | **代码级实锤** | 部分(企业工作流+learning track) | 部分 | 否 | 精读中 bg_db068c8a |
| π-Bench | arXiv:2605.14678 | quoted(项目页) | 是(proactive PA+persistent state) | 是 | 否 | 精读中 bg_1eb8363f |
| Pare-Bench | arXiv:2604.00842 | quoted | 偏proactive环境(非纯记忆) | 部分 | 否 | 待定(边界) |
| PAL-Bench | arXiv:2511.13410(AAAI2026) | 摘要级(中文) | 是(中文multi-session) | 是 | 否 | 核实中 bg_85fa7181 |
| LifeSim-Eval | arXiv:2603.12152 | 摘要级(中文) | 是(中文个性化) | 倾向是 | 否 | 核实中 bg_85fa7181 |
| tau2-bench(本体) | github.com/sierra-research/tau2-bench | 代码级 | tool-use(非记忆) | 否 | 否 | 旁证;MemGym τ² 底座 |

### 重新计数
- **对话 user-language on-policy（严口径，记忆/个性化专项）**：4(已知) + PERMA/π-Bench/PAL-Bench/LifeSim(待核实定级) ≈ **7-8 个**，比原「4」显著多。
- **env-loop on-policy（宽口径，非对话）**：MemGym(非τ²轨)/MemoryArena/EMemBench/MemGround——另一类，不进 3C 对话 on-policy 列。
- **tool-use on-policy 旁证**：tau2-bench/STATE-Bench/SalesSim/RealUserSim（非记忆专项，作 user-sim 方法学参照）。

## 关键结论：跨设备仍全场空白 → MileTalk 独占性核心壁垒不变
**5 路广扫 + 此前所有调研，没有任何一个工作把「跨设备一致性」（同一用户手机↔车机↔音箱记忆迁移/一致）作为核心评测维度**（智能家居的「多设备」是同环境多设备控制，非跨设备记忆迁移）。
- on-policy 不再独占（PERMA/π-Bench 等都 on-policy+跨session）。
- **但「on-policy + 跨设备 + action + 车载」四元仍独占**：新增的 on-policy 全无跨设备。
- MileTalk 差异化叙事须从「on-policy 稀缺」**调整为「跨设备 + on-policy + action 的车载组合」**——单靠 on-policy 已不足以支撑独占主张。π-Bench（proactive+跨session+on-policy）是最接近的威胁，缺的正是跨设备。

## 各路「未找到/待核实」诚实标注
- A 路：DialSim/PerLTQA/RealTalk/LongMemEval原版/MSC衍生——GitHub 连接不稳，未拿到评测协议，标未找到（不臆断）。
- B 路：PersonaMem-v2/LaMP系/conversational rec——检索限额未完成，待补。
- PAL-Bench/LifeSim：仅摘要级，bg_85fa7181 核实中，未达 quoted 不入库。

## 落盘产物（本轮 + 后续）
- 本 discovery 记录 + 更新 discovery.md 索引。
- 索引 README：on-policy 名单从 4 纠正为扩充名单（标证据强度），重写 MileTalk 独占性论述（跨设备核心壁垒）。
- 精读完成后补卡片：PERMA / STATE-Bench / π-Bench（+ PAL-Bench/LifeSim 若核实够格）。

## 下一步
- 收 4 路精读/核实结果（bg_5314bffc / bg_db068c8a / bg_1eb8363f / bg_85fa7181），落盘定型卡片 + 定 on-policy 名单终值。→ **已完成，见下「精读核实终值」**。
- 回填大表 on-policy 计数。

## 精读核实终值（4 路精读，2026-06-01 04:00，代码/全文实锤）
| 工作 | on-policy 坐实 | 证据强度 | 跨session | 跨设备 | 记忆专项 | 卡片 |
|---|---|---|---|---|---|---|
| PERMA | ✅ | 代码+论文 quoted | 是 | 否 | 是(事件驱动偏好) | PERMA.md |
| π-Bench | ✅(协议化披露) | 代码+论文 quoted | 是(workspace+depends_on) | **否** | 是(proactive PA) | Pi-Bench.md |
| STATE-Bench | ✅ | 代码级实锤 | 部分(per-run隔离) | 否 | **弱**(企业workflow,记忆=procedural learnings) | STATE-Bench.md(旁证) |
| PAL-Bench/Mem-PAL | ✅ | 代码实锤+论文 quoted | 是 | 未找到 | 是(中文multi-session) | PAL-Bench.md(余维待全文) |
| LifeSim-Eval | ✅ | 代码实锤(论文anchor待补) | 部分(event序列) | 未找到 | 是(中文长程) | LifeSim.md(余维待全文) |

### on-policy 名单终值：9 个
- 记忆/个性化专项(8)：CAR-bench、KnowU-Bench、AMemGym、MemGym(τ²)、PERMA、π-Bench、PAL-Bench、LifeSim-Eval
- 旁证(1,记忆度弱)：STATE-Bench
- 方法学旁证(非记忆,未入库)：tau2-bench、RealUserSim、SalesSim

### 关键定论
- **「on-policy 稀缺」彻底证伪**：从误判的 4 个 → 核实终值 9 个。原 4 偏低根因=横扫任务 fallback 空返回 + 重做只实锤已知候选。
- **传统对话记忆 benchmark 全 off-policy**（LoCoMo/MemoryBank/MSC/ConvChronicles/MemoryAgentBench/LongMemEval-V2，代码级核实）；on-policy 高发区=proactive+个性化+中文圈+tool-use。
- **跨设备仍 9 个全空**：MileTalk 唯一硬核壁垒=「跨设备」。独占组合定稿=「跨设备+on-policy+action+车载长期记忆」。差异化叙事**以跨设备为锚**，停用「on-policy 稀缺」。
- **最高威胁 π-Bench**（proactive+跨session+on-policy+action，仅缺跨设备），related work 必收并正面区分；次级 PERMA（缺 action+跨设备）。
- 落盘 5 张卡片 + 索引表 +5 行 + on-policy 名单段定终值 9 个。
- 余项：PAL-Bench/LifeSim 的 data规模/指标/baseline/是否 action 标待全文核实（on-policy 与中文 multi-session 已坐实，未臆断其余）。
