# 英文化迁移：纯虚构英文世界全栈切换

## 承接关系

- 前置调研与决策：`agent_log/discovery/2026-06-11-1349-toolset-privacy-c6-redteam-audit.md`（三关注点审计与红队发现，其中诊断了 zh 词库污染/跨城区名重复问题）
- 本文新增内容：上述调研只回答了"为什么要切英文 + 词库怎么坏的"；本文记录**实际执行**——14 虚构英文城市的全栈迁移（世界生成器、城市注册表、时间解析、静态数据池、benchmark 数据再生、测试、文档）及其验证结果。

## 任务摘要

- 请求：按用户调研给出的 6 步顺序执行中文→英文全栈迁移（ICLR 2027 投稿决定：英文单语 + 纯虚构命名防预训练污染）。
- 执行方式：6 个并行 subagent 分工（词库+生成器 / 城市消费方 / time_utils / 静态数据池 / benchmark 再生 / 测试迁移），主会话负责契约定义、调度、缝合与 review。

## 关键契约（后续开发必须遵守）

- 14 虚构城市（slug=小写名）：Bramleigh / Costermere / Aldermere / Veldpost / Marrowden / Pellmont（6 主城 = `SUPPORTED_SLUGS`）+ Thornwick / Caldwater / Sedgemoor / Hollantry / Wrenfield / Ostmere / Quillborough / Larkholt（8 老家城）
- `CityInfo.name_zh` → `CityInfo.name`；`CITY_REGISTRY` 以 slug 为 key；`resolve_city` 接受英文名/slug，大小写不敏感，不再接受中文
- 地址格式：`"{number} {RoadName}, {DistrictName} District, {CityName}"`；`poi.district` 存完整 `"{Stem} District"` 形式
- 车品牌：仅用 `en_lexicon.yaml` 的 8 个虚构品牌（Veltrix/Strandive/Aurorra/Quintor/Vorenza/Halcyne/Driveln/Junipeer）；`answer_compiler` 靠 `car_brand in car_model` 子串匹配
- 唤醒词/助手名：`"Hey Mibi."` / "Mibi"（schedule_recall 固定模板 `"schedule_recall: You wake up Mibi"`）
- 相对时间解析（time_utils）只支持离散日表达：today / tomorrow / the day after tomorrow / yesterday / the day before yesterday / this|next|last {weekday} / in N days / N days ago；周一为一周起始，语义与原中文版逐一对齐
- `GENERATOR_VERSION` 1.0.0 → 2.0.0；词库与 `CITY_REGISTRY` 插入顺序均属确定性契约（`_make_districts` 按城市序号切分 stems 池，重排城市会变 hash）
- 性别枚举 `Literal["male","female"]`；学校类型 Kindergarten / Primary School / Middle School / High School
- LLM-facing 字符串（工具 docstring、error/suggestion 返回、产物 name/description）必须英文；日志与代码注释可中文

## 变更文件（按层）

- 世界层：`miletalk/world/{schema,generator,__init__}.py`、`data/world/lexicons/en_lexicon.yaml`（新建，road_stems 69 / district_stems 173）、`data/world/<14 slug>/`（重新生成，旧中文城市目录删除）
- 消费方：`miletalk/core/{address_provider,sandbox_map,map_provider,models,navigation_state,tools_navigation,tools_runtime,tools_vehicle,tools_communication,memorytools,time_utils}.py`、`miletalk/evaluation/{scheduler,testcase_allocator,workload}.py`、`miletalk/evaluation/agents/{profile_generator,screenwriter,location_planner,user}.py`、`miletalk/evaluation/pipeline/navigation_runtime.py`、`miletalk/evaluation/benchmark/profiles.py`、`scripts/run_eval.py`
- 语言基础设施：`miletalk/i18n.py`（单 en 表）、`miletalk/configs/paths.py`（去语言路由）、`miletalk/configs/language.py` **已删除**（连同 `configs/__init__` 的 LANGUAGE 导出）、`prompts/zh/` 整目录删除（29 文件）、`miletalk/assistants/{carmenta/assistant,rag/retriever,rag/chunking}.py`（CJK 逻辑移除）
- 数据：`data/{scenarios,topics,preference_topic,procedural_topic,schedule_answer_pool,conditions}.yaml`（英文重写，条目数与 key 集合验证一致）、`data/benchmark/` 全 7 文件（profiles p001–p010 LLM 重生成并逐条质检后**冻结**）
- 测试：10 个测试文件英文化，`tests/core/test_prompt_contracts.py` 等
- 文档：`AGENTS.md` / `Claude.md` / `docs/{ARCHITECTURE,CONFIGURATION_GUIDE,AGENT_WORKFLOW,PROMPT_ROUTING}.md` 同步去除 zh 双语口径

