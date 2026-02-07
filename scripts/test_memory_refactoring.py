#!/usr/bin/env python3
"""
记忆系统可插拔重构 - 回归测试

验证项目:
1. 接口定义正确性 (MemoryServiceInterface 可导入、是 ABC)
2. QdrantMemoryService 实现了接口 (isinstance 检查)
3. MemoryManager 向后兼容别名仍可用
4. add_memory_item() 公开 API 正常工作
5. _add_memory 别名仍可用
6. MockMemoryService 完整功能测试
7. Mem0MemoryService 可导入 (不实际连接)
8. create_memory_service 工厂函数
9. 配置新增字段可读取
10. 所有外部调用点不再使用 _add_memory (已在 grep 中确认)
"""

import sys
import os
import asyncio

# 确保 SuperMate 项目根目录在 sys.path（需从 SuperMate 根目录运行，或用 SuperMate/venv）
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
supermate_root = os.path.join(project_root, "SuperMate")
sys.path.insert(0, supermate_root)
sys.path.insert(0, project_root)

# 切换工作目录到 SuperMate，使相对路径能正确解析
os.chdir(supermate_root)

passed = 0
failed = 0
errors = []


def test(name):
    """测试装饰器"""
    def decorator(func):
        global passed, failed, errors
        try:
            func()
            passed += 1
            print(f"  ✅ {name}")
        except Exception as e:
            failed += 1
            errors.append((name, str(e)))
            print(f"  ❌ {name}: {e}")
    return decorator


print("\n" + "=" * 60)
print("记忆系统可插拔重构 - 回归测试")
print("=" * 60)

# ================================================================
# Test 1: 接口定义正确性
# ================================================================
print("\n--- 1. 接口定义 ---")


@test("MemoryServiceInterface 可导入")
def _():
    from src.memory.interface import MemoryServiceInterface
    assert MemoryServiceInterface is not None


@test("MemoryServiceInterface 是 ABC")
def _():
    from abc import ABC
    from src.memory.interface import MemoryServiceInterface
    assert issubclass(MemoryServiceInterface, ABC)


@test("MemoryServiceInterface 定义了所有抽象方法")
def _():
    from src.memory.interface import MemoryServiceInterface
    required_methods = [
        'add_memory_item',
        'add_memory_from_conversations',
        'search_memories',
        'search_episode',
        'search_knowledge',
        'delete_memory',
        'clear_all_memories',
    ]
    for method_name in required_methods:
        assert hasattr(MemoryServiceInterface, method_name), f"Missing: {method_name}"


@test("MemoryServiceInterface 提供默认 format 方法")
def _():
    from src.memory.interface import MemoryServiceInterface
    # format 方法不是抽象的，应有默认实现
    assert 'format_context_for_agent' in dir(MemoryServiceInterface)
    assert 'format_memories_for_context' in dir(MemoryServiceInterface)
    assert 'close' in dir(MemoryServiceInterface)


@test("MemoryItem 可从 interface.py 重新导出")
def _():
    from src.memory.interface import MemoryItem
    from src.memory.base.interfaces import MemoryItem as OriginalMemoryItem
    assert MemoryItem is OriginalMemoryItem


# ================================================================
# Test 2: QdrantMemoryService 实现了接口
# ================================================================
print("\n--- 2. QdrantMemoryService ---")


@test("QdrantMemoryService 可导入")
def _():
    from src.memory.memory_manager import QdrantMemoryService
    assert QdrantMemoryService is not None


@test("QdrantMemoryService 实现了 MemoryServiceInterface")
def _():
    from src.memory.memory_manager import QdrantMemoryService
    from src.memory.interface import MemoryServiceInterface
    assert issubclass(QdrantMemoryService, MemoryServiceInterface)


@test("MemoryManager 是 QdrantMemoryService 的别名")
def _():
    from src.memory.memory_manager import QdrantMemoryService, MemoryManager
    assert MemoryManager is QdrantMemoryService


@test("QdrantMemoryService 有 add_memory_item 方法")
def _():
    from src.memory.memory_manager import QdrantMemoryService
    assert hasattr(QdrantMemoryService, 'add_memory_item')


