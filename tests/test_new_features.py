#!/usr/bin/env python3
"""
新功能快速测试脚本

使用方法:
    # 测试所有新功能（每种各跑一轮）
    python scripts/test_new_features.py

    # 只测试某一类
    python scripts/test_new_features.py --only temporal
    python scripts/test_new_features.py --only procedural

原理:
    通过 monkey-patch ScriptScheduleFactory.random_extract_scenario()，
    强制让记忆场景返回目标场景。配合 memory_ratio=1.0，保证每次都走
    Pre → Memory 路径且命中目标场景。
"""
import sys
import argparse
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import miletalk.config as cfg
from miletalk.evaluation.scheduler import script_schedule_factory as factory
from miletalk.resgistry import SCENARIOS, PREFERENCE_TOPICS
from miletalk.presentation.output_manager import OutputManager
from miletalk.evaluation import generate_pipeline
from miletalk.assistants import AssistantType


def find_scenario(prefix: str):
    """按 ID 前缀找到第一个匹配的场景"""
    for s in SCENARIOS:
        if s.id.startswith(prefix):
            return s
    raise ValueError(f"找不到前缀为 '{prefix}' 的场景")


def run_with_forced_scenario(test_name: str, target_scenario, num_groups: int = 2):
    """
    强制使用指定场景运行 pipeline。
    
    原理：monkey-patch random_extract_scenario()，让 use_memory=True 时
    必定返回目标场景，其余保持随机。
    """
    output_manager = OutputManager(base_dir=cfg.OUTPUT_BASE_DIR)
    
    # 清空上一次残留的运行时数据，防止旧记忆污染
    from miletalk.core.memorytools import MemoryTools
    from miletalk.core.navigationtools import NavigationTools
    _mt = MemoryTools(cfg.MEMORY_FILE)
    _mt.clear_all_memories()
    _nt = NavigationTools(cfg.NAVIGATION_FILE)
    _nt.clear_all_records()
    print(f"  [清理] 已清空旧记忆 ({cfg.MEMORY_FILE}) 和导航记录 ({cfg.NAVIGATION_FILE})")
    
    print(f"\n{'='*60}")
    print(f"  测试: {test_name}")
    print(f"  目标场景: {target_scenario.name} ({target_scenario.id})")
    print(f"  组数: {num_groups}")
    print(f"  输出: {output_manager.output_dir}")
    print(f"{'='*60}\n")
    
    # monkey-patch: 强制记忆场景返回目标
    _original_extract = factory.random_extract_scenario
    _call_count = [0]
    
    def _forced_extract(use_memory: bool):
        if use_memory:
            _call_count[0] += 1
            print(f"  [patch] 强制选中记忆场景: {target_scenario.name} (第 {_call_count[0]} 次)")
            # 需要返回一个副本，因为原方法会从列表中移除
            import copy
            return copy.deepcopy(target_scenario)
        return _original_extract(use_memory=False)
    
    factory.random_extract_scenario = _forced_extract
    
    try:
        assistant_type = AssistantType(cfg.ASSISTANT_TYPE)
        assistant_config = cfg.get_assistant_config()
        
        conversation, user_profile = generate_pipeline(
            number_of_groups=num_groups,
            output_manager=output_manager,
            enable_console=True,
            memory_file_path=cfg.MEMORY_FILE,
            clear_memory_on_exit=True,
            memory_ratio=1.0,           # 100% 记忆场景
            navigation_ratio=0.0,       # 关闭导航
            insert_range=(0, 0),        # 无间隔
            navigation_file_path=cfg.NAVIGATION_FILE,
            enable_navigation_recording=True,
            clear_navigation_on_exit=True,
            topic_counts=cfg.TOPIC_COUNTS,
            enable_checkpoint=False,
            review_reasoning_max_length=cfg.REVIEW_REASONING_MAX_LENGTH,
            assistant_type=assistant_type,
            assistant_config=assistant_config,
        )
        
        print(f"\n完成! {len(conversation.sessions)} 个会话")
    finally:
        # 恢复原方法
        factory.random_extract_scenario = _original_extract
    
    # 打印答案文件
    _print_answers()
    print(f"输出目录: {output_manager.output_dir}")
    return output_manager.output_dir


def _print_answers():
    """打印所有答案文件"""
    import os, json
    answers_dir = Path(cfg.ANSWER_STORE_DIR)
    if not answers_dir.exists():
        print("  (无答案文件)")
        return
    for root, dirs, files in os.walk(answers_dir):
        for f in files:
            if f.endswith('.json'):
                fpath = os.path.join(root, f)
                rel = os.path.relpath(fpath, answers_dir)
                try:
                    data = json.load(open(fpath, encoding='utf-8'))
                    # 简要摘要
                    if 'sourced_texts' in data:
                        texts = data['sourced_texts']
                        preview = texts[0]['text'][:60] + "..." if texts else "(空)"
                        print(f"  答案: {rel} → {preview}")
                    elif 'false_memory_description' in data:
                        print(f"  答案: {rel} → 虚假记忆: {data['false_memory_description']}")
                    elif 'expected_super_category' in data:
                        print(f"  答案: {rel} → 超类别: {data['expected_super_category']}")
                    else:
                        print(f"  答案: {rel}")
                except:
                    print(f"  答案: {rel}")


def test_temporal():
    """测试时间冲突场景"""
    scenario = find_scenario("scene_temporal_")
    output_dir = run_with_forced_scenario(
        test_name="时间冲突检测",
        target_scenario=scenario,
        num_groups=2,  # Pre + Memory = 2 组
    )
    
    # 验证关键点
    import json
    script_log = Path(output_dir) / "script.log"
    if script_log.exists():
        content = script_log.read_text()
        has_memory_topic = "memory_topic:" in content
        print(f"\n验证:")
        if has_memory_topic:
            print(f"  [警告] script.log 中出现了 memory_topic: stage — 时间冲突场景不应有此 stage")
        else:
            print(f"  [通过] script.log 中无 memory_topic: stage — 符合预期")


def test_procedural():
    """测试程序性记忆场景"""
    scenario = find_scenario("scene_procedural_")
    run_with_forced_scenario(
        test_name="程序性记忆",
        target_scenario=scenario,
        num_groups=2,
    )


def main():
    parser = argparse.ArgumentParser(description="新功能快速测试")
    parser.add_argument("--only", choices=["temporal", "procedural", "all"],
                        default="all", help="只测试指定类型")
    args = parser.parse_args()
    
    if args.only in ("all", "temporal"):
        test_temporal()
    
    if args.only in ("all", "procedural"):
        test_procedural()


if __name__ == "__main__":
    main()
