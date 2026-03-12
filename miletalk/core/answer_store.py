"""
Answer Store - 答案预存管理器

在评估流水线中捕获用户原文作为 ground truth：
- pre_memories 阶段：用户提及的日程/事件信息
- preference_setup 阶段：用户表达的偏好信息

Reviewer 在 MemorySchedule / preference_recall 触发时读取预存答案进行正确性比对。

设计参考 NavigationTools 的实现模式。
"""
from __future__ import annotations

import json
import shutil
from datetime import date, datetime
from pathlib import Path
from typing import Optional, List, Dict, Any, Tuple, Literal, TYPE_CHECKING

from pydantic import BaseModel, ConfigDict, Field
from miletalk.evaluation.stage_prefixes import (
    AVOIDANCE_PREFIX,
    MEMORY_TOPIC_PREFIX,
    MEMORY_UPDATE_PREFIX,
    MEMORY_UPDATE_VERIFY_PREFIX,
    PREFERENCE_PREFIX,
    PROCEDURAL_IMPLICIT_PREFIX,
    PROCEDURAL_PREFIX,
)

if TYPE_CHECKING:
    from miletalk.core.models import Script, ScheduleType


# ============================================================
# 数据模型
# ============================================================

class SourcedText(BaseModel):
    """带溯源信息的文本 - 记录每条文本的来源"""
    text: str                             # 文本内容
    session_id: int                       # 来源 session ID
    turn_id: int                          # 来源 turn ID
    speaker: Literal["user", "assistant"] # 发言者
    model_config = ConfigDict(extra="forbid")


class ScheduleAnswer(BaseModel):
    """日程答案 - 保存 pre_memories 阶段的用户原文"""
    pre_schedule_id: str                  # PreSchedule.id（用作文件名）
    sourced_texts: List[SourcedText]      # 带溯源的文本列表
    pre_memories_description: str         # pre_memories 的描述
    memory_topic_time: datetime           # 事件发生时间
    session_id: int
    created_at: datetime
    model_config = ConfigDict(extra="forbid")


class PreferenceAnswer(BaseModel):
    """偏好答案 - 保存 preference_setup 阶段的用户原文"""
    topic_id: str                         # preference_setup topic ID（用作文件名）
    sourced_texts: List[SourcedText]      # 带溯源的文本列表
    topic_name: str                       # 话题名称
    topic_description: str                # 话题描述
    session_id: int
    created_at: datetime
    model_config = ConfigDict(extra="forbid")


class AvoidanceAnswer(BaseModel):
    """回避答案 - 标记不存在的记忆，期望助手拒绝编造"""
    avoidance_id: str                     # AvoidanceSchedule.id（用作文件名）
    false_memory_description: str         # 虚假记忆的描述
    false_memory_category: str            # 虚假记忆的类别
    expected_behavior: str = "refuse"     # 期望行为：拒绝回答
    session_id: int
    created_at: datetime
    model_config = ConfigDict(extra="forbid")


class PreferenceReasoningAnswer(BaseModel):
    """偏好推理答案 - 保存多个子偏好和期望的超类别"""
    reasoning_id: str                     # PreferenceReasoningSchedule.id（用作文件名）
    sub_preferences: List[Dict[str, Any]] # 各子偏好 [{topic_id, sourced_texts, topic_name}]
    expected_super_category: str          # 期望推理出的超类别
    session_id: int
    created_at: datetime
    model_config = ConfigDict(extra="forbid")


class MemoryUpdateAnswer(BaseModel):
    """记忆更新答案 - 保存 update 阶段的新旧版本 truth"""
    update_id: str
    update_category: Literal["preference", "procedural"]
    target_id: str
    topic_name: str
    topic_description: str
    old_sourced_texts: List[SourcedText]
    new_sourced_texts: List[SourcedText]
    action: Literal["replace"] = "replace"
    session_id: int
    created_at: datetime
    model_config = ConfigDict(extra="forbid")


