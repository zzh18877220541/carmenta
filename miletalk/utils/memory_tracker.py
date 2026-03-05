# miletalk/utils/memory_tracker.py
"""
记忆快照追踪器 - Bad Case 重放的核心组件

每个 turn 结束后查询助手当前记忆状态，检测变化并按需保存快照。
通过 hash 比较避免重复快照，大幅减少 I/O 和 API 调用开销。

用法：
    tracker = MemoryTracker(assistant, snapshot_dir)
    # 在每个 turn 结束后调用
    changed = tracker.check_and_snapshot(session_id=3, turn_id=5)
    # 回溯时查找最近快照
    path = tracker.find_nearest_snapshot(session_id=3, turn_id=4)
"""
import hashlib
import json
import logging
import threading
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple

logger = logging.getLogger(__name__)


class MemoryTracker:
    """
    按需记忆快照追踪器

    支持两种模式：
    - 外部助手（mem0/Letta）：通过 assistant.export_memories() API 获取
    - 内部助手（Carmenta）：直接读取 memory_tools._memories
    """

    def __init__(
        self,
        assistant=None,
        memory_tools=None,
        snapshot_dir: Optional[Path] = None,
        user_id: str = "miletalk_eval",
    ):
        self._assistant = assistant
        self._memory_tools = memory_tools
        self._snapshot_dir = Path(snapshot_dir) if snapshot_dir else None
        self._user_id = user_id

        self._last_hash: Optional[str] = None
        self._index: Dict[str, str] = {}
        self._lock = threading.Lock()

        if self._snapshot_dir:
            self._snapshot_dir.mkdir(parents=True, exist_ok=True)

    @property
    def index(self) -> Dict[str, str]:
        """当前快照索引的拷贝"""
        with self._lock:
            return dict(self._index)

    def restore_index(self, saved_index: Dict[str, str]):
        """从 checkpoint 恢复索引"""
        with self._lock:
            self._index.update(saved_index)

    # ========== 核心 API ==========

    def check_and_snapshot(self, session_id: int, turn_id: int) -> bool:
        """
        检测记忆变化并在需要时保存快照。

        Returns:
            True 如果记忆发生了变化并保存了新快照
        """
        memories = self._fetch_memories()
        current_hash = self._compute_hash(memories)

        if current_hash == self._last_hash:
            return False

        label = f"s{session_id}_t{turn_id}"
        saved_path = self._save_snapshot(label, memories)
        with self._lock:
            self._last_hash = current_hash
            self._index[label] = str(saved_path) if saved_path else ""
        logger.info(f"[MemoryTracker] 记忆变化检测到，已保存快照: {label}")
        return True

    def find_nearest_snapshot(
        self, session_id: int, turn_id: int
    ) -> Optional[Tuple[str, Path]]:
        """
        找到 <= 目标位置的最近快照。

        Returns:
            (label, path) 或 None
        """
        with self._lock:
            candidates = []
            for label, path_str in self._index.items():
                s, t = self._parse_label(label)
                if s is None:
                    continue
                if (s, t) <= (session_id, turn_id):
                    candidates.append(((s, t), label, path_str))

            if not candidates:
                return None
            candidates.sort(key=lambda x: x[0], reverse=True)
            _, best_label, best_path = candidates[0]
            return best_label, Path(best_path)

    def load_snapshot(self, path: Path) -> List[Dict[str, Any]]:
        """从文件加载快照"""
        if not path.exists():
            logger.warning(f"[MemoryTracker] 快照文件不存在: {path}")
            return []
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    # ========== 内部方法 ==========

    def _fetch_memories(self) -> List[Dict[str, Any]]:
        """根据助手类型获取当前记忆"""
        if self._memory_tools is not None:
            return [
                m.model_dump(mode="json")
                for m in self._memory_tools._memories.values()
            ]
        if self._assistant is not None and self._assistant.supports_memory_snapshot:
            return self._assistant.export_memories(user_id=self._user_id)
        return []

    @staticmethod
    def _compute_hash(memories: List[Dict[str, Any]]) -> str:
        """对记忆列表做稳定 hash（排序后序列化）"""
        try:
            stable = json.dumps(memories, sort_keys=True, ensure_ascii=False, default=str)
        except (TypeError, ValueError):
            stable = str(memories)
        return hashlib.sha256(stable.encode("utf-8")).hexdigest()

    def _save_snapshot(self, label: str, memories: List[Dict[str, Any]]) -> Optional[Path]:
        """保存快照到 JSON 文件"""
        if not self._snapshot_dir:
            return None
        path = self._snapshot_dir / f"{label}.json"
        with open(path, "w", encoding="utf-8") as f:
            json.dump(memories, f, ensure_ascii=False, indent=2)
        return path

    @staticmethod
    def _parse_label(label: str) -> Tuple[Optional[int], Optional[int]]:
        """解析 's3_t5' 格式的标签"""
        try:
            parts = label.split("_")
            s = int(parts[0][1:])
            t = int(parts[1][1:])
            return s, t
        except (IndexError, ValueError):
            return None, None
