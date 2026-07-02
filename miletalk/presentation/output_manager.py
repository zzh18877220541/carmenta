"""
Output Manager - 统一输出管理器

负责管理所有输出文件，与主逻辑完全解耦。

输出目录结构：
    output/yyyy-mm-dd-hh-mm-ss/
    ├── conversation.json     # 对话数据
    ├── user_profile.json     # 用户档案
    ├── script.log            # 脚本日志
    └── agents/               # Agent 提示词
        ├── user/
        │   └── user_1.md
        ├── assistant/
        │   └── assistant_1.md
        └── ...
"""

from __future__ import annotations
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any, Union
import copy
import json
import threading


class OutputManager:
    """统一输出管理器
    
    负责：
    - 创建带时间戳的输出目录
    - 保存对话和用户档案
    - 记录 Agent 提示词
    - 记录脚本日志
    
    所有方法都是线程安全的。
    
    Usage:
        output_mgr = OutputManager(base_dir="output")
        output_mgr.save_conversation(conversation)
        output_mgr.save_user_profile(user_profile)
        output_mgr.log_agent_prompt("user", 1, "prompt content")
        output_mgr.log_script(script)
    """
    
    # Agent 名称列表（用于创建目录）
    AGENT_NAMES = [
        "user",
        "assistant",
        "screenwriter",
        "director",
        "recaller",
        "manager",
        "profile_generator",
        "navigator",
        "reviewer",
    ]
    
    def __init__(
        self,
        base_dir: Union[str, Path] = "output",
        timestamp: Optional[str] = None,
        create_dirs: bool = True,
        mode: str = "run",
    ):
        """初始化输出管理器
        
        Args:
            base_dir: 输出基础目录
            timestamp: 自定义时间戳，格式 "yyyy-mm-dd-hh-mm-ss"。如果为 None，自动生成
            create_dirs: 是否立即创建目录结构
            mode: "workload" 时输出到 base_dir/workloads/；"run" 时输出到 base_dir/runs/
        """
        self._lock = threading.Lock()
        self._base_dir = Path(base_dir)
        self._mode = mode
        
        # 生成时间戳
        if timestamp is None:
            self._timestamp = datetime.now().strftime("%Y-%m-%d-%H-%M-%S")
        else:
            self._timestamp = timestamp
        
        # 输出根目录：workload 模式 -> workloads/；run 模式 -> runs/
        if mode == "workload":
            self._output_dir = self._base_dir / "workloads" / self._timestamp
        else:
            self._output_dir = self._base_dir / "runs" / self._timestamp
        
        # Agent 提示词计数器
        self._agent_counters: Dict[str, int] = {name: 0 for name in self.AGENT_NAMES}
        
        # 创建目录结构
        if create_dirs:
            self._create_directories()
    
    @property
    def output_dir(self) -> Path:
        """获取输出目录路径"""
        return self._output_dir
    
    @property
    def timestamp(self) -> str:
        """获取时间戳"""
        return self._timestamp
    
    @property
    def conversation_file(self) -> Path:
        """对话文件路径"""
        return self._output_dir / "conversation.json"
    
    @property
    def user_profile_file(self) -> Path:
        """用户档案文件路径"""
        return self._output_dir / "user_profile.json"
    
    @property
    def script_log_file(self) -> Path:
        """脚本日志文件路径"""
        return self._output_dir / "script.log"
    
    @property
    def agents_dir(self) -> Path:
        """Agent 提示词目录"""
        return self._output_dir / "agents"
    
    @property
    def reviews_file(self) -> Path:
        """评测结果文件路径"""
        return self._output_dir / "reviews.json"
    
    def _create_directories(self) -> None:
        """创建输出目录结构"""
        # 创建主输出目录
        self._output_dir.mkdir(parents=True, exist_ok=True)
        
        # 创建 agents 目录及子目录
        agents_dir = self.agents_dir
        agents_dir.mkdir(exist_ok=True)
        
        for agent_name in self.AGENT_NAMES:
            (agents_dir / agent_name).mkdir(exist_ok=True)
    
    @property
    def conversation_html_file(self) -> Path:
        """对话 HTML 报告文件路径"""
        return self._output_dir / "conversation.html"

    def save_conversation(self, conversation) -> Path:
        """保存对话到 JSON 文件，同时生成 HTML 报告
        
        Args:
            conversation: Conversation 对象
            
        Returns:
            保存的 JSON 文件路径
        """
        with self._lock:
            # 保存 JSON
            file_path = self.conversation_file
            data = conversation.model_dump(mode="json")
            with file_path.open("w", encoding="utf-8") as f:
                f.write(json.dumps(data, indent=2, ensure_ascii=False))
            
            # 同时生成 HTML 报告（如有 reviews.json 则一并嵌入）
            try:
                from miletalk.presentation.html_report import save_html_report
                reviews_data = None
                if self.reviews_file.exists():
                    import json as _json
                    reviews_data = _json.loads(self.reviews_file.read_text(encoding="utf-8"))
                save_html_report(data, self.conversation_html_file, reviews_data=reviews_data)
            except Exception:
                pass  # HTML 生成失败不影响主流程
            
            return file_path
    
    def save_user_profile(self, user_profile) -> Path:
        """保存用户档案到 JSON 文件
        
        Args:
            user_profile: UserProfile 对象
            
        Returns:
            保存的文件路径
        """
        with self._lock:
            file_path = self.user_profile_file
            with file_path.open("w", encoding="utf-8") as f:
                f.write(json.dumps(user_profile.model_dump(mode="json"), indent=2, ensure_ascii=False))
            return file_path
    
    def save_answers(self, answer_store) -> Path:
        """保存答案快照到 answers.json
        
        Args:
            answer_store: AnswerStore 实例
            
        Returns:
            保存的文件路径
        """
        with self._lock:
            file_path = self.output_dir / "answers.json"
            data = answer_store.get_all_answers()
            with file_path.open("w", encoding="utf-8") as f:
                f.write(json.dumps(data, indent=2, ensure_ascii=False))
            return file_path
    
    def save_review_results(self, review_results: Dict[int, Dict[str, Any]]) -> Path:
        """保存评测结果到 JSON 文件
        
        Args:
            review_results: 按 session_id 索引的评测结果字典
                格式: {
                    session_id: {
                        "session_id": int,
                        "scenario": str,
                        "reviews": [...],
                        "session_summary": {...}
                    }
                }
            
        Returns:
            保存的文件路径
        """
        with self._lock:
            file_path = self.reviews_file
            
            # 构建输出数据
            output_data = {
                "generated_at": datetime.now().isoformat(),
                "total_sessions": len(review_results),
                "sessions": []
            }
            
            # 按 session_id 排序
            for session_id in sorted(review_results.keys()):
                output_data["sessions"].append(review_results[session_id])
            
            # 聚合工具调用统计
            tool_stats_total = {
                "correct_calls": 0, "error_calls": 0,
                "missed_calls": 0, "tool_unavailable": 0,
                "total_tool_scenes": 0,
            }
            for session_data in output_data["sessions"]:
                summary = session_data.get("session_summary") or {}
                ts = summary.get("tool_statistics", {})
                for key in tool_stats_total:
                    tool_stats_total[key] += ts.get(key, 0)
            
            denominator = tool_stats_total["total_tool_scenes"]
            tool_stats_total["accuracy_rate"] = (
                f"{tool_stats_total['correct_calls'] / denominator * 100:.1f}%"
                if denominator > 0 else "N/A"
            )
            
            # 聚合记忆成功率（按 answer_accuracy_score 分类统计）
            memory_results = {
                "schedule_recall": {"total": 0, "correct": 0, "partial": 0, "incorrect": 0},
                "navigation_recall": {"total": 0, "correct": 0, "partial": 0, "incorrect": 0},
                "preference_recall": {"total": 0, "correct": 0, "partial": 0, "incorrect": 0},
                "preference_update": {"total": 0, "correct": 0, "partial": 0, "incorrect": 0},
                "procedural_recall_explicit": {"total": 0, "correct": 0, "partial": 0, "incorrect": 0},
                "procedural_recall_implicit": {"total": 0, "correct": 0, "partial": 0, "incorrect": 0},
                "procedural_update": {"total": 0, "correct": 0, "partial": 0, "incorrect": 0},
                "avoidance": {"total": 0, "correct": 0, "partial": 0, "incorrect": 0},
                "reasoning": {"total": 0, "correct": 0, "partial": 0, "incorrect": 0},
            }

            def _normalize_case_type(case_type: Optional[str]) -> Optional[str]:
                if case_type == "procedural_recall":
                    return "procedural_recall_explicit"
                return case_type if case_type in memory_results else None

            def _add_memory_result(mem_type: str, score_label: str) -> None:
                if mem_type not in memory_results:
                    return
                memory_results[mem_type]["total"] += 1
                if score_label == "correct":
                    memory_results[mem_type]["correct"] += 1
                elif score_label == "partially_correct":
                    memory_results[mem_type]["partial"] += 1
                elif score_label == "incorrect":
                    memory_results[mem_type]["incorrect"] += 1

            def _label_from_numeric_answer_score(score: Any) -> Optional[str]:
                if score is None:
                    return None
                try:
                    value = float(score)
                except (TypeError, ValueError):
                    return None
                if value >= 1.0:
                    return "correct"
                if value > 0.0:
                    return "partially_correct"
                return "incorrect"

            def _infer_memory_type(session_data: Dict[str, Any], summary: Dict[str, Any]) -> str:
                topics = session_data.get("script_topics", []) or []
                primary_case_type = session_data.get("primary_case_type")
                primary_capability = session_data.get("primary_capability")
                mem_result = summary.get("memory_test_result", "") or ""
                scenario_name = session_data.get("scenario", "") or ""

                if primary_case_type in memory_results:
                    return primary_case_type

                # 向后兼容旧 case_type
                if primary_case_type == "procedural_recall":
                    return "procedural_recall_explicit"

                if any(str(topic_id).startswith("pref_recall_") for topic_id in topics):
                    return "preference_recall"
                if any(str(topic_id).startswith("proc_recall_") for topic_id in topics):
                    return "procedural_recall_explicit"
                if primary_capability == "C7":
                    return "avoidance"
                if primary_capability == "C4":
                    return "reasoning"

                type_map = {
                    "preference": "preference_recall",
                    "procedural": "procedural_recall_explicit",
                    "avoidance": "avoidance",
                    "reasoning": "reasoning",
                }
                for key, val in type_map.items():
                    if key in mem_result:
                        return val

                scenario_lower = str(scenario_name).lower()
                if "回避" in scenario_name or "avoidance" in scenario_lower:
                    return "avoidance"
                if "推理" in scenario_name or "reasoning" in scenario_lower:
                    return "reasoning"
                return "schedule_recall"

            for session_data in output_data["sessions"]:
                case_scores = session_data.get("case_scores") or []
                if case_scores:
                    for case_score in case_scores:
                        mem_type = _normalize_case_type(case_score.get("primary_case_type"))
                        if not mem_type:
                            continue
                        numeric_score = (case_score.get("scores") or {}).get("answer_correctness")
                        score_label = _label_from_numeric_answer_score(numeric_score)
                        if score_label:
                            _add_memory_result(mem_type, score_label)
                    continue

                summary = session_data.get("session_summary") or {}
                acc_score = summary.get("answer_accuracy_score", "not_applicable")
                if acc_score == "not_applicable":
                    continue
                mem_type = _infer_memory_type(session_data, summary)
                
                if mem_type in memory_results:
                    _add_memory_result(mem_type, acc_score)
            
            for mem_type, stats in memory_results.items():
                total = stats["total"]
                stats["rate"] = (
                    f"{stats['correct'] / total * 100:.0f}%"
                    if total > 0 else "N/A"
                )
            
            output_data["overall_statistics"] = {
                "total_sessions_reviewed": len(review_results),
                "memory_success_rates": memory_results,
                "tool_statistics": tool_stats_total,
            }
            
            with file_path.open("w", encoding="utf-8") as f:
                f.write(json.dumps(output_data, indent=2, ensure_ascii=False))
            return file_path
    
    def save_scoring_report(self, report, case_scores=None) -> Path:
        """保存正式评分报告和审计产物

        输出三个文件：
        - scoring_report.json: 聚合报告
        - case_scores.json: 每个 case 的明细分数
        - case_annotations.json: 每个 case 的标注信息
        """
        with self._lock:
            report_data = report.model_dump(mode="json") if hasattr(report, "model_dump") else report

            # scoring_report.json
            report_path = self._output_dir / "scoring_report.json"
            with report_path.open("w", encoding="utf-8") as f:
                f.write(json.dumps(report_data, indent=2, ensure_ascii=False))

            # case_scores.json
            scores_path = self._output_dir / "case_scores.json"
            scores_data = []
            source = case_scores if case_scores is not None else report_data.get("case_scores", [])
            for cs in source:
                if hasattr(cs, "model_dump"):
                    scores_data.append(cs.model_dump(mode="json"))
                else:
                    scores_data.append(cs)
            with scores_path.open("w", encoding="utf-8") as f:
                f.write(json.dumps(scores_data, indent=2, ensure_ascii=False))

            # case_annotations.json
            annotations_path = self._output_dir / "case_annotations.json"
            annotations = []
            for cs in scores_data:
                annotations.append({
                    "case_id": cs.get("case_id"),
                    "primary_capability": cs.get("primary_capability"),
                    "primary_case_type": cs.get("primary_case_type"),
                    "content_tags": cs.get("content_tags", []),
                    "difficulty_tags": cs.get("difficulty_tags", []),
                    "scoring_dimensions": cs.get("scoring_dimensions", []),
                    "trigger_session_id": cs.get("trigger_session_id"),
                    "supporting_session_ids": cs.get("supporting_session_ids", []),
                })
            with annotations_path.open("w", encoding="utf-8") as f:
                f.write(json.dumps(annotations, indent=2, ensure_ascii=False))

            return report_path

    def log_agent_prompt(
        self,
        agent_name: str,
        prompt_content: str,
        prompt_id: Optional[int] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Path:
        """记录 Agent 提示词到 Markdown 文件
        
        Args:
            agent_name: Agent 名称（如 "user", "assistant" 等）
            prompt_content: 提示词内容
            prompt_id: 提示词 ID。如果为 None，自动递增
            metadata: 额外的元数据（会写入文件头部）
            
        Returns:
            保存的文件路径
        """
        with self._lock:
            # 验证 agent 名称
            if agent_name not in self.AGENT_NAMES:
                # 动态添加新的 agent 类型
                self.AGENT_NAMES.append(agent_name)
                self._agent_counters[agent_name] = 0
                (self.agents_dir / agent_name).mkdir(exist_ok=True)
            
            # 递增计数器
            if prompt_id is None:
                self._agent_counters[agent_name] += 1
                prompt_id = self._agent_counters[agent_name]
            
            # 构建文件路径
            file_name = f"{agent_name}_{prompt_id}.md"
            file_path = self.agents_dir / agent_name / file_name
            
            # 构建文件内容
            content_lines = []
            
            # 添加元数据头部
            content_lines.append(f"# {agent_name.title()} Prompt #{prompt_id}")
            content_lines.append("")
            content_lines.append(f"- **Agent**: {agent_name}")
            content_lines.append(f"- **ID**: {prompt_id}")
            content_lines.append(f"- **Time**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            
            if metadata:
                for key, value in metadata.items():
                    content_lines.append(f"- **{key}**: {value}")
            
            content_lines.append("")
            content_lines.append("---")
            content_lines.append("")
            content_lines.append("## Prompt Content")
            content_lines.append("")
            content_lines.append(prompt_content)
            
            # 写入文件
            with file_path.open("w", encoding="utf-8") as f:
                f.write("\n".join(content_lines))
            
            return file_path
    
    def log_script(
        self,
        script,
        script_id: Optional[int] = None,
        include_stages: bool = True,
    ) -> None:
        """记录脚本到日志文件
        
        Args:
            script: Script 对象
            script_id: 脚本 ID（用于标识）
            include_stages: 是否包含详细的 stages 信息
        """
        with self._lock:
            with self.script_log_file.open("a", encoding="utf-8") as f:
                # 分隔线
                f.write("\n" + "=" * 80 + "\n")
                
                # 基本信息
                if script_id is not None:
                    f.write(f"Script #{script_id}\n")
                f.write(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                
                # Scenario 在 schedule 中
                schedule = getattr(script, 'schedule', None)
                if schedule:
                    scenario = getattr(schedule, 'scenario', None)
                    f.write(f"Scenario: {scenario.name if scenario else 'N/A'}\n")
                    
                    # 时间信息
                    if hasattr(schedule, 'start_time') and schedule.start_time:
                        f.write(f"Start Time: {schedule.start_time}\n")
                    if hasattr(schedule, 'end_time') and schedule.end_time:
                        f.write(f"End Time: {schedule.end_time}\n")
                
                # Topics
                if hasattr(script, 'topics') and script.topics:
                    topic_ids = [getattr(t, 'id', str(t)) for t in script.topics]
                    f.write(f"Topics: {', '.join(topic_ids)}\n")
                
                f.write("-" * 40 + "\n")
                
                # Stages 详情
                if include_stages and hasattr(script, 'stages') and script.stages:
                    f.write("Stages:\n")
                    for i, stage in enumerate(script.stages, 1):
                        # stage 可能是字符串或字典对象
                        if isinstance(stage, str):
                            f.write(f"\n  [{i}] {stage}\n")
                        elif isinstance(stage, dict):
                            f.write(f"\n  [{i}] {stage.get('topic_name', 'N/A')}\n")
                            if 'topic_id' in stage:
                                f.write(f"      ID: {stage['topic_id']}\n")
                            if 'description' in stage:
                                f.write(f"      Description: {stage['description']}\n")
                            if 'goal' in stage:
                                f.write(f"      Goal: {stage['goal']}\n")
                        else:
                            desc = getattr(stage, 'description', None) or str(stage)
                            f.write(f"\n  [{i}] {desc}\n")
                
                f.write("\n")
    
    def log_raw(self, content: str, filename: str = "debug.log") -> None:
        """记录原始内容到指定文件
        
        Args:
            content: 要记录的内容
            filename: 文件名
        """
        with self._lock:
            file_path = self._output_dir / filename
            with file_path.open("a", encoding="utf-8") as f:
                f.write(content)
                f.write("\n")
    
    def get_summary(self) -> Dict[str, Any]:
        """获取输出摘要
        
        Returns:
            包含输出统计的字典
        """
        summary = {
            "output_dir": str(self._output_dir),
            "timestamp": self._timestamp,
            "files": {
                "conversation": self.conversation_file.exists(),
                "user_profile": self.user_profile_file.exists(),
                "script_log": self.script_log_file.exists(),
            },
            "agent_prompt_counts": dict(self._agent_counters),
        }
        return summary
    
    @property
    def workload_file(self) -> Path:
        """workload bundle 文件路径"""
        return self._output_dir / "workload.json"

    def save_workload(self, bundle) -> Path:
        """保存 workload bundle 到输出目录，同时生成 HTML 报告

        Args:
            bundle: WorkloadBundle 实例

        Returns:
            保存的 JSON 文件路径
        """
        with self._lock:
            json_path = bundle.save(self.workload_file)
            try:
                from miletalk.presentation.workload_report import save_workload_html
                html_path = self.workload_file.with_suffix(".html")
                bundle_data = bundle.model_dump(mode="json")
                save_workload_html(bundle_data, html_path, source_path=str(json_path))
            except Exception:
                pass
            return json_path

    def save_run_manifest(
        self,
        run_mode: str,
        assistant_type: str,
        workload_path: Optional[str] = None,
        checkpoint_parent: Optional[str] = None,
        config_snapshot: Optional[Dict[str, Any]] = None,
        benchmark_profile_id: Optional[str] = None,
        answer_bank_version: Optional[str] = None,
    ) -> Path:
        """保存 run_manifest.json 到输出目录

        Args:
            run_mode: 运行模式，如 "eval", "live-eval", "resume", "replay"
            assistant_type: 助手类型
            workload_path: 可选的 workload 路径
            checkpoint_parent: 可选的 checkpoint 父路径
            config_snapshot: 可选的 pipeline 配置快照（会被深拷贝）

        Returns:
            保存的文件路径
        """
        with self._lock:
            manifest = {
                "run_id": self._timestamp,
                "mode": run_mode,
                "assistant_type": assistant_type,
                "started_at": datetime.now().isoformat(),
                "status": "running",
            }
            if workload_path is not None:
                manifest["workload_path"] = workload_path
            if checkpoint_parent is not None:
                manifest["checkpoint_parent"] = checkpoint_parent
            if config_snapshot is not None:
                manifest["config_snapshot"] = copy.deepcopy(config_snapshot)
            if benchmark_profile_id is not None:
                manifest["benchmark_profile_id"] = benchmark_profile_id
            if answer_bank_version is not None:
                manifest["answer_bank_version"] = answer_bank_version

            file_path = self._output_dir / "run_manifest.json"
            with file_path.open("w", encoding="utf-8") as f:
                f.write(json.dumps(manifest, indent=2, ensure_ascii=False))
            return file_path

    def update_run_manifest(self, **updates: Any) -> Path:
        """增量更新 run_manifest.json，保留启动时写入的字段。"""
        with self._lock:
            file_path = self._output_dir / "run_manifest.json"
            if file_path.exists():
                try:
                    manifest = json.loads(file_path.read_text(encoding="utf-8"))
                except Exception:
                    manifest = {}
            else:
                manifest = {"run_id": self._timestamp}

            clean_updates = {key: value for key, value in updates.items() if value is not None}
            manifest.update(copy.deepcopy(clean_updates))
            if "ended_at" not in clean_updates:
                status = clean_updates.get("status")
                if status and status != "running":
                    manifest["ended_at"] = datetime.now().isoformat()

            with file_path.open("w", encoding="utf-8") as f:
                f.write(json.dumps(manifest, indent=2, ensure_ascii=False))
            return file_path

    def save_error_report(self, payload: Dict[str, Any]) -> Path:
        """保存机器可读失败信息。"""
        with self._lock:
            file_path = self._output_dir / "error.json"
            data = copy.deepcopy(payload)
            data.setdefault("created_at", datetime.now().isoformat())
            with file_path.open("w", encoding="utf-8") as f:
                f.write(json.dumps(data, indent=2, ensure_ascii=False))
            return file_path

    def __repr__(self) -> str:
        return f"OutputManager(output_dir={self._output_dir})"


# =================================================
# = Agent 提示词记录钩子
# =================================================
class AgentPromptLogger:
    """Agent 提示词记录器
    
    作为中间层，让 Agent 可以通过简单的 API 记录提示词，
    而不需要直接依赖 OutputManager。
    
    Usage:
        # 在 pipeline 初始化时设置
        prompt_logger = AgentPromptLogger(output_manager)
        
        # 在 agent 中使用
        prompt_logger.log("user", prompt_content, session_id=1, turn_id=3)
    """
    
    def __init__(self, output_manager: Optional[OutputManager] = None):
        """初始化
        
        Args:
            output_manager: 输出管理器。如果为 None，则不记录任何内容
        """
        self._output_manager = output_manager
    
    @property
    def enabled(self) -> bool:
        """是否启用记录"""
        return self._output_manager is not None
    
    def set_output_manager(self, output_manager: OutputManager) -> None:
        """设置输出管理器"""
        self._output_manager = output_manager
    
    def log(
        self,
        agent_name: str,
        prompt_content: str,
        session_id: Optional[int] = None,
        turn_id: Optional[int] = None,
        **extra_metadata,
    ) -> Optional[Path]:
        """记录 Agent 提示词
        
        Args:
            agent_name: Agent 名称
            prompt_content: 提示词内容
            session_id: 会话 ID
            turn_id: 轮次 ID
            **extra_metadata: 额外的元数据
            
        Returns:
            保存的文件路径，如果未启用则返回 None
        """
        if not self.enabled:
            return None
        
        metadata = {}
        if session_id is not None:
            metadata["Session"] = session_id
        if turn_id is not None:
            metadata["Turn"] = turn_id
        metadata.update(extra_metadata)
        
        return self._output_manager.log_agent_prompt(
            agent_name=agent_name,
            prompt_content=prompt_content,
            metadata=metadata if metadata else None,
        )


# 全局提示词记录器（默认未启用）
_global_prompt_logger = AgentPromptLogger(None)


def get_prompt_logger() -> AgentPromptLogger:
    """获取全局提示词记录器"""
    return _global_prompt_logger


def set_prompt_logger(logger: AgentPromptLogger) -> None:
    """设置全局提示词记录器"""
    global _global_prompt_logger
    _global_prompt_logger = logger


# =================================================
# = LangChain 回调 - 自动捕获提示词
# =================================================
try:
    from langchain_core.callbacks import BaseCallbackHandler
    from langchain_core.messages import BaseMessage
    from typing import List as TypingList
    
    class PromptLoggingCallback(BaseCallbackHandler):
        """LangChain 回调处理器 - 自动捕获并记录发送给 LLM 的提示词
        
        同时支持性能监控（如果启用了 MILETALK_PROFILING）
        
        Usage:
            output_manager = OutputManager(base_dir="output")
            callback = PromptLoggingCallback(output_manager, agent_name="user")
            
            # 在 chain 调用时使用
            result = chain.invoke(payload, config={"callbacks": [callback]})
        """
        
        def __init__(
            self, 
            output_manager: OutputManager,
            agent_name: str,
            session_id: Optional[int] = None,
            turn_id: Optional[int] = None,
            extra_metadata: Optional[Dict[str, Any]] = None,
        ):
            """初始化回调处理器
            
            Args:
                output_manager: 输出管理器
                agent_name: Agent 名称
                session_id: 会话 ID（可选）
                turn_id: 轮次 ID（可选）
                extra_metadata: 额外元数据（可选）
            """
            super().__init__()
            self.output_manager = output_manager
            self.agent_name = agent_name
            self.session_id = session_id
            self.turn_id = turn_id
            self.extra_metadata = extra_metadata or {}
            
            # 性能监控支持（延迟导入避免循环依赖）
            self._profiler = None
            self._profiling_enabled = False
            try:
                from miletalk.utils.profiler import is_profiling_enabled, get_profiler
                if is_profiling_enabled():
                    self._profiling_enabled = True
                    self._profiler = get_profiler()
            except ImportError:
                pass
            
            # Token 追踪支持
            self._token_tracker = None
            self._token_tracking_enabled = False
            self._model_name = "unknown"
            try:
                from miletalk.utils.token_tracker import is_token_tracking_enabled, get_token_tracker
                if is_token_tracking_enabled():
                    self._token_tracking_enabled = True
                    self._token_tracker = get_token_tracker()
            except ImportError:
                pass
        
        def on_llm_start(self, serialized: Dict[str, Any], prompts, **kwargs) -> None:
            """LLM 调用开始 - 记录性能（普通 LLM）"""
            self._record_start(kwargs, serialized)
        
        def on_llm_end(self, response, **kwargs) -> None:
            """LLM 调用结束 - 记录性能"""
            self._record_end(response, kwargs)
        
        def _record_start(self, kwargs, serialized: Dict[str, Any] = None) -> None:
            """记录调用开始（内部方法）"""
            run_id = str(kwargs.get("run_id", id(self)))
            
            # 尝试从 serialized 中获取模型名称
            if serialized and "kwargs" in serialized:
                self._model_name = serialized["kwargs"].get("model_name", self._model_name)
                self._model_name = serialized["kwargs"].get("model", self._model_name)
            
            # 性能监控
            if self._profiling_enabled and self._profiler:
                self._profiler.record_start(
                    run_id=run_id,
                    agent=self.agent_name,
                    session_id=self.session_id,
                    turn_id=self.turn_id,
                )
            
            # Token 追踪
            if self._token_tracking_enabled and self._token_tracker:
                self._token_tracker.record_start(
                    run_id=run_id,
                    agent=self.agent_name,
                    model=self._model_name,
                    session_id=self.session_id,
                    turn_id=self.turn_id,
                )
        
        def _record_end(self, response, kwargs) -> None:
            """记录调用结束（内部方法）"""
            run_id = str(kwargs.get("run_id", id(self)))
            
            # 从 response 中提取 token 使用情况
            total_tokens = 0
            input_tokens = 0
            output_tokens = 0
            model = None
            
            if hasattr(response, 'llm_output') and response.llm_output:
                usage = response.llm_output.get('token_usage', {})
                total_tokens = usage.get('total_tokens', 0)
                input_tokens = usage.get('prompt_tokens', 0) or usage.get('input_tokens', 0)
                output_tokens = usage.get('completion_tokens', 0) or usage.get('output_tokens', 0)
                model = response.llm_output.get('model_name')
            
            # 性能监控
            if self._profiling_enabled and self._profiler:
                self._profiler.record_end(run_id=run_id, tokens=total_tokens)
            
            # Token 追踪
            if self._token_tracking_enabled and self._token_tracker:
                self._token_tracker.record_end(
                    run_id=run_id,
                    input_tokens=input_tokens,
                    output_tokens=output_tokens,
                    model=model,
                )
        
        def on_chat_model_start(
            self,
            serialized: Dict[str, Any],
            messages: TypingList[TypingList[BaseMessage]],
            **kwargs,
        ) -> None:
            """当 Chat 模型开始调用时触发
            
            这是捕获提示词的最佳时机，因为 messages 包含了完整的渲染后提示词。
            同时记录性能和 Token 追踪（开始时间）。
            """
            # 记录性能和 Token（开始）
            self._record_start(kwargs, serialized)
            
            if not self.output_manager:
                return
            
            # 格式化消息为可读文本
            prompt_content = self._format_messages(messages)
            
            # 构建元数据
            metadata = {}
            if self.session_id is not None:
                metadata["Session"] = self.session_id
            if self.turn_id is not None:
                metadata["Turn"] = self.turn_id
            metadata.update(self.extra_metadata)
            
            # 记录提示词
            self.output_manager.log_agent_prompt(
                agent_name=self.agent_name,
                prompt_content=prompt_content,
                metadata=metadata if metadata else None,
            )
        
        def _format_messages(self, messages: TypingList[TypingList[BaseMessage]]) -> str:
            """将 LangChain 消息格式化为可读文本
            
            Args:
                messages: LangChain 消息列表（通常是嵌套列表）
                
            Returns:
                格式化后的文本
            """
            lines = []
            
            for batch in messages:
                for msg in batch:
                    role = msg.type.upper()  # 'human', 'ai', 'system' 等
                    content = msg.content
                    
                    lines.append(f"### [{role}]")
                    lines.append("")
                    lines.append(content)
                    lines.append("")
                    lines.append("---")
                    lines.append("")
            
            return "\n".join(lines)
        
        def update_context(
            self,
            session_id: Optional[int] = None,
            turn_id: Optional[int] = None,
            **extra_metadata,
        ) -> "PromptLoggingCallback":
            """更新上下文信息（返回新实例，不修改原实例）
            
            Args:
                session_id: 新的会话 ID
                turn_id: 新的轮次 ID
                **extra_metadata: 额外的元数据
                
            Returns:
                新的 PromptLoggingCallback 实例
            """
            new_metadata = dict(self.extra_metadata)
            new_metadata.update(extra_metadata)
            
            return PromptLoggingCallback(
                output_manager=self.output_manager,
                agent_name=self.agent_name,
                session_id=session_id if session_id is not None else self.session_id,
                turn_id=turn_id if turn_id is not None else self.turn_id,
                extra_metadata=new_metadata,
            )


    class PromptLoggingCallbackFactory:
        """提示词记录回调工厂
        
        用于创建不同 agent 的回调实例，统一管理 OutputManager。
        
        Usage:
            factory = PromptLoggingCallbackFactory(output_manager)
            user_callback = factory.create("user", session_id=1, turn_id=1)
            assistant_callback = factory.create("assistant", session_id=1, turn_id=1)
        """
        
        def __init__(self, output_manager: Optional[OutputManager] = None):
            """初始化工厂
            
            Args:
                output_manager: 输出管理器。如果为 None，创建的回调将不记录任何内容
            """
            self.output_manager = output_manager
        
        @property
        def enabled(self) -> bool:
            """是否启用（有输出管理器）"""
            return self.output_manager is not None
        
        def create(
            self,
            agent_name: str,
            session_id: Optional[int] = None,
            turn_id: Optional[int] = None,
            **extra_metadata,
        ) -> Optional[PromptLoggingCallback]:
            """创建指定 agent 的回调实例
            
            Args:
                agent_name: Agent 名称
                session_id: 会话 ID
                turn_id: 轮次 ID
                **extra_metadata: 额外元数据
                
            Returns:
                PromptLoggingCallback 实例，如果未启用则返回 None
            """
            if not self.enabled:
                return None
            
            return PromptLoggingCallback(
                output_manager=self.output_manager,
                agent_name=agent_name,
                session_id=session_id,
                turn_id=turn_id,
                extra_metadata=extra_metadata if extra_metadata else None,
            )

except ImportError:
    # 如果 langchain 未安装，提供空实现
    PromptLoggingCallback = None  # type: ignore
    PromptLoggingCallbackFactory = None  # type: ignore
