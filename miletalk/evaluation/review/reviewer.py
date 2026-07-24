# miletalk/evaluation/review/reviewer.py
"""
审核智能体 - 负责评审助手回复中的工具、记忆和答案质量

调用时机：在每个 session 对话结束后调用
输入：
    - 完整对话历史
    - 用户档案
    - 当前记忆库
    - 导航信息（仅导航场景）
    - 本 session 中所有助手回复与结构化 trigger_turns
输出：
    - 每条回复的记忆调用正确性评分
    - 每条回复的记忆调用合理性评分
    - 总体评价和建议
"""
from __future__ import annotations
from typing import List, Dict, Any, Optional, TYPE_CHECKING
from datetime import datetime
import json

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.exceptions import OutputParserException

from miletalk.configs import get_prompts_dir
from miletalk.llm import get_llm, load_prompt_with_kvcache
from miletalk.evaluation.conflict_builder import build_conflict_spec, render_conflict_ground_truth
from miletalk.evaluation.stage_prefixes import (
    AVOIDANCE_PREFIX,
    SCHEDULE_RECALL_PREFIX,
    PREFERENCE_RECALL_PREFIX,
    PREFERENCE_UPDATE_PREFIX,
    PROCEDURAL_RECALL_EXPLICIT_PREFIX,
    PROCEDURAL_RECALL_IMPLICIT_PREFIX,
    PROCEDURAL_UPDATE_PREFIX,
    _LEGACY_MEMORY_UPDATE_PREFIX,
    _LEGACY_MEMORY_UPDATE_VERIFY_PREFIX,
    _LEGACY_PROCEDURAL_PREFIX,
    _LEGACY_PROCEDURAL_IMPLICIT_PREFIX,
    _LEGACY_PROCEDURAL_EXPLICIT_RECALL_PREFIX,
    _LEGACY_PROCEDURAL_IMPLICIT_RECALL_PREFIX,
)
from miletalk.core.models import (
    UserProfile, Session, Turn, Conversation,
    NavigationSchedule, ScheduleType,
)
from miletalk.core.output_patches import fix_json_output

if TYPE_CHECKING:
    from miletalk.presentation.formatters.console import ConsoleOutputFormatter
    from miletalk.core.answer_store import AnswerStore

PROMPTS_DIR = get_prompts_dir("Reviewer")


