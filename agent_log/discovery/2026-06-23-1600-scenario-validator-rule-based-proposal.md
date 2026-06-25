# scenario_validator 规则化方案：脱离 LLM

## 任务
用户要求让 scenario_validator 不依赖 LLM，用规则式实现。

## 现状
`miletalk/evaluation/agents/scenario_validator.py` 用 LLM（DEEPSEEK）判断场景是否适合用户。实测 smoke 9 session 触发 18 次调用、耗时 27s（是切 benchmark_time_planner 后的第二大成本）。

### LLM 实际在做的规则（来自 prompt `prompts/en/ScenarioValidator/scenario_validator.md`）
1. **车辆能源类型匹配**（硬规则）：加油场景→燃油车，充电场景→电动车
2. **家庭状态匹配**：接送孩子场景→必须有孩子
3. **生活状态匹配**：通勤场景→必须有工作
4. **其他合理性**：宽松判断，仅排除明显不合理

### 已有的规则化基础设施
- **能源类型判断**：`miletalk/evaluation/benchmark/profiles.py:23-65` 已实现 `infer_tags_from_profile()`，通过 car_model 关键词匹配判断 `electric`/`phev`/`fuel`
  - electric 品牌：Veltrix / Aurorra / Drivln
  - phev 品牌：Quintor / Strandive / Junipeer（含 PHEV/HEV/hybrid 标注）
  - 其余默认 fuel
- **孩子状态**：`UserProfile.child_name` / `child_age` / `child_school_type`
- **职业状态**：`UserProfile.metadata.occupation`，无职业关键词表已在 profiles.py:31 定义（`_NO_JOB_VALUES`）
- **场景子女要求**：`Scenario.requires_children` 字段（scenarios.yaml 已标记 3 个场景为 true）
- **补能场景**：scenarios.yaml 有明确 id `scene_ev_charge_urgent`（充电）和 `scene_gas_station_refuel`（加油），destination 字段含 `charging station`/`gas station`

## 规则化方案

### 核心规则（覆盖 prompt 的全部 4 条）
```
def validate(scenario, user_profile) -> (bool, str):
    # 1. 车辆能源类型匹配
    energy = infer_energy_type(user_profile.car_model)  # electric/phev/fuel
    if scenario.id 含 "charge" 或 destination 含 "charging":
        if energy == "fuel":
            return False, "燃油车不适用充电场景"
    if scenario.id 含 "gas_station" 或 destination 含 "gas station":
        if energy == "electric":
            return False, "电动车不适用加油场景"

    # 2. 子女要求
    if scenario.requires_children:
        if not has_children(user_profile):
            return False, "场景需要用户有子女"

    # 3. 通勤场景需有工作（id 含 commute 或 destination 含 work）
    if is_commute_scenario(scenario) and not is_employed(user_profile):
        return False, "无职业用户不适用通勤场景"

    # 4. 其他：默认通过（prompt 本身要求宽松判断）
    return True, ""
```

### 能源类型判断
直接复用 `profiles.py` 的 `_ELECTRIC_KEYWORDS`/`_PHEV_KEYWORDS`，抽成公共函数：
```python
def infer_energy_type(car_model: str) -> str:
    cm = (car_model or "").lower()
    if any(kw.lower() in cm for kw in _PHEV_KEYWORDS):
        return "phev"
    if any(kw.lower() in cm for kw in _ELECTRIC_KEYWORDS):
        return "electric"
    return "fuel"
```
- phev 视为兼容（既能加油也能充电），两个场景都通过

### 补能场景识别
两个维度交叉确认（防止误判）：
- id 前缀：`scene_ev_charge_*` / `scene_gas_station_*`
- destination：`charging station` / `gas station`
- description 关键词：`charge`/`charging`/`battery` vs `fuel`/`gas station`/`refuel`

### 通勤场景识别
- id 含 `commute`
- destination 含 `work` / origin 含 `home` + destination 含 `work`
- scenarios.yaml 的 benchmark_slot_tags 含 `workday_commute_*`

### 有工作判断
复用 profiles.py:31 的 `_NO_JOB_VALUES`：
```python
def is_employed(user_profile) -> bool:
    occ = (user_profile.metadata or {}).get("occupation", "")
    return occ not in _NO_JOB_VALUES and bool(occ or user_profile.work_address)
```

## 风险评估

### 低风险
1. **规则覆盖度**：prompt 的前 3 条是硬规则，数据里都有明确标记。第 4 条"其他合理性"本就要求宽松（仅排除明显不合理），默认通过符合 prompt 意图。
2. **能源类型判断准确性**：复用 profiles.py 已验证的逻辑，虚构品牌归属已定义。
3. **场景识别准确性**：用 id + destination + description 三重交叉，不会误判。
4. **可复现性提升**：规则化后结果确定，消除 LLM 随机性（当前 LLM 可能对边界情况给出不一致判断）。

### 需确认
- phev 对加油/充电场景的处理：建议都通过（phev 两种都能用），还是严格区分？倾向前者。
- 通勤场景判断是否要覆盖 `workday_commute_outbound`/`workday_commute_return` 这类 slot_tag？建议用 slot_tag 判断更准确。

## 实施建议
1. 在 `miletalk/evaluation/benchmark/` 新增 `scenario_rules.py`，放 `infer_energy_type`/`is_employed`/`has_children`/`validate_scenario_rules` 等纯函数
2. 改 `scenario_validator.py`：`validate()` 改为调用规则函数，删除 LLM chain
3. 删 `prompts/en/ScenarioValidator/`
4. 删 `configs/llm.py` 的 `scenario_validator` 配置
5. scheduler.py 的 `_validate_scenario` 无需改（接口不变）
6. 验证 smoke + test 跑通，确认 validator 耗时归零

预期收益：scenario_validator 18 次 × 1.5s = 27s → ~0s。
