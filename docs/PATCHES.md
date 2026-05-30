# 技术债与硬编码

## 1. Memory 脚本首阶段首轮强制唤醒词

**位置**：`miletalk/evaluation/agents/user.py`

**行为**：memory 场景的第一个 turn 不调用 LLM，直接返回唤醒词（通过 `i18n.t("wake_word")` 获取，中文"面壁同学。"/ 英文"Hey Mibi."）。

**例外**：时间冲突场景（`scene_temporal_*`）跳过纯唤醒词模板，保留带 `schedule_recall:` 前缀的冲突事件描述。

**原因**：不强制说唤醒词容易导致用户说出与记忆不符的信息。

**状态**：已从硬编码改为 i18n 国际化（2026-02-28）。

---

## 2. 导航固定地点排除

**位置**：`miletalk/evaluation/agents/screenwriter.py`（`run_navigation_schedule` 方法）

```python
FIXED_DESTINATIONS = {"家", "学校", "公司"}
valid_records = [r for r in records if r.destination not in FIXED_DESTINATIONS]
```

**原因**：用户不需要回忆"回家"、"去公司"这类日常路线。

---

## 3. ManagerAgent 输出 reason 字段双引号预处理

**位置**：`miletalk/core/memorytools.py`（`_preprocess_reason_field` 方法）

**行为**：将 reason 字段内部的双引号替换为单引号，防止 JSON 解析失败。

**原因**：LLM 输出不可控。