## 验证

- 世界生成确定性：14 城两次生成字节级一致；5064 POI 地址/区/路名三方一致性 0 违例；跨城区名重复 **0**
- `benchmark-build --benchmark-profile p008 --profile smoke --audit`：Auditor passed=True、validation_errors=0，产物 `output/workloads/2026-06-12-17-59-29/`
- 最终 workload.json CJK 字符数 **0**
- `uv run pytest`：**319 passed**，2 failed 为迁移前已存在的 `tests/kvcache/` API 配额问题
- 路由冒烟：城内 + 跨城（"Bramleigh-Costermere Highway"）通过

## review-diff 结论

- 死代码清理：`tools_runtime._parse_days_ago_or_later`（中文正则，零调用方）已删除；`configs/language.py`（仅剩无消费方的 LANGUAGE 常量）已删除
- 残留修复：location_planner 三处 `"杭州"` fallback → `SUPPORTED_SLUGS[0]`、`"未指定"` → "Not specified"；map_provider docstring 示例
- 分层检查：world 层仅依赖 configs，无反向依赖；i18n/t() 签名未变
- 已知保留：`tools_runtime` 内部 sentinel `"未知"` 兼容旧存量数据；模块 docstring / 日志 / 注释中文按约定保留

## 剩余风险 / 后续

1. **GeoNames/GNIS 碰撞校验未做**——城市与 POI 名为尽力虚构，Sedgemoor（英格兰真实区名）、Thornwick 风险最高；这是论文 "verified zero-overlap" 声明的前置工作
2. **profiles.yaml 已冻结**——重跑 `benchmark-generate-profiles` 会得到不同内容且必须同步重写 truth_pack/answers，勿随意重生成
3. POI 电话仍是中国区号格式（0571-…）、城市中心坐标沿用真实中国城市经纬度（仅作几何种子，无语义）；论文如要求纯净可换
4. smoke 档 screenwriter 偶发 prefixed-stage contract mismatch（3 次重试用尽即失败），重跑即过
5. `rich` 被 `miletalk/presentation/_console.py` 引用但不在 pyproject dependencies（本次用 `uv pip install rich` 手装进 .venv），建议补进 manifest
6. 旧 `output/`、`data/runtime*`、`data/schedules.json` 为中文 pipeline 产物，与英文版结果不可比，只能归档
7. RAG 检索行为已因 CJK 分词移除而改变，旧 RAG baseline 分数不可与新结果对比

## 下一位接手人建议顺序

1. 先读：本文 + `data/world/lexicons/en_lexicon.yaml` 头部设计原则注释
2. 先跑：`uv run pytest -q`（预期 319 passed + 2 kvcache 配额失败）；如需端到端：`uv run python scripts/run_eval.py benchmark-build --benchmark-profile p008 --profile smoke --audit`
3. 未解决：上面"剩余风险"1–5（按序优先 GeoNames 校验）
4. 不要盲信：`data/schedules.json` 与一切 2026-06-12 之前的 `output/` 产物（旧中文世界）；smoke 档单次 build 失败先重跑再排查
