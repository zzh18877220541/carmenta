#!/usr/bin/env python3
"""
Mem0 助手适配器测试脚本

测试内容：
1. 适配器初始化
2. 基本对话（无记忆）
3. 工具调用（Function Calling）
4. 记忆存储和检索

使用方式：
    # 需要先设置环境变量或 .env 文件
    python scripts/test_mem0_adapter.py
"""

import os
import sys
from datetime import datetime
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# 加载 .env
from dotenv import load_dotenv
load_dotenv(project_root / ".env")


def test_llm_integration():
    """测试 LLM 集成（不需要 mem0）"""
    print("\n" + "=" * 60)
    print("测试 1: LLM 集成 (Function Calling)")
    print("=" * 60)
    
    from miletalk.assistants.mem0.llm_integration import Mem0LLMIntegration
    from miletalk.core.tools import get_tool_by_name
    import json
    
    base_url = os.getenv("BASE_URL")
    api_key = os.getenv("API_KEY")
    
    if not base_url or not api_key:
        print("❌ 缺少 BASE_URL 或 API_KEY 环境变量")
        return False
    
    print(f"✅ BASE_URL: {base_url}")
    print(f"✅ API_KEY: {api_key[:10]}...")
    
    # 工具执行器
    def tool_executor(name: str, args: dict) -> str:
        tool = get_tool_by_name(name)
        if tool:
            try:
                result = tool.invoke(args)
                return result if isinstance(result, str) else json.dumps(result, ensure_ascii=False)
            except Exception as e:
                return json.dumps({"error": str(e)}, ensure_ascii=False)
        return json.dumps({"error": f"未知工具: {name}"}, ensure_ascii=False)
    
    # 创建 LLM 集成
    llm = Mem0LLMIntegration(
        base_url=base_url,
        api_key=api_key,
        model=os.getenv("DEEPSEEK", "deepseek-v3-1-250821"),
        tool_executor=tool_executor,
    )
    
    # 测试对话
    test_messages = [
        "把空调温度调到26度",
        "今天天气怎么样",
        "播放周杰伦的歌",
    ]
    
    for msg in test_messages:
        print(f"\n📝 用户: {msg}")
        
        result = llm.chat_with_memory(
            user_message=msg,
            memory_context="",
            current_time=datetime.now(),
        )
        
        print(f"🤖 助手: {result['text']}")
        
        if result['tool_calls']:
            print(f"🔧 工具调用:")
            for tc in result['tool_calls']:
                print(f"   - {tc['name']}: {tc.get('args', {})}")
    
    return True


def test_mem0_adapter():
    """测试完整的 Mem0 适配器"""
    print("\n" + "=" * 60)
    print("测试 2: Mem0 完整适配器")
    print("=" * 60)
    
    mem0_key = os.getenv("MEM0_API_KEY")
    
    if not mem0_key:
        print("⚠️ MEM0_API_KEY 未设置，跳过记忆测试")
        print("   可以在 https://app.mem0.ai 获取 API Key")
        return True
    
    from miletalk.assistants.mem0 import Mem0AssistantAdapter
    from miletalk.assistants.interface import AssistantContext
    
    # 创建适配器
    adapter = Mem0AssistantAdapter(
        mem0_api_key=mem0_key,
        llm_base_url=os.getenv("BASE_URL"),
        llm_api_key=os.getenv("API_KEY"),
        llm_model=os.getenv("DEEPSEEK", "deepseek-v3-1-250821"),
        user_id="test_user",
    )
    
    # 初始化
    adapter.initialize()
    
    # 重置用户数据
    print("\n🧹 重置用户数据...")
    adapter.reset_user_data()
    
    # 测试对话
    test_cases = [
        ("我喜欢26度的空调温度", "建立偏好"),
        ("我每周三去健身房", "建立习惯"),
        ("帮我调一下空调", "应该使用记忆中的偏好"),
    ]
    
    for msg, description in test_cases:
        print(f"\n📝 [{description}] 用户: {msg}")
        
        context = AssistantContext(
            current_time=datetime.now(),
            current_stage=description,
            stage_index=0,
            total_stages=1,
        )
        
        response = adapter.respond(msg, context)
        
        print(f"🤖 助手: {response.text}")
        
        if response.tool_calls:
            print(f"🔧 工具调用: {[tc['name'] for tc in response.tool_calls]}")
    
    # 清理
    adapter.cleanup()
    
    return True


def test_factory():
    """测试工厂函数"""
    print("\n" + "=" * 60)
    print("测试 3: 工厂函数")
    print("=" * 60)
    
    from miletalk.assistants import create_assistant, AssistantType
    
    # 测试 MEM0 类型
    try:
        assistant = create_assistant(
            AssistantType.MEM0,
            user_id="factory_test",
            llm_model=os.getenv("DEEPSEEK", "deepseek-v3-1-250821"),
        )
        print(f"✅ 创建 MEM0 助手成功: {assistant.assistant_type}")
    except Exception as e:
        print(f"❌ 创建 MEM0 助手失败: {e}")
        return False
    
    # 测试 GENERIC_API 类型
    try:
        assistant = create_assistant(
            AssistantType.GENERIC_API,
            api_endpoint="http://localhost:8080",
            assistant_name="test",
        )
        print(f"✅ 创建 GENERIC_API 助手成功: {assistant.assistant_type}")
    except Exception as e:
        print(f"❌ 创建 GENERIC_API 助手失败: {e}")
        return False
    
    return True


def main():
    print("=" * 60)
    print("Mem0 助手适配器测试")
    print("=" * 60)
    
    results = []
    
    # 测试 1: LLM 集成
    results.append(("LLM 集成", test_llm_integration()))
    
    # 测试 2: 工厂函数
    results.append(("工厂函数", test_factory()))
    
    # 测试 3: 完整适配器（需要 MEM0_API_KEY）
    results.append(("Mem0 适配器", test_mem0_adapter()))
    
    # 总结
    print("\n" + "=" * 60)
    print("测试结果总结")
    print("=" * 60)
    
    for name, passed in results:
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"  {name}: {status}")
    
    all_passed = all(r[1] for r in results)
    print(f"\n总体结果: {'✅ 全部通过' if all_passed else '❌ 有测试失败'}")
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