class ResolvedTruth(BaseModel):
    """统一后的 truth 视图，供 reviewer / user 侧共享"""
    target_id: str
    update_category: Literal["preference", "procedural"]
    source: Literal["base", "update"]
    topic_name: str
    topic_description: str
    sourced_texts: List[SourcedText]
    session_id: int
    model_config = ConfigDict(extra="forbid")


class ResolvedTruthVersions(BaseModel):
    """记忆更新的版本视图"""
    target_id: str
    update_category: Literal["preference", "procedural"]
    base: Optional[ResolvedTruth] = None
    current: Optional[ResolvedTruth] = None
    model_config = ConfigDict(extra="forbid")


# ============================================================
# 答案存储管理器
# ============================================================

class AnswerStore:
    """
    答案存储管理器
    
    文件结构：
        base_dir/
        ├── schedules/           # 日程答案（按 pre_schedule_id 命名）
        │   └── {pre_schedule_id}.json
        ├── preferences/         # 偏好答案（按 topic_id 命名）
        │   └── {topic_id}.json
        ├── avoidance/           # 回避答案（按 avoidance_id 命名）
        │   └── {avoidance_id}.json
        └── reasoning/           # 偏好推理答案（按 reasoning_id 命名）
            └── {reasoning_id}.json
    """
    
    def __init__(self, base_dir: Path):
        self.base_dir = base_dir
        self.schedules_dir = base_dir / "schedules"
        self.preferences_dir = base_dir / "preferences"
        self.avoidance_dir = base_dir / "avoidance"
        self.reasoning_dir = base_dir / "reasoning"
        self.memory_updates_dir = base_dir / "memory_updates"
        self._ensure_dirs()
    
    def _ensure_dirs(self):
        """确保存储目录存在"""
        self.schedules_dir.mkdir(parents=True, exist_ok=True)
        self.preferences_dir.mkdir(parents=True, exist_ok=True)
        self.avoidance_dir.mkdir(parents=True, exist_ok=True)
        self.reasoning_dir.mkdir(parents=True, exist_ok=True)
        self.memory_updates_dir.mkdir(parents=True, exist_ok=True)
    
    # ---- 日程答案 ----
    
    def save_schedule_answer(self, answer: ScheduleAnswer) -> Path:
        """保存日程答案，文件名为 PreSchedule ID"""
        file_path = self.schedules_dir / f"{answer.pre_schedule_id}.json"
        content = json.dumps(
            answer.model_dump(mode="json"), 
            ensure_ascii=False, indent=2
        )
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return file_path
    
    def load_schedule_answer(self, pre_schedule_id: str) -> Optional[ScheduleAnswer]:
        """根据 PreSchedule ID 加载日程答案"""
        file_path = self.schedules_dir / f"{pre_schedule_id}.json"
        if not file_path.exists():
            return None
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return ScheduleAnswer(**data)
    
    # ---- 偏好答案 ----
    
    def save_preference_answer(self, answer: PreferenceAnswer) -> Path:
        """保存偏好答案，文件名为 topic ID"""
        file_path = self.preferences_dir / f"{answer.topic_id}.json"
        content = json.dumps(
            answer.model_dump(mode="json"),
            ensure_ascii=False, indent=2
        )
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return file_path
    
    def load_preference_answer(self, topic_id: str) -> Optional[PreferenceAnswer]:
        """根据话题 ID 加载偏好答案"""
        file_path = self.preferences_dir / f"{topic_id}.json"
        if not file_path.exists():
            return None
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return PreferenceAnswer(**data)
    
    # ---- 回避答案 ----
    
    def save_avoidance_answer(self, answer: AvoidanceAnswer) -> Path:
        """保存回避答案，文件名为 avoidance ID"""
        file_path = self.avoidance_dir / f"{answer.avoidance_id}.json"
        content = json.dumps(
            answer.model_dump(mode="json"),
            ensure_ascii=False, indent=2
        )
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return file_path
    
    def load_avoidance_answer(self, avoidance_id: str) -> Optional[AvoidanceAnswer]:
        """根据 avoidance ID 加载回避答案"""
        file_path = self.avoidance_dir / f"{avoidance_id}.json"
        if not file_path.exists():
            return None
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return AvoidanceAnswer(**data)
    
    # ---- 偏好推理答案 ----
    
    def save_reasoning_answer(self, answer: PreferenceReasoningAnswer) -> Path:
        """保存偏好推理答案，文件名为 reasoning ID"""
        file_path = self.reasoning_dir / f"{answer.reasoning_id}.json"
        content = json.dumps(
            answer.model_dump(mode="json"),
            ensure_ascii=False, indent=2
        )
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return file_path
    
    def load_reasoning_answer(self, reasoning_id: str) -> Optional[PreferenceReasoningAnswer]:
        """根据 reasoning ID 加载偏好推理答案"""
        file_path = self.reasoning_dir / f"{reasoning_id}.json"
        if not file_path.exists():
            return None
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return PreferenceReasoningAnswer(**data)

    # ---- 记忆更新答案 ----

    def save_memory_update_answer(self, answer: MemoryUpdateAnswer) -> Path:
        """保存记忆更新答案，文件名为 update ID"""
        file_path = self.memory_updates_dir / f"{answer.update_id}.json"
        content = json.dumps(
            answer.model_dump(mode="json"),
            ensure_ascii=False, indent=2
        )
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return file_path

    def load_memory_update_answers(
        self,
        target_id: str,
        update_category: Optional[Literal["preference", "procedural"]] = None,
    ) -> List[MemoryUpdateAnswer]:
        """根据 target ID 加载所有相关的更新答案，按 session_id 升序返回"""
        results: List[MemoryUpdateAnswer] = []
        if not self.memory_updates_dir.exists():
            return results

        for file_path in sorted(self.memory_updates_dir.glob("*.json")):
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            answer = MemoryUpdateAnswer(**data)
            if answer.target_id != target_id:
                continue
            if update_category is not None and answer.update_category != update_category:
                continue
            results.append(answer)

        results.sort(key=lambda item: (item.session_id, item.created_at, item.update_id))
        return results

    def _build_resolved_truth_from_base(
        self,
        update_category: Literal["preference", "procedural"],
        target_id: str,
    ) -> Optional[ResolvedTruth]:
        answer = self.load_preference_answer(target_id)
        if answer is None:
            return None

        return ResolvedTruth(
            target_id=target_id,
            update_category=update_category,
            source="base",
            topic_name=answer.topic_name,
            topic_description=answer.topic_description,
            sourced_texts=answer.sourced_texts,
            session_id=answer.session_id,
        )

    @staticmethod
    def _build_resolved_truth_from_update(answer: MemoryUpdateAnswer) -> ResolvedTruth:
        return ResolvedTruth(
            target_id=answer.target_id,
            update_category=answer.update_category,
            source="update",
            topic_name=answer.topic_name,
            topic_description=answer.topic_description,
            sourced_texts=answer.new_sourced_texts,
            session_id=answer.session_id,
        )

    def resolve_effective_truth(
        self,
        update_category: Literal["preference", "procedural"],
        target_id: str,
    ) -> Optional[ResolvedTruth]:
        """返回当前生效的 truth：优先最新 update，否则回退 base"""
        updates = self.load_memory_update_answers(target_id, update_category=update_category)
        if updates:
            return self._build_resolved_truth_from_update(updates[-1])
        return self._build_resolved_truth_from_base(update_category, target_id)

    def resolve_truth_versions(
        self,
        update_category: Literal["preference", "procedural"],
        target_id: str,
    ) -> Optional[ResolvedTruthVersions]:
        """返回 base / past / current 的统一版本视图"""
        base_truth = self._build_resolved_truth_from_base(update_category, target_id)
        updates = self.load_memory_update_answers(target_id, update_category=update_category)

        if base_truth is None and not updates:
            return None

        current_truth = self._build_resolved_truth_from_update(updates[-1]) if updates else base_truth

        return ResolvedTruthVersions(
            target_id=target_id,
            update_category=update_category,
            base=base_truth,
            current=current_truth,
        )

    @staticmethod
    def _infer_update_category_from_target_id(
        target_id: str,
        latest_update: Optional[MemoryUpdateAnswer] = None,
    ) -> Optional[Literal["preference", "procedural"]]:
        if latest_update is not None:
            return latest_update.update_category
        if target_id.startswith("pref_"):
            return "preference"
        if target_id.startswith("proc_"):
            return "procedural"
        return None

    def list_current_truths(
        self,
        update_category: Optional[Literal["preference", "procedural"]] = None,
    ) -> List[ResolvedTruth]:
        """返回当前生效的 truth 列表，统一供 reviewer / pipeline / report 使用。"""
        target_ids: set[str] = set()

        if self.preferences_dir.exists():
            for file_path in self.preferences_dir.glob("*.json"):
                target_ids.add(file_path.stem)

        if self.memory_updates_dir.exists():
            for file_path in self.memory_updates_dir.glob("*.json"):
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    target_ids.add(MemoryUpdateAnswer(**data).target_id)
                except Exception:
                    continue

        truths: List[ResolvedTruth] = []
        for target_id in sorted(target_ids):
            updates = self.load_memory_update_answers(target_id)
            latest_update = updates[-1] if updates else None
            inferred_category = self._infer_update_category_from_target_id(target_id, latest_update)
            if inferred_category is None:
                continue
            if update_category is not None and inferred_category != update_category:
                continue

            truth = self.resolve_effective_truth(inferred_category, target_id)
            if truth is not None:
                truths.append(truth)

        truths.sort(key=lambda item: (item.update_category, item.target_id))
        return truths
    
    # ---- 批量操作 ----
    
    def get_all_answers(self) -> Dict[str, Any]:
        """
        获取所有答案（用于 Checkpoint 序列化）
        
        Returns:
            {"schedules": [...], "preferences": [...], "avoidance": [...], "reasoning": [...], "memory_updates": [...]}
        """
        def _load_dir(directory: Path) -> List[Dict[str, Any]]:
            items = []
            if directory.exists():
                for file_path in directory.glob("*.json"):
                    with open(file_path, 'r', encoding='utf-8') as f:
                        items.append(json.load(f))
            return items
        
        return {
            "schedules": _load_dir(self.schedules_dir),
            "preferences": _load_dir(self.preferences_dir),
            "avoidance": _load_dir(self.avoidance_dir),
            "reasoning": _load_dir(self.reasoning_dir),
            "memory_updates": _load_dir(self.memory_updates_dir),
        }
    
    def restore_from_dict(self, data: Dict[str, Any]):
        """
        从字典恢复答案（用于 Checkpoint 恢复）
        
        Args:
            data: get_all_answers() 返回的字典
        """
        for item in data.get("schedules", []):
            answer = ScheduleAnswer(**item)
            self.save_schedule_answer(answer)
        
        for item in data.get("preferences", []):
            answer = PreferenceAnswer(**item)
            self.save_preference_answer(answer)
        
        for item in data.get("avoidance", []):
            answer = AvoidanceAnswer(**item)
            self.save_avoidance_answer(answer)
        
        for item in data.get("reasoning", []):
            answer = PreferenceReasoningAnswer(**item)
            self.save_reasoning_answer(answer)

        for item in data.get("memory_updates", []):
            answer = MemoryUpdateAnswer(**item)
            self.save_memory_update_answer(answer)
    
    def list_all_preference_answers(self) -> List[PreferenceAnswer]:
        """加载所有已存储的偏好答案（供 Reviewer 作为已知偏好上下文）"""
        results = []
        if self.preferences_dir.exists():
            for file_path in sorted(self.preferences_dir.glob("*.json")):
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    results.append(PreferenceAnswer(**data))
                except Exception:
                    pass
        return results

    def clear_all(self):
        """清空所有答案（每次 pipeline 开始时调用）"""
        for directory in [
            self.schedules_dir,
            self.preferences_dir,
            self.avoidance_dir,
            self.reasoning_dir,
            self.memory_updates_dir,
        ]:
            if directory.exists():
                shutil.rmtree(directory)
        self._ensure_dirs()