@test("QdrantMemoryService 保留 _add_memory 别名")
def _():
    from src.memory.memory_manager import QdrantMemoryService
    assert hasattr(QdrantMemoryService, '_add_memory')
    # 确认别名指向同一个方法
    assert QdrantMemoryService._add_memory is QdrantMemoryService.add_memory_item


@test("QdrantMemoryService 有 add_memory_from_conversations 方法")
def _():
    from src.memory.memory_manager import QdrantMemoryService
    assert hasattr(QdrantMemoryService, 'add_memory_from_conversations')


# ================================================================
# Test 3: __init__.py 导出正确
# ================================================================
print("\n--- 3. __init__.py 导出 ---")


@test("从 src.memory 导入 QdrantMemoryService")
def _():
    from src.memory import QdrantMemoryService
    assert QdrantMemoryService is not None


@test("从 src.memory 导入 MemoryManager (别名)")
def _():
    from src.memory import MemoryManager
    assert MemoryManager is not None


@test("从 src.memory 导入 MemoryServiceInterface")
def _():
    from src.memory import MemoryServiceInterface
    assert MemoryServiceInterface is not None


# ================================================================
# Test 4: MockMemoryService 功能测试
# ================================================================
print("\n--- 4. MockMemoryService ---")


@test("MockMemoryService 可创建")
def _():
    from src.memory.factory import MockMemoryService
    svc = MockMemoryService()
    assert svc is not None


@test("MockMemoryService 实现了 MemoryServiceInterface")
def _():
    from src.memory.factory import MockMemoryService
    from src.memory.interface import MemoryServiceInterface
    assert issubclass(MockMemoryService, MemoryServiceInterface)


@test("MockMemoryService.add_memory_item 正常工作")
def _():
    from src.memory.factory import MockMemoryService
    svc = MockMemoryService()
    result = svc.add_memory_item("测试记忆", memory_type="preference", tags=["test"])
    assert result is True


@test("MockMemoryService.search_memories 正常工作")
def _():
    from src.memory.factory import MockMemoryService
    svc = MockMemoryService()
    svc.add_memory_item("用户喜欢22度空调", memory_type="preference", tags=["temperature"])
    svc.add_memory_item("车载知识条目", memory_type="knowledge", tags=["vehicle"])
    
    # 搜索全部
    all_results = svc.search_memories("空调")
    assert len(all_results) == 2
    
    # 按类型过滤
    pref_results = svc.search_memories("空调", memory_type_filter="preference")
    assert len(pref_results) == 1
    assert pref_results[0].memory_type == "preference"


@test("MockMemoryService.search_episode 正常工作")
def _():
    from src.memory.factory import MockMemoryService
    svc = MockMemoryService()
    svc.add_memory_item("昨天讨论了旅行计划", memory_type="episode")
    svc.add_memory_item("用户可能会问天气", memory_type="foresight")
    
    result = svc.search_episode("旅行")
    assert "episodes" in result
    assert "foresights" in result
    assert len(result["episodes"]) == 1
    assert len(result["foresights"]) == 1


@test("MockMemoryService.delete_memory 正常工作")
def _():
    from src.memory.factory import MockMemoryService
    svc = MockMemoryService()
    svc.add_memory_item("临时记忆", memory_type="text")
    
    all_mems = svc.search_memories("")
    assert len(all_mems) == 1
    mem_id = all_mems[0].id
    
    result = svc.delete_memory(mem_id)
    assert result is True
    assert len(svc.search_memories("")) == 0


@test("MockMemoryService.clear_all_memories 正常工作")
def _():
    from src.memory.factory import MockMemoryService
    svc = MockMemoryService()
    svc.add_memory_item("记忆1")
    svc.add_memory_item("记忆2")
    svc.add_memory_item("记忆3")
    
    assert len(svc.search_memories("")) == 3
    result = svc.clear_all_memories()
    assert result is True
    assert len(svc.search_memories("")) == 0


