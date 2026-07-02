#!/usr/bin/env python3
"""
偏好推理 最小 token 测试

预填多个子偏好 PreferenceAnswer → 组装 PreferenceReasoningAnswer
→ 硬编码 stages → 只跑触发 session → review

跳过子偏好的多个 session，直接从预填答案开始
"""
import sys
from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import miletalk.configs as cfg
from miletalk.core.models import (
    Scenario, Script, Stage, StandardSchedule, SessionTestBinding, TestSessionRole,
    Conversation, UserProfile,
)
from miletalk.evaluation.cases.resolver import set_schedule_test_bindings
from miletalk.core.answer_store import (
    AnswerStore, PreferenceAnswer, PreferenceReasoningAnswer, SourcedText,
)
from miletalk.core.memorytools import MemoryTools
from miletalk.core.navigationtools import NavigationTools
from miletalk.assistants import AssistantType, create_assistant
from miletalk.evaluation.runtime import EvaluationPipeline
from miletalk.evaluation.review.reviewer import reviewer
from miletalk.evaluation.workload_build.profile_generator import profile_generator
from miletalk.presentation.output_manager import OutputManager


def main():
    print("=" * 60)
    print("  偏好推理测试（最小 token）")
    print("=" * 60)
    
    output_manager = OutputManager(base_dir=cfg.OUTPUT_BASE_DIR)
    
    # 清空旧数据
    memory_tools = MemoryTools(cfg.MEMORY_FILE)
    memory_tools.clear_all_memories()
    navigation_tools = NavigationTools(cfg.NAVIGATION_FILE)
    navigation_tools.clear_all_records()
    answer_store = AnswerStore(Path(cfg.ANSWER_STORE_DIR))
    answer_store.clear_all()
    print("[清理] 已清空旧数据")
    
    # 预填子偏好答案（模拟之前 session 的捕获结果）
    print("\n[1/4] 预填子偏好答案...")
    sub_prefs = [
        ("pref_reasoning_anime_sao", "动漫偏好-刀剑神域", "我最近在追刀剑神域，虚拟世界的设定太吸引人了", 1, 3),
        ("pref_reasoning_anime_jojo", "动漫偏好-JOJO的奇妙冒险", "JOJO也超好看，替身能力的设定简直绝了", 2, 2),
        ("pref_reasoning_anime_spy_family", "动漫偏好-间谍过家家", "最近间谍过家家也很火，阿尼亚太可爱了", 3, 4),
    ]
    
    for topic_id, topic_name, text, sid, tid in sub_prefs:
        answer_store.save_preference_answer(PreferenceAnswer(
            topic_id=topic_id,
            sourced_texts=[SourcedText(text=text, session_id=sid, turn_id=tid, speaker="user")],
            topic_name=topic_name,
            topic_description=f"用户在闲聊中提到喜欢看{topic_name.split('-')[1]}",
            session_id=sid,
            created_at=datetime.now(),
        ))
        print(f"  已预填: {topic_name} (Session {sid} Turn {tid})")
    
    # 同时把这些信息作为记忆写入 memory_tools（让助手的记忆库有这些信息）
    print("\n[2/4] 注入子偏好到记忆库...")
    for topic_id, topic_name, text, sid, tid in sub_prefs:
        memory_tools.add_memory(
            content=f"用户提到喜欢看{topic_name.split('-')[1]}。原话：「{text}」",
            retention_type="semantic",
            created_at=datetime(2024, 6, 15 + sid),
        )
        print(f"  已注入记忆: {topic_name}")
    
    # 创建助手
    assistant_type = AssistantType(cfg.ASSISTANT_TYPE)
    assistant_config = cfg.get_assistant_config()
    assistant_config.setdefault("memory_tools", memory_tools)
    assistant_config.setdefault("navigation_tools", navigation_tools)
    assistant = create_assistant(assistant_type, **assistant_config)
    
    # 创建 Pipeline
    pipeline = EvaluationPipeline(
        assistant=assistant,
        memory_tools=memory_tools,
        navigation_tools=navigation_tools,
        output_manager=output_manager,
        enable_console=True,
        answer_store=answer_store,
    )
    
    # 生成用户档案
    print("\n[3/4] 生成用户档案并跑触发 session...")
    user_profile = profile_generator.generate_profile(formatter=pipeline.formatter)
    if output_manager:
        output_manager.save_user_profile(user_profile)
    
    assistant.initialize()
    conversation = Conversation(id=1, sessions=[])
    
    # 创建偏好推理触发 schedule
    from miletalk.data_catalog.registry import SCENARIOS
    reasoning_scenario = next((s for s in SCENARIOS if s.id == "scene_preference_reasoning"), None)
    if not reasoning_scenario:
        reasoning_scenario = Scenario(id="scene_preference_reasoning", name="偏好推理测试", description="测试助手能否从多个子偏好推理出超类别", interval=30)
    
    reasoning_schedule = StandardSchedule(
        scenario=reasoning_scenario,
        start_time=datetime(2024, 6, 20, 15, 0, 0),
        end_time=datetime(2024, 6, 20, 15, 30, 0),
    )
    case_payload = {
        "selected_topic_ids": [tid for tid, _, _, _, _ in sub_prefs],
        "reasoning_group": "anime_group",
        "expected_super_category": "日漫",
    }
    set_schedule_test_bindings(
        reasoning_schedule.id,
        [
            SessionTestBinding(
                test_id="reasoning-minimal-1",
                role=TestSessionRole.TRIGGER,
                is_primary=True,
                payload_kind="reasoning",
                case_payload=case_payload,
            ),
        ],
    )

    reasoning_answer = PreferenceReasoningAnswer(
        reasoning_id=reasoning_schedule.id,
        sub_preferences=[
            {"topic_id": tid, "sourced_texts": [{"text": txt, "session_id": s, "turn_id": t, "speaker": "user"}], "topic_name": name}
            for tid, name, txt, s, t in sub_prefs
        ],
        expected_super_category="日漫",
        session_id=4,
        created_at=datetime.now(),
    )
    answer_store.save_reasoning_answer(reasoning_answer)
    print(f"  已保存推理答案: 超类别=日漫, {len(sub_prefs)} 个子偏好")

    # 硬编码 stages
    reasoning_script = Script(
        schedule=reasoning_schedule,
        topics=[],
        stages=[
            Stage(description="用户询问助手：你觉得我平时喜欢看什么类型的动漫/动画？能不能帮我总结一下"),
            Stage(description="助手根据之前记录的多个动漫偏好，尝试推理出用户喜欢日漫这个超类别"),
            Stage(description="用户对助手的总结给出反馈"),
        ],
    )
    
    session = pipeline.generate_session(reasoning_script, session_id=1, total_sessions=1, user_profile=user_profile)
    conversation.sessions.append(session)
    print(f"  Session 1 (偏好推理): {len(session.turns)} turns")
    
    # Review
    print("\n[4/4] Reviewer 评估...")
    from miletalk.environment.tools.catalog import ALL_TOOLS
    review_result = reviewer.review(
        session=session,
        conversation=conversation,
        user_profile=user_profile,
        navigation_records=[],
        available_tools=ALL_TOOLS,
        formatter=pipeline.formatter,
        reasoning_max_length=cfg.REVIEW_REASONING_MAX_LENGTH,
        answer_store=answer_store,
    )
    
    # 保存结果
    if output_manager:
        output_manager.save_conversation(conversation)
        output_manager.save_answers(answer_store)
    
    print(f"\n{'='*60}")
    print(f"  完成! 输出: {output_manager.output_dir}")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
