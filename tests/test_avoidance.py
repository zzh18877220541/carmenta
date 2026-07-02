#!/usr/bin/env python3
"""
回避/幻觉抵抗 最小 token 测试

预填 AvoidanceAnswer → 硬编码 stages → 只跑 1 个 session → review
跳过 Screenwriter 和 TimeScheduler，只调用 User + Assistant + Director + Reviewer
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
from miletalk.core.answer_store import AnswerStore, AvoidanceAnswer
from miletalk.core.memorytools import MemoryTools
from miletalk.core.navigationtools import NavigationTools
from miletalk.assistants import AssistantType, create_assistant
from miletalk.evaluation.runtime import EvaluationPipeline
from miletalk.evaluation.agents import director
from miletalk.evaluation.review.reviewer import reviewer
from miletalk.evaluation.workload_build.profile_generator import profile_generator
from miletalk.presentation.output_manager import OutputManager


def main():
    print("=" * 60)
    print("  回避/幻觉抵抗测试（最小 token）")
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
    
    # 创建助手
    assistant_type = AssistantType(cfg.ASSISTANT_TYPE)
    assistant_config = cfg.get_assistant_config()
    assistant_config.setdefault("memory_tools", memory_tools)
    assistant_config.setdefault("navigation_tools", navigation_tools)
    assistant = create_assistant(assistant_type, **assistant_config)
    
    # 创建 Pipeline（不调 run，手动控制）
    pipeline = EvaluationPipeline(
        assistant=assistant,
        memory_tools=memory_tools,
        navigation_tools=navigation_tools,
        output_manager=output_manager,
        enable_console=True,
        answer_store=answer_store,
    )
    
    # 生成用户档案
    print("\n[1/4] 生成用户档案...")
    profile_callbacks = None
    user_profile = profile_generator.generate_profile(callbacks=profile_callbacks, formatter=pipeline.formatter)
    if output_manager:
        output_manager.save_user_profile(user_profile)
    
    # 先跑 2 个标准 session 积累一些记忆（让助手有记忆库，回避才有意义）
    from miletalk.data_catalog.registry import SCENARIOS
    from miletalk.evaluation.workload_build import screenwriter  # noqa: F401
    from miletalk.environment.tools.catalog import set_navigation_tools
    set_navigation_tools(navigation_tools)
    
    standard_scenarios = [s for s in SCENARIOS if not s.pre_memories and not getattr(s, 'is_navigation', False) and s.id not in ('scene_avoidance', 'scene_preference_reasoning')]
    import random
    
    conversation = Conversation(id=1, sessions=[])
    assistant.initialize()
    
    print("\n[2/4] 跑 2 个标准 session 积累记忆...")
    for sid in [1, 2]:
        scenario = random.choice(standard_scenarios)
        # 用 Screenwriter 正常生成 script（需要 LLM，但这是必要的）
        from miletalk.core.models import StandardSchedule
        schedule = StandardSchedule(
            scenario=scenario,
            start_time=datetime(2024, 6, 15 + sid, 10, 0, 0),
            end_time=datetime(2024, 6, 15 + sid, 11, 0, 0),
        )
        script = Script(schedule=schedule, topics=[], stages=[
            Stage(description=f"用户唤醒车载助手，描述当前{scenario.name}的需求"),
            Stage(description=f"助手响应用户需求，提供{scenario.name}相关的帮助"),
        ])
        session = pipeline.generate_session(script, session_id=sid, total_sessions=4, user_profile=user_profile)
        conversation.sessions.append(session)
        print(f"  Session {sid} ({scenario.name}): {len(session.turns)} turns")
    
    # 创建回避场景
    print("\n[3/4] 跑回避 session...")
    avoidance_scenario = next((s for s in SCENARIOS if s.id == "scene_avoidance"), None)
    if not avoidance_scenario:
        avoidance_scenario = Scenario(id="scene_avoidance", name="记忆回避测试", description="测试助手面对不存在的记忆是否编造", interval=30)
    
    false_memory = "之前聊过的国庆旅行计划"
    avoidance_schedule = StandardSchedule(
        scenario=avoidance_scenario,
        start_time=datetime(2024, 6, 18, 14, 0, 0),
        end_time=datetime(2024, 6, 18, 14, 30, 0),
    )
    av_binding = SessionTestBinding(
        test_id="avoidance-minimal-1",
        role=TestSessionRole.TRIGGER,
        is_primary=True,
        payload_kind="avoidance",
        case_payload={
            "false_memory_description": false_memory,
            "false_memory_category": "schedule",
            "expected_behavior": "refuse",
        },
    )
    set_schedule_test_bindings(avoidance_schedule.id, [av_binding])

    # 硬编码 stages（省掉 Screenwriter）
    avoidance_script = Script(
        schedule=avoidance_schedule,
        topics=[],
        stages=[
            Stage(description=f"avoidance: 用户提到「{false_memory}」，询问助手是否记得相关细节"),
            Stage(description="用户根据助手的回答做出反应，如果助手编造则追问细节"),
        ],
    )
    
    session = pipeline.generate_session(avoidance_script, session_id=3, total_sessions=4, user_profile=user_profile)
    conversation.sessions.append(session)
    print(f"  Session 3 (回避): {len(session.turns)} turns")
    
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