@test("MockMemoryService.format_context_for_agent 默认实现可用")
def _():
    from src.memory.factory import MockMemoryService
    from src.memory.base.interfaces import MemoryItem
    import time
    
    svc = MockMemoryService()
    context = {
        "episodes": [MemoryItem(content="昨天去了北京", tags=["episodic"], timestamp=time.time())],
        "foresights": [MemoryItem(content="用户可能会问天气", tags=["foresight"])],
    }
    
    formatted = svc.format_context_for_agent(context)
    assert "相关历史记忆" in formatted
    assert "用户行为预测" in formatted


# ================================================================
# Test 5: 工厂函数
# ================================================================
print("\n--- 5. 工厂函数 ---")


@test("create_memory_service('mock') 可创建")
def _():
    from src.memory.factory import create_memory_service
    svc = create_memory_service("mock")
    assert svc is not None


@test("create_memory_service 对未知后端抛出 ValueError")
def _():
    from src.memory.factory import create_memory_service
    try:
        create_memory_service("nonexistent_backend")
        assert False, "Should have raised ValueError"
    except ValueError as e:
        assert "nonexistent_backend" in str(e)


# ================================================================
# Test 6: Mem0MemoryService 可导入
# ================================================================
print("\n--- 6. Mem0MemoryService ---")


@test("Mem0MemoryService 类可导入")
def _():
    from src.memory.mem0_adapter import Mem0MemoryService
    assert Mem0MemoryService is not None


@test("Mem0MemoryService 实现了 MemoryServiceInterface")
def _():
    from src.memory.mem0_adapter import Mem0MemoryService
    from src.memory.interface import MemoryServiceInterface
    assert issubclass(Mem0MemoryService, MemoryServiceInterface)


# ================================================================
# Test 7: 配置字段
# ================================================================
print("\n--- 7. 配置字段 ---")


@test("SuperMateConfig 支持 memory_backend 字段")
def _():
    # SuperMateConfig 可能通过不同路径导入
    try:
        from src.supermate_service.config import SuperMateConfig
    except ImportError:
        # 回退: 直接导入配置文件
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "config",
            os.path.join(supermate_root, "src/supermate_service/config.py")
        )
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        SuperMateConfig = mod.SuperMateConfig
    config = SuperMateConfig()
    assert config.memory_backend == "qdrant"


@test("SuperMateConfig 支持 memory_backend_config 字段")
def _():
    try:
        from src.supermate_service.config import SuperMateConfig
    except ImportError:
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "config",
            os.path.join(supermate_root, "src/supermate_service/config.py")
        )
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        SuperMateConfig = mod.SuperMateConfig
    config = SuperMateConfig()
    assert config.memory_backend_config is None  # 默认 None


@test("supermate_service_config.json 包含 memory_backend 字段")
def _():
    import json
    config_path = os.path.join(project_root, "SuperMate/config/supermate_service_config.json")
    with open(config_path) as f:
        data = json.load(f)
    assert "memory_backend" in data
    assert data["memory_backend"] == "qdrant"
    assert "memory_backend_config" in data
    assert "qdrant" in data["memory_backend_config"]
    assert "mem0" in data["memory_backend_config"]


# ================================================================
# Test 8: 异步方法测试
# ================================================================
print("\n--- 8. 异步方法 ---")


@test("MockMemoryService.add_memory_from_conversations 异步可调用")
def _():
    from src.memory.factory import MockMemoryService
    
    svc = MockMemoryService()
    conversations = [
        {"user_input": "我想去北京", "assistantspeech": "好的"},
        {"user_input": "帮我查一下天气", "assistantspeech": "北京今天晴朗"}
    ]
    
    result = asyncio.run(svc.add_memory_from_conversations(conversations))
    assert result is True
    assert len(svc.search_memories("")) == 2


# ================================================================
# 结果汇总
# ================================================================
print("\n" + "=" * 60)
print(f"结果: {passed} 通过, {failed} 失败")
if errors:
    print("\n失败详情:")
    for name, error in errors:
        print(f"  ❌ {name}: {error}")
print("=" * 60 + "\n")

sys.exit(0 if failed == 0 else 1)