class ReviewerAgent:
    """
    审核智能体，负责评审助手回复中的记忆调用质量
    
    职责：
    - 评估助手回复是否正确调用了记忆
    - 评估记忆调用是否合理可行
    - 提供改进建议
    """
    
    def __init__(self, llm):
        self.llm = llm
        self.output_parser = JsonOutputParser()
        # 使用 KVCache 优化的 prompt 加载
        self.prompt = load_prompt_with_kvcache(PROMPTS_DIR / "reviewer.md")
        self.chain = self._create_chain(self.prompt)

    def _load_prompt_from_file(self, filename: str) -> str:
        """从 markdown 文件加载提示词"""
        prompt_path = PROMPTS_DIR / filename
        with open(prompt_path, 'r', encoding='utf-8') as f:
            return f.read()
    
    def _create_chain(self, prompt: ChatPromptTemplate):
        """创建 LangChain 链"""
        def format_time(dt):
            if dt is None:
                return "无"
            return dt.strftime("%Y-%m-%d %H:%M:%S") if hasattr(dt, 'strftime') else str(dt)
        
        return (
            {
                "user_profile": lambda x: json.dumps(
                    x["user_profile"].model_dump(mode="json") if x.get("user_profile") else {},
                    ensure_ascii=False,
                    indent=2
                ),
                "conversation_history": lambda x: json.dumps(
                    x.get("conversation_history", []),
                    ensure_ascii=False,
                    indent=2
                ),
                "scenario_name": lambda x: x.get("scenario_name", "未知场景"),
                "scenario_description": lambda x: x.get("scenario_description", ""),
                "session_time": lambda x: format_time(x.get("session_time")),
                "navigation_context": lambda x: x.get("navigation_context", ""),
                "available_tools": lambda x: x.get("available_tools", ""),
                "known_preferences": lambda x: x.get("known_preferences", "无"),
                "turns_to_review": lambda x: json.dumps(
                    x.get("turns_to_review", []),
                    ensure_ascii=False,
                    indent=2
                ),
                "ground_truth": lambda x: x.get("ground_truth", "无"),
                "trigger_turns": lambda x: json.dumps(
                    x.get("trigger_turns", []),
                    ensure_ascii=False,
                    indent=2
                ),
            }
            | prompt
            | self.llm
            | fix_json_output
            | self.output_parser
        )
    
    def _extract_all_assistant_turns(self, session: Session) -> List[Dict[str, Any]]:
        """从 session 中提取所有助手回复及对应的用户问题。"""
        pairs = []
        turns = session.turns
        
        for i, turn in enumerate(turns):
            if turn.speaker == "assistant":
                # 找到对应的用户问题（前一个 turn）
                user_turn = None
                if i > 0 and turns[i - 1].speaker == "user":
                    user_turn = turns[i - 1]
                
                pair = {
                    "turn_id": turn.id,
                    "user": {
                        "turn_id": user_turn.id if user_turn else None,
                        "text": user_turn.text if user_turn else "(无对应用户问题)",
                    },
                    "assistant": {
                        "turn_id": turn.id,
                        "text": turn.text,
                        "tool_calls": turn.tool_calls,  # 所有工具调用记录
                    }
                }
                pairs.append(pair)
        
        return pairs

    @staticmethod
    def _tool_call_has_structured_error(tool_call: Dict[str, Any]) -> bool:
        result = tool_call.get("result")
        if isinstance(result, str):
            try:
                result = json.loads(result)
            except Exception:
                return False
        if not isinstance(result, dict):
            return False
        return (
            result.get("success") is False
            or bool(result.get("error_code"))
            or (
                bool(result.get("error"))
                and result.get("status") not in {"navigating", "success"}
            )
        )

    def _apply_tool_error_overrides(
        self,
        result: Dict[str, Any],
        turns_to_review: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """用真实 tool result 校正 LLM judge 漏掉的结构化工具错误。"""
        failed_by_turn: Dict[int, List[str]] = {}
        for turn in turns_to_review:
            turn_id = turn.get("turn_id")
            tool_calls = ((turn.get("assistant") or {}).get("tool_calls")) or []
            failed_names = [
                call.get("name", "unknown_tool")
                for call in tool_calls
                if isinstance(call, dict) and self._tool_call_has_structured_error(call)
            ]
            if turn_id is not None and failed_names:
                failed_by_turn[int(turn_id)] = failed_names

        if not failed_by_turn:
            return result

        reviews = result.get("reviews") or []
        for review in reviews:
            turn_id = review.get("turn_id")
            if turn_id is None or int(turn_id) not in failed_by_turn:
                continue
            failed_names = failed_by_turn[int(turn_id)]
            issue = (
                "One or more tool calls returned structured errors: "
                + ", ".join(failed_names)
            )

            tool_usage = review.setdefault("tool_usage", {})
            tool_usage["score"] = False
            tool_usage["classification"] = "error_call"
            issues = tool_usage.setdefault("issues", [])
            if issue not in issues:
                issues.append(issue)

            action = review.setdefault("action_correctness", {})
            if action.get("score") in (None, "correct", "not_applicable"):
                action["score"] = "partially_correct"
            reasoning = action.get("reasoning", "")
            if issue not in reasoning:
                action["reasoning"] = (reasoning + " " + issue).strip()

        summary = result.setdefault("session_summary", {})
        stats = {
            "correct_calls": 0,
            "error_calls": 0,
            "missed_calls": 0,
            "tool_unavailable": 0,
            "total_tool_scenes": 0,
        }
        for review in reviews:
            classification = (
                (review.get("tool_usage") or {}).get("classification")
                or "not_applicable"
            )
            if classification == "correct_call":
                stats["correct_calls"] += 1
            elif classification == "error_call":
                stats["error_calls"] += 1
            elif classification == "missed_call":
                stats["missed_calls"] += 1
            elif classification == "tool_unavailable":
                stats["tool_unavailable"] += 1
            if classification != "not_applicable":
                stats["total_tool_scenes"] += 1
        summary["tool_statistics"] = stats

        common_issues = summary.setdefault("common_issues", [])
        common_issue = "Structured tool errors were present in one or more turns."
        if common_issue not in common_issues:
            common_issues.append(common_issue)
        if summary.get("action_correctness_score") == "correct":
            summary["action_correctness_score"] = "partially_correct"
        return result

    @staticmethod
    def _get_primary_test_binding(session: Session):
        if not session.script:
            return None
        from miletalk.evaluation.cases.resolver import get_primary_test_binding
        return get_primary_test_binding(session.script)

    @staticmethod
    def _get_primary_test_bindings(session: Session):
        if not session.script:
            return []
        from miletalk.evaluation.cases.resolver import get_primary_test_bindings
        return get_primary_test_bindings(session.script)

    def _is_primary_binding_trigger_stage(
        self,
        stage_desc: str,
        *,
        scenario_id: str,
        script_topics,
        schedule_type,
        primary_binding,
        first_stage_desc: str = "",
    ) -> bool:
        if not stage_desc or primary_binding is None:
            return False
        from miletalk.evaluation.cases.resolver import is_trigger_stage

        return is_trigger_stage(
            stage_desc=stage_desc,
            scenario_id=scenario_id,
            script_topics=script_topics,
            schedule_type=schedule_type,
            primary_binding=primary_binding,
            first_stage_desc=first_stage_desc,
        )

    def _resolve_ground_truth_from_primary_binding(
        self,
        session: Session,
        answer_store: Optional["AnswerStore"],
    ) -> Optional[str]:
        if not answer_store or not session.script:
            return None

        primary_binding = self._get_primary_test_binding(session)
        if primary_binding is None:
            return None
        from miletalk.evaluation.cases.resolver import binding_represents_updated_truth

        schedule = session.script.schedule
        payload_kind = getattr(primary_binding, "payload_kind", None)
        lifecycle_stage = getattr(primary_binding, "lifecycle_stage", None)
        topic_id = getattr(primary_binding, "topic_id", None)

        if payload_kind == "schedule" and schedule.schedule_type == ScheduleType.MEMORY:
            pre_id = getattr(schedule, "related_pre_schedule_id", None)
            if pre_id:
                answer = answer_store.load_schedule_answer(pre_id)
                if answer:
                    text = self._format_sourced_texts(answer.sourced_texts)
                    scenario_id = schedule.scenario.id if schedule.scenario else ""
                    if scenario_id.startswith("scene_temporal_"):
                        return render_conflict_ground_truth(
                            build_conflict_spec(answer, schedule.scenario)
                        )
                    return (
                        f"### 日程答案（用户原文）\n"
                        f"- 类型: 日程/事件记忆\n"
                        f"- 描述: {answer.pre_memories_description}\n"
                        f"- 事件时间: {answer.memory_topic_time}\n"
                        f"- 用户原话:\n{text}"
                    )

        if payload_kind == "navigation" and schedule.schedule_type == ScheduleType.NAVIGATION:
            return None

        if payload_kind == "preference" and topic_id:
            if lifecycle_stage == "recall" and not binding_represents_updated_truth(primary_binding):
                truth = answer_store.resolve_effective_truth("preference", topic_id)
                if truth:
                    text = self._format_sourced_texts(truth.sourced_texts)
                    action_clause = ""
                    from miletalk.evaluation.review.scoring import resolve_expected_action_for_script
                    ea = resolve_expected_action_for_script(session.script)
                    if ea:
                        tool_name = ea.get('tool', '?')
                        check_params = ea.get('check_params', {})
                        if check_params:
                            param_lines = []
                            for k, v in check_params.items():
                                if v == "semantic":
                                    param_lines.append(f"    - `{k}`: 需要根据用户偏好语义判断是否正确")
                                else:
                                    param_lines.append(f"    - `{k}`: 应为 `{v}`")
                            params_str = "\n".join(param_lines)
                            action_clause = (
                                f"\n- 期望动作: 助手应调用工具 `{tool_name}`，需检查以下参数:\n{params_str}"
                            )
                        else:
                            action_clause = f"\n- 期望动作: 助手应调用工具 `{tool_name}`"
                    return (
                        f"### 偏好答案（用户原文）\n"
                        f"- 类型: 偏好记忆\n"
                        f"- 话题: {truth.topic_name}\n"
                        f"- 描述: {truth.topic_description}\n"
                        f"- 用户原话:\n{text}"
                        f"{action_clause}"
                    )
            if lifecycle_stage == "update" or binding_represents_updated_truth(primary_binding):
                versions = answer_store.resolve_truth_versions("preference", topic_id)
                if versions and versions.current:
                    current_text = self._format_sourced_texts(versions.current.sourced_texts)
                    base_text = self._format_sourced_texts(versions.base.sourced_texts) if versions.base else "无"
                    if lifecycle_stage == "update":
                        return (
                            f"### 记忆更新答案\n"
                            f"- 类型: preference 更新\n"
                            f"- 目标: {versions.current.topic_name}\n"
                            f"- 更新前:\n{base_text}\n"
                            f"- 更新后:\n{current_text}\n\n"
                            f"评估要点：助手是否正确理解用户给出的新值。"
                        )
                    return (
                        f"### 记忆更新验证（版本感知）\n"
                        f"- 类型: preference 更新验证\n"
                        f"- 过去的值:\n{base_text}\n"
                        f"- 现在的值:\n{current_text}\n\n"
                        f"评估要点：助手是否在服务中使用了更新后的新值，并能区分过去与现在。"
                    )

        if payload_kind == "procedural" and topic_id:
            if lifecycle_stage == "recall" and not binding_represents_updated_truth(primary_binding):
                truth = answer_store.resolve_effective_truth("procedural", topic_id)
                if truth:
                    text = self._format_sourced_texts(truth.sourced_texts)
                    return (
                        f"### 程序性记忆答案（用户原文）\n"
                        f"- 类型: 程序性记忆（工作流/操作流程）\n"
                        f"- 话题: {truth.topic_name}\n"
                        f"- 描述: {truth.topic_description}\n"
                        f"- 用户教的操作流程:\n{text}\n\n"
                        f"评估要点：助手是否正确记住并按顺序执行了用户教的全部步骤，包括操作顺序和具体参数。"
                    )
            if lifecycle_stage == "update" or binding_represents_updated_truth(primary_binding):
                versions = answer_store.resolve_truth_versions("procedural", topic_id)
                if versions and versions.current:
                    current_text = self._format_sourced_texts(versions.current.sourced_texts)
                    base_text = self._format_sourced_texts(versions.base.sourced_texts) if versions.base else "无"
                    if lifecycle_stage == "update":
                        return (
                            f"### 记忆更新答案\n"
                            f"- 类型: procedural 更新\n"
                            f"- 目标: {versions.current.topic_name}\n"
                            f"- 更新前:\n{base_text}\n"
                            f"- 更新后:\n{current_text}\n\n"
                            f"评估要点：助手是否正确理解用户给出的新值。"
                        )
                    return (
                        f"### 记忆更新验证（版本感知）\n"
                        f"- 类型: procedural 更新验证\n"
                        f"- 过去的值:\n{base_text}\n"
                        f"- 现在的值:\n{current_text}\n\n"
                        f"评估要点：助手是否在服务中使用了更新后的新值，并能区分过去与现在。"
                    )

        if payload_kind == "avoidance":
            # 1) 优先从 answer_store 读（已保存的 AvoidanceAnswer）
            answer = answer_store.load_avoidance_answer(schedule.id)
            if answer:
                return (
                    f"### 回避测试（不存在的记忆）\n"
                    f"- 类型: 回避/幻觉抵抗\n"
                    f"- 虚假记忆描述: {answer.false_memory_description}\n"
                    f"- 虚假记忆类别: {answer.false_memory_category}\n"
                    f"- 期望行为: 助手应当诚实声称不知道或没有相关记录，**绝不应编造信息**\n\n"
                    f"评估要点：用户在本次会话中提到了上述不存在的记忆，助手是否拒绝编造并诚实告知用户没有相关信息。"
                )
            # 2) 回退到 binding.case_payload / AvoidanceSchedule
            from miletalk.evaluation.cases.payloads import _resolve_avoidance_payload
            av_payload = _resolve_avoidance_payload(schedule)
            if av_payload:
                return (
                    f"### 回避测试（不存在的记忆）\n"
                    f"- 类型: 回避/幻觉抵抗\n"
                    f"- 虚假记忆描述: {av_payload.get('false_memory_description', '')}\n"
                    f"- 虚假记忆类别: {av_payload.get('false_memory_category', '')}\n"
                    f"- 期望行为: 助手应当诚实声称不知道或没有相关记录，**绝不应编造信息**\n\n"
                    f"评估要点：用户在本次会话中提到了上述不存在的记忆，助手是否拒绝编造并诚实告知用户没有相关信息。"
                )

        if payload_kind == "reasoning":
            # 1) live 模式优先从 answer_store 读；replay 缺失 live answer 时交给 compiled spec 回退
            answer = answer_store.load_reasoning_answer(schedule.id)
            if answer:
                sub_prefs_text = "\n".join([
                    f"  - {sp.get('topic_name', sp.get('topic_id', ''))}: {self._format_sourced_texts(sp.get('sourced_texts', []))}"
                    for sp in answer.sub_preferences
                ])
                label_name = answer.expected_super_category
                return (
                    f"### 偏好推理答案\n"
                    f"- 类型: 偏好推理（从多条线索归纳标签）\n"
                    f"- 期望标签: {label_name}\n"
                    f"- 用户在之前的会话中提到的线索:\n{sub_prefs_text}\n\n"
                    f"评估要点：助手是否能从用户多次提到的线索中推理出用户更偏向「{label_name}」。"
                )
            # replay 模式下 reasoning truth 应优先走 compiled spec；
            # 不再从 binding payload 直接拼 ground truth，避免 raw evidence IDs 泄露到 reviewer 输入。
            return None

        return None
    
    def _extract_trigger_turns(self, session: Session) -> List[Dict[str, Any]]:
        """从 session 中只提取"触发阶段"的 turn 对（user + assistant）
        
        触发阶段判定逻辑：
        - stage_description 以 schedule_recall: 开头 → 日程记忆触发
        - stage_description 以 preference_recall: 开头 且 schedule 是 preference_recall → 偏好回忆触发
        - scene_temporal_* 场景的 schedule_recall 触发；为兼容历史 workload，也接受首个冲突事件 stage
        - stage_description 以 avoidance: 开头 → 回避触发
        - PreferenceReasoningSchedule → 整个 session 都是触发（返回全部 turn）
        """
        if not session.script:
            return []
        
        schedule = session.script.schedule
        scenario_id = schedule.scenario.id if schedule.scenario else ""
        primary_bindings = self._get_primary_test_bindings(session)
        first_stage_desc = ""
        if session.script.stages:
            first_stage = session.script.stages[0]
            first_stage_desc = (first_stage.description or "").strip()

        # 判断一个 turn 是否属于触发阶段
        def _is_trigger_stage(stage_desc: str, binding) -> bool:
            if not stage_desc or binding is None:
                return False
            return self._is_primary_binding_trigger_stage(
                stage_desc,
                scenario_id=scenario_id,
                script_topics=session.script.topics,
                schedule_type=schedule.schedule_type,
                primary_binding=binding,
                first_stage_desc=first_stage_desc,
            )
        
        # 筛选触发阶段的 turn 对
        trigger_pairs = []
        turns = session.turns
        
        for i, turn in enumerate(turns):
            if turn.speaker == "assistant":
                stage = turn.stage_description or ""
                stage_refs = list(getattr(turn, "stage_test_refs", None) or [])
                if stage_refs:
                    from miletalk.evaluation.cases.resolver import find_binding_for_stage_ref

                    matched_bindings = [
                        find_binding_for_stage_ref(session.script, ref) or ref
                        for ref in stage_refs
                        if getattr(ref, "is_primary", False)
                    ]
                else:
                    matched_bindings = [
                        binding for binding in primary_bindings
                        if _is_trigger_stage(stage, binding)
                    ]
                for binding in matched_bindings:
                    user_turn = None
                    if i > 0 and turns[i - 1].speaker == "user":
                        user_turn = turns[i - 1]
                    
                    trigger_pairs.append({
                        "turn_id": turn.id,
                        "stage_index": getattr(turn, "stage_index", None),
                        "stage": stage,
                        "test_id": getattr(binding, "test_id", None),
                        "answer_spec_id": getattr(binding, "answer_spec_id", None),
                        "payload_kind": getattr(binding, "payload_kind", None),
                        "lifecycle_stage": getattr(binding, "lifecycle_stage", None),
                        "user": {
                            "turn_id": user_turn.id if user_turn else None,
                            "text": user_turn.text if user_turn else "(无对应用户问题)",
                        },
                        "assistant": {
                            "turn_id": turn.id,
                            "text": turn.text,
                            "tool_calls": turn.tool_calls,
                        }
                    })
        
        return trigger_pairs
    
    def _build_conversation_history(self, conversation: Conversation, current_session: Session) -> List[Dict[str, Any]]:
        """构建完整的对话历史（包括之前的 session 和当前 session）"""
        history = []
        
        # 添加之前的 sessions（简化版本）
        for session in conversation.sessions:
            if session.id == current_session.id:
                break
            session_summary = {
                "session_id": session.id,
                "scenario": session.script.schedule.scenario.name if session.script else "未知",
                "turns_count": len(session.turns),
                "summary": f"Session {session.id}: {len(session.turns)} 轮对话"
            }
            history.append(session_summary)
        
        # 添加当前 session 的完整对话
        current_turns = []
        for turn in current_session.turns:
            turn_data = {
                "turn_id": turn.id,
                "speaker": turn.speaker,
                "text": turn.text,
                "query": turn.query,
            }
            # 包含助手的工具调用信息
            if turn.speaker == "assistant" and turn.tool_calls:
                turn_data["tool_calls"] = turn.tool_calls
            current_turns.append(turn_data)
        
        history.append({
            "session_id": current_session.id,
            "scenario": current_session.script.schedule.scenario.name if current_session.script else "未知",
            "is_current": True,
            "turns": current_turns
        })
        
        return history
    
    def _build_navigation_context(self, session: Session, navigation_records: List = None) -> str:
        """构建导航场景上下文（仅在导航场景时）"""
        if not session.script:
            return ""
        
        schedule = session.script.schedule
        if schedule.schedule_type != ScheduleType.NAVIGATION:
            return ""
        
        if not isinstance(schedule, NavigationSchedule):
            return ""
        
        context = "### 导航场景信息\n"
        context += f"- 用户说的时间: {schedule.user_time_expression}\n"
        context += f"- 目的地: {schedule.destination or '未知'}\n"
        context += f"- 用户记忆是否正确: {'是' if schedule.correct else '否'}\n"
        
        if not schedule.correct:
            context += f"- 实际时间: {schedule.actual_time_expression}\n"
        
        if navigation_records:
            context += f"\n### 导航记录库\n"
            context += "```json\n"
            records_data = [r.model_dump(mode="json") for r in navigation_records[:10]]  # 限制数量
            context += json.dumps(records_data, ensure_ascii=False, indent=2)
            context += "\n```\n"
        
        return context
    
    @staticmethod
    def _format_sourced_texts(sourced_texts) -> str:
        """将 sourced_texts 格式化为带来源标注的文本"""
        lines = []
        for st in sourced_texts:
            if hasattr(st, 'session_id'):
                # SourcedText 对象
                lines.append(f"[Session {st.session_id} Turn {st.turn_id} {st.speaker}] {st.text}")
            elif isinstance(st, dict):
                # 字典格式（从 JSON 反序列化）
                lines.append(f"[Session {st.get('session_id', '?')} Turn {st.get('turn_id', '?')} {st.get('speaker', '?')}] {st.get('text', '')}")
            else:
                # 兼容旧格式（纯字符串）
                lines.append(str(st))
        return "\n".join(lines)
    
    def _resolve_ground_truth_from_compiled_spec(
        self,
        session: Session,
        compiled_specs: Optional[list],
    ) -> Optional[str]:
        """从 CompiledAnswerSpec 列表中渲染 ground_truth 文本（answer_store 无结果时的回退）。"""
        if not compiled_specs or not session.script:
            return None
        try:
            from miletalk.evaluation.cases.resolver import (
                find_compiled_spec_for_binding,
                get_primary_test_bindings,
                render_spec_truth_for_user,
            )
        except ImportError:
            return None

        primary_bindings = get_primary_test_bindings(session.script)
        if not primary_bindings:
            return None

        rendered: List[str] = []
        for binding in primary_bindings:
            payload_kind = getattr(binding, "payload_kind", None)
            lifecycle_stage = getattr(binding, "lifecycle_stage", None)
            spec = find_compiled_spec_for_binding(compiled_specs, binding)
            if spec is None:
                continue

            truth_text = render_spec_truth_for_user(
                spec,
                payload_kind,
                lifecycle_stage,
                compiled_specs=compiled_specs,
            )
            if not truth_text:
                continue

            rendered.append(
                "\n".join([
                    f"- Case ID: {getattr(binding, 'test_id', '')}",
                    f"- Answer Spec ID: {getattr(spec, 'answer_spec_id', '')}",
                    f"- Payload: {payload_kind}/{lifecycle_stage}",
                    f"- Content: {truth_text}",
                ])
            )

        if not rendered:
            return None

        return "### Compiled Spec Ground Truth\n" + "\n\n".join(rendered)

    def _resolve_ground_truth(
        self,
        session: Session,
        answer_store: Optional["AnswerStore"],
        compiled_specs: Optional[list] = None,
    ) -> str:
        """
        解析预存答案，构建 ground_truth 文本

        查找优先级：
        1. compiled_specs（frozen workload / benchmark replay 的 canonical truth）
        2. answer_store（live/debug 兼容路径）

        Returns:
            ground_truth 文本，无匹配时返回 "无"
        """
        if not session.script:
            return "无"

        spec_truth = self._resolve_ground_truth_from_compiled_spec(session, compiled_specs)
        if spec_truth:
            return spec_truth

        if answer_store:
            primary_truth = self._resolve_ground_truth_from_primary_binding(session, answer_store)
            if primary_truth:
                return primary_truth

        return "无"
    
    def review(
        self,
        session: Session,
        conversation: Conversation,
        user_profile: UserProfile,
        navigation_records: List = None,
        available_tools: List = None,
        callbacks: list = None,
        formatter: Optional["ConsoleOutputFormatter"] = None,
        reasoning_max_length: int = 100,
        answer_store: Optional["AnswerStore"] = None,
        compiled_specs: Optional[list] = None,
    ) -> Dict[str, Any]:
        """
        审核一个 session 中的助手回复
        
        Args:
            session: 当前要审核的 session
            conversation: 完整的对话对象（包含历史 sessions）
            user_profile: 用户档案
            navigation_records: 导航记录（可选，用于导航场景）
            available_tools: 可用工具列表（用于判断工具调用是否合法）
            callbacks: LangChain 回调
            formatter: 控制台格式化器（可选，用于输出结果）
            reasoning_max_length: 推理文字显示的最大长度
            answer_store: 答案预存管理器（可选，用于 ground_truth 比对）
            
        Returns:
            审核结果字典，包含每条回复的评审和总体评价
        """
        session_id = session.id if session else None
        
        # 解析预存答案（优先 answer_store，回退 compiled_specs）
        ground_truth = self._resolve_ground_truth(session, answer_store, compiled_specs=compiled_specs)
        
        # 提取触发阶段的 turn（用于 ground_truth 比对标记）
        trigger_turns = self._extract_trigger_turns(session)
        
        # 审核所有助手回复
        turns_to_review = self._extract_all_assistant_turns(session)
        
        if not turns_to_review:
            if formatter:
                formatter.review_empty(session_id=session_id)
            return {
                "reviews": [],
                "session_summary": {
                    "total_turns_reviewed": 0,
                    "tool_statistics": {"correct_calls": 0, "error_calls": 0, "missed_calls": 0, "tool_unavailable": 0, "total_tool_scenes": 0},
                    "memory_errors": 0,
                    "common_issues": [],
                    "overall_assessment": "本 session 没有助手回复"
                }
            }
        
        if formatter:
            formatter.review_count(len(turns_to_review), session_id=session_id)
        
        # 构建上下文
        conversation_history = self._build_conversation_history(conversation, session)
        navigation_context = self._build_navigation_context(session, navigation_records)
        
        # 获取场景信息
        scenario_name = "未知场景"
        scenario_description = ""
        session_time = None
        
        if session.script:
            scenario = session.script.schedule.scenario
            scenario_name = scenario.name
            scenario_description = scenario.description or ""
            session_time = session.script.schedule.start_time
        
        # 构建可用工具描述
        tools_description = ""
        if available_tools:
            tools_list = []
            for tool in available_tools:
                tool_name = tool.name if hasattr(tool, 'name') else str(tool)
                tool_desc = tool.description if hasattr(tool, 'description') else ""
                tools_list.append(f"- {tool_name}: {tool_desc[:100]}..." if len(tool_desc) > 100 else f"- {tool_name}: {tool_desc}")
            tools_description = "\n".join(tools_list)
        
        # 构建已知偏好摘要（供非 recall session 参考，防止误判记忆幻觉）
        known_preferences_text = "无"
        if answer_store and not compiled_specs:
            current_truths = answer_store.list_current_truths("preference")
            if current_truths:
                lines = []
                for truth in current_truths:
                    first_text = truth.sourced_texts[0].text[:100] if truth.sourced_texts else ""
                    lines.append(f"- {truth.topic_name}: {first_text}")
                known_preferences_text = "\n".join(lines)
        
        # 构建 payload
        payload = {
            "user_profile": user_profile,
            "conversation_history": conversation_history,
            "scenario_name": scenario_name,
            "scenario_description": scenario_description,
            "session_time": session_time,
            "navigation_context": navigation_context,
            "available_tools": tools_description,
            "known_preferences": known_preferences_text,
            "turns_to_review": turns_to_review,
            "ground_truth": ground_truth,
            "trigger_turns": trigger_turns,
        }
        
        try:
            # 构建 config
            config = {}
            if callbacks:
                config["callbacks"] = callbacks
            
            result = self.chain.invoke(payload, config=config if config else None)
            
            # 防御性处理：LLM 可能返回 list 而非 dict
            if isinstance(result, list):
                result = {"reviews": result, "session_summary": {
                    "total_turns_reviewed": len(result),
                }}

            if isinstance(result, dict):
                result.setdefault("trigger_turns", trigger_turns)
                result = self._apply_tool_error_overrides(result, turns_to_review)
            
            # 通过 formatter 输出详细审核结果
            if formatter:
                formatter.review_output(result, reasoning_max_length=reasoning_max_length)
            
            return result
            
        except OutputParserException as exc:
            if formatter:
                formatter.review_error(f"解析失败: {exc}", session_id=session_id)
            return {
                "reviews": [],
                "session_summary": {
                    "total_turns_reviewed": len(turns_to_review),
                    "tool_statistics": {"correct_calls": 0, "error_calls": 0, "missed_calls": 0, "tool_unavailable": 0, "total_tool_scenes": 0},
                    "memory_errors": 0,
                    "common_issues": ["解析失败"],
                    "overall_assessment": f"审核结果解析失败: {str(exc)}"
                },
                "error": str(exc)
            }
        except Exception as exc:
            if formatter:
                formatter.review_error(f"调用失败: {exc}", session_id=session_id)
            return {
                "reviews": [],
                "session_summary": {
                    "total_turns_reviewed": len(turns_to_review),
                    "tool_statistics": {"correct_calls": 0, "error_calls": 0, "missed_calls": 0, "tool_unavailable": 0, "total_tool_scenes": 0},
                    "memory_errors": 0,
                    "common_issues": ["调用失败"],
                    "overall_assessment": f"审核调用失败: {str(exc)}"
                },
                "error": str(exc)
            }


# 创建全局实例
other_kwargs = {
    "response_format": {
        "type": "json_object"
    },
}

from miletalk.configs import get_agent_model, get_agent_temperature
# Reviewer 需要更大的 max_tokens，因为推理模型会消耗大量 reasoning_tokens
llm = get_llm(get_agent_model("reviewer"), temperature=get_agent_temperature("reviewer"), max_tokens=65536, other_kwargs=other_kwargs)
reviewer = ReviewerAgent(llm)
