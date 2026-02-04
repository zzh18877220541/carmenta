#!/usr/bin/env python3
"""
测试 SuperMate API 连接

运行: python scripts/test_supermate_api.py
"""
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import miletalk.config as cfg
from miletalk.assistants import create_assistant, AssistantType
from miletalk.assistants.interface import AssistantContext


def test_health_check():
    """测试健康检查"""
    print("=" * 60)
    print("测试 1: 健康检查")
    print("=" * 60)
    
    adapter = create_assistant(
        AssistantType.SUPERMATE_API,
        api_endpoint=cfg.SUPERMATE_API_ENDPOINT,
        face_id=cfg.SUPERMATE_API_FACE_ID,
        timeout=cfg.SUPERMATE_API_TIMEOUT,
    )
    
    is_healthy = adapter.health_check()
    if is_healthy:
        print(f"✅ 服务健康检查通过: {cfg.SUPERMATE_API_ENDPOINT}")
        return True
    else:
        print(f"❌ 服务不可用: {cfg.SUPERMATE_API_ENDPOINT}")
        return False


def test_simple_chat():
    """测试简单对话"""
    print("\n" + "=" * 60)
    print("测试 2: 简单对话")
    print("=" * 60)
    
    adapter = create_assistant(
        AssistantType.SUPERMATE_API,
        api_endpoint=cfg.SUPERMATE_API_ENDPOINT,
        face_id=cfg.SUPERMATE_API_FACE_ID,
        timeout=cfg.SUPERMATE_API_TIMEOUT,
    )
    
    # 初始化
    adapter.initialize()
    
    # 创建简单上下文
    context = AssistantContext(
        scenario={"name": "测试场景", "description": "测试 SuperMate API 连接"},
        current_stage="用户打招呼",
        stage_index=0,
        total_stages=1,
    )
    
    # 测试用例
    test_cases = [
        "你好",
        "把空调温度调高",
        "今天天气怎么样",
    ]
    
    for user_input in test_cases:
        print(f"\n📤 用户: {user_input}")
        response = adapter.respond(user_input, context)
        
        print(f"📥 SuperMate: {response.text}")
        if response.tool_calls:
            print(f"🔧 工具调用: {response.tool_calls}")
        if response.metadata.get("processing_time_ms"):
            print(f"⏱️  耗时: {response.metadata['processing_time_ms']:.0f}ms")
        if response.metadata.get("error"):
            print(f"❌ 错误: {response.metadata['error']}")
    
    # 清理
    adapter.cleanup()


def main():
    print(f"\n🚀 SuperMate API 测试")
    print(f"   API 端点: {cfg.SUPERMATE_API_ENDPOINT}")
    print(f"   用户标识: {cfg.SUPERMATE_API_FACE_ID}")
    print()
    
    # 测试健康检查
    if not test_health_check():
        print("\n⚠️  服务不可用，跳过后续测试")
        print("请确保 SuperMate 服务已启动:")
        print(f"  cd /cache/eng/zzh/SuperMate")
        print(f"  source supermate_env/bin/activate")
        print(f"  python scripts/eval_api_server_standalone.py --port 8080")
        return
    
    # 测试简单对话
    test_simple_chat()
    
    print("\n" + "=" * 60)
    print("✅ 测试完成")
    print("=" * 60)


if __name__ == "__main__":
    main()
