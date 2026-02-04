# miletalk/assistants/supermate/adapter.py
"""
SuperMate API 适配器 - 通过 HTTP API 调用远程 SuperMate 服务

特点：
- 调用远程 SuperMate 评估 API
- 有自己的工具系统和记忆管理
- 工具调用需要映射到我们的格式
- 记忆管理是黑盒，无法获取内部操作

SuperMate Session 机制：
- 基于 face_id 的用户级 session（不是 HTTP session）
- 不同 face_id 对应不同的用户记忆和偏好
- 首次使用某个 face_id 时，API 服务器会自动注册用户
- 当 face_id 为空时，表示用户下车，会清空对话历史

API 文档: 见同目录下的 API.md
配置项: 见 miletalk/config.py 中的 SUPERMATE_API_* 配置
"""
from __future__ import annotations
from typing import Optional
from datetime import datetime
import time
import logging

from miletalk.assistants.interface import (
    AssistantInterface,
    AssistantContext,
    AssistantResponse,
)
from miletalk.config import (
    SUPERMATE_API_ENDPOINT,
    SUPERMATE_API_FACE_ID,
    SUPERMATE_API_SEAT,
    SUPERMATE_API_TIMEOUT,
)
from .api_client import SuperMateAPIClient
from .response_parser import SuperMateResponseParser
from .tool_mapper import SuperMateToolMapper

logger = logging.getLogger(__name__)


class SuperMateAPIAdapter(AssistantInterface):
    """
    SuperMate API 适配器
    
    通过 HTTP API 调用远程 SuperMate 服务进行评估。
    
    特点：
    - 调用远程 API
    - 有自己的工具系统和记忆管理
    - 工具调用需要映射到我们的格式
    - 记忆管理是黑盒
    """

    def __init__(
        self,
        api_endpoint: Optional[str] = None,
        face_id: Optional[str] = None,
        seat: Optional[str] = None,
        timeout: Optional[float] = None,
    ):
        """
        初始化 SuperMate API 适配器
        
        Args:
            api_endpoint: SuperMate API 端点（默认从 config.SUPERMATE_API_ENDPOINT 获取）
            face_id: 用户标识（默认从 config.SUPERMATE_API_FACE_ID 获取）
            seat: 座位位置（默认从 config.SUPERMATE_API_SEAT 获取）
            timeout: 请求超时时间（默认从 config.SUPERMATE_API_TIMEOUT 获取）
        """
        # 使用配置文件的默认值
        api_endpoint = api_endpoint or SUPERMATE_API_ENDPOINT
        face_id = face_id or SUPERMATE_API_FACE_ID
        seat = seat or SUPERMATE_API_SEAT
        timeout = timeout or SUPERMATE_API_TIMEOUT
        self.face_id = face_id
        self.seat = seat
        
        # 组件
        self.api_client = SuperMateAPIClient(api_endpoint, timeout)
        self.tool_mapper = SuperMateToolMapper()
        self.response_parser = SuperMateResponseParser(self.tool_mapper)
        
        # 服务状态
        self._initialized = False
    
    @property
    def assistant_type(self) -> str:
        return "supermate_api"
    
    @property
    def supports_memory_operations(self) -> bool:
        return False  # 黑盒，无法获取内部记忆操作
    
    @property
    def has_internal_tools(self) -> bool:
        return True  # 有自己的工具系统
    
    @property
    def has_internal_memory(self) -> bool:
        return True  # 有自己的记忆系统
    
    def health_check(self) -> bool:
        """检查服务是否可用"""
        return self.api_client.health_check()
    
    def initialize(self, **kwargs) -> None:
        """初始化适配器（检查服务可用性）"""
        if self.health_check():
            self._initialized = True
            print(f"✅ [SuperMate API] 服务已就绪: {self.api_client.api_endpoint}")
        else:
            self._initialized = False
            print(f"⚠️  [SuperMate API] 服务不可用: {self.api_client.api_endpoint}")
    
    def cleanup(self) -> None:
        """清理资源"""
        self.api_client.close()
        self._initialized = False
    
    def respond(
        self,
        user_input: str,
        context: AssistantContext,
        callbacks: list = None,
        formatter = None,
    ) -> AssistantResponse:
        """
        生成助手回复
        
        实现 AssistantInterface.respond() 方法
        
        注意：SuperMate 基于 face_id 维护用户级 session：
        - 不同 face_id 对应不同的用户记忆和偏好
        - 同一 face_id 的多次调用会累积对话历史
        - SuperMate 服务端自己维护会话状态
        
        Args:
            user_input: 用户输入文本
            context: 助手上下文（包含 current_time 等信息）
            callbacks: LangChain 回调（用于日志记录）
            formatter: 输出格式化器（用于控制台输出）
            
        Returns:
            AssistantResponse 包含回复文本、工具调用记录等
        """
        timestamp = datetime.now().strftime("%H:%M:%S")
        stage_desc = context.current_stage.description if hasattr(context.current_stage, 'description') else str(context.current_stage)
        current_preview = stage_desc[:50] + "..." if len(stage_desc) > 50 else stage_desc
        print(f"🤖 [{timestamp}] [SuperMate API] 助手响应阶段 [{context.stage_index + 1}/{context.total_stages}]: \"{current_preview}\"")
        print(f"    👤 用户: {self.face_id} | 座位: {self.seat}")
        
        # 如果有 context.current_time，打印出来
        if context.current_time:
            print(f"    ⏰ 模拟时间: {context.current_time.isoformat()}")
        
        # 确保服务可用
        if not self._initialized:
            self.initialize()
            if not self._initialized:
                return AssistantResponse(
                    text="抱歉，SuperMate 服务当前不可用。",
                    metadata={"error": "服务不可用"},
                )
        
        try:
            # 调用 API（传入 context.current_time 作为模拟时间）
            raw_response = self.api_client.chat(
                message=user_input,
                face_id=self.face_id,
                seat=self.seat,
                current_time=context.current_time,  # 从 context 获取模拟时间
            )
            
            # 解析响应
            response = self.response_parser.parse_and_convert(raw_response)
            
            # 输出处理时间
            processing_time = raw_response.get("processing_time_ms", 0)
            if processing_time:
                print(f"    ⏱️  SuperMate 处理耗时: {processing_time:.0f}ms")
            
            # 输出工具调用信息（使用输出层）
            raw_function_calls = response.metadata.get("raw_function_calls", [])
            if raw_function_calls:
                # 过滤掉 Logging 类型
                display_calls = [fc for fc in raw_function_calls if fc.get("type") != "Logging"]
                if display_calls:
                    if formatter:
                        for fc in display_calls:
                            formatter.tool_call_output(fc, " [SuperMate API]")
                    else:
                        print(f"    🔧 工具调用 ({len(display_calls)} 个):")
                        for i, fc in enumerate(display_calls, 1):
                            display = SuperMateToolMapper.format_tool_call_for_display(fc)
                            param_display = SuperMateToolMapper.format_param_for_display(fc)
                            if param_display:
                                print(f"       [{i}] {display} | {param_display}")
                            else:
                                print(f"       [{i}] {display}")
            
            # 输出工具结果（由 eval_api_server 自动响应生成）
            raw_tool_results = response.metadata.get("raw_tool_results", [])
            if raw_tool_results:
                if formatter:
                    for result in raw_tool_results:
                        formatter.tool_result_output(result, " [SuperMate API]")
                else:
                    print(f"    📋 工具结果 ({len(raw_tool_results)} 个):")
                    for i, result in enumerate(raw_tool_results, 1):
                        print(f"       [{i}] {result}")
            
            return response
            
        except Exception as e:
            print(f"❌ [{timestamp}] [SuperMate API] 调用失败: {e}")
            logger.exception("SuperMate API call failed")
            return AssistantResponse(
                text=f"抱歉，我遇到了一些问题：{str(e)}",
                metadata={"error": str(e)},
            )
    
    def set_user(self, face_id: str, seat: str = "driver") -> None:
        """
        切换用户
        
        SuperMate 基于 face_id 维护用户级 session，
        切换 face_id 相当于切换到另一个用户的会话。
        
        Args:
            face_id: 用户标识
            seat: 座位位置 (driver/copilot/backleft/backright)
        """
        old_face_id = self.face_id
        self.face_id = face_id
        self.seat = seat
        print(f"👤 [SuperMate API] 用户切换: {old_face_id} → {face_id} (座位: {seat})")
    
    def reset_session(self) -> bool:
        """
        重置当前用户的会话（模拟用户下车再上车）
        
        这会清空 SuperMate 服务端的对话历史，但保留记忆系统中的历史信息。
        适用于模拟"不同天"的对话场景。
        
        流程：
        1. 发送空 face_id（模拟用户下车）
        2. 等待服务端清空对话历史
        3. 重新发送原 face_id（模拟用户上车）
        
        Returns:
            是否成功重置
        """
        try:
            # 1. 发送空 face_id（用户下车）
            print(f"🚗 [SuperMate API] 重置会话: 模拟用户 {self.face_id} 下车...")
            self.api_client.send_empty_face_id(self.seat)
            
            # 2. 等待服务端处理
            time.sleep(1.0)
            
            # 3. 重新发送 face_id（用户上车）
            print(f"🚗 [SuperMate API] 重置会话: 模拟用户 {self.face_id} 上车...")
            self.api_client.send_face_id(self.face_id, self.seat)
            
            print(f"✅ [SuperMate API] 会话已重置，对话历史已清空")
            return True
            
        except Exception as e:
            print(f"❌ [SuperMate API] 重置会话失败: {e}")
            return False

    def start_session(self) -> bool:
        """模拟用户上车（注册 face_id）"""
        try:
            print(f"🚗 [SuperMate API] 会话开始: 用户 {self.face_id} 上车...")
            return self.api_client.send_face_id(self.face_id, self.seat)
        except Exception as e:
            print(f"❌ [SuperMate API] 上车失败: {e}")
            return False
    
    def end_session(self) -> bool:
        """模拟用户下车（清空 seat 绑定）"""
        try:
            print(f"🚗 [SuperMate API] 会话结束: 用户 {self.face_id} 下车...")
            return self.api_client.send_empty_face_id(self.seat)
        except Exception as e:
            print(f"❌ [SuperMate API] 下车失败: {e}")
            return False
    
    def simulate_new_day(self) -> None:
        """
        模拟新的一天开始
        
        SuperMate 会自动检测跨天并切分对话，将之前的对话提取为记忆。
        这个方法主要用于评估场景，提醒开发者 SuperMate 的跨天处理机制。
        
        注意：
        - SuperMate 使用消息时间戳来检测跨天
        - 跨天时会自动触发边界检测，将之前的对话提取为 Episode
        - 新的对话从空白状态开始，但可以通过记忆系统访问历史
        - 如果需要完全清空对话历史，请使用 reset_session()
        """
        print(f"📅 [SuperMate API] 模拟新的一天")
        print(f"   ℹ️  SuperMate 会自动检测跨天并切分对话")
        print(f"   ℹ️  之前的对话会被提取为记忆（Episode）")
        print(f"   ℹ️  如需完全清空对话历史，请调用 reset_session()")
    
    def reset_user_data(self, target: str = "all") -> bool:
        """
        重置用户数据（清理记忆、向量、对话历史等）
        
        在每次评估前调用，确保干净的测试环境。
        
        Args:
            target: 清理目标
                - "all": 清理所有数据（记忆 + 数据库 + 对话历史）【推荐】
                - "qdrant": 仅清理 Qdrant 向量记忆
                - "sqlite": 仅清理 SQLite 数据库（用户档案等）
                - "conversation": 仅清理对话历史
        
        Returns:
            是否成功
        """
        print(f"🧹 [SuperMate API] 重置用户数据: target={target}")
        result = self.api_client.reset_user_data(target)
        
        if result.get("success"):
            print(f"✅ [SuperMate API] 重置成功: {result.get('message')}")
            return True
        else:
            print(f"❌ [SuperMate API] 重置失败: {result.get('error')}")
            return False


# ============================================================
# 工厂函数
# ============================================================

def get_supermate_api_adapter(
    api_endpoint: Optional[str] = None,
    face_id: Optional[str] = None,
    seat: Optional[str] = None,
    timeout: Optional[float] = None,
) -> SuperMateAPIAdapter:
    """
    获取 SuperMate API 适配器实例
    
    所有参数都可选，默认从 config.py 中的 SUPERMATE_API_* 配置获取：
    - SUPERMATE_API_ENDPOINT: API 端点
    - SUPERMATE_API_FACE_ID: 用户标识
    - SUPERMATE_API_SEAT: 座位位置
    - SUPERMATE_API_TIMEOUT: 请求超时时间
    
    Args:
        api_endpoint: SuperMate API 端点
        face_id: 用户标识
        seat: 座位位置
        timeout: 请求超时时间（秒）
    
    Returns:
        SuperMateAPIAdapter 实例
    """
    return SuperMateAPIAdapter(
        api_endpoint=api_endpoint,
        face_id=face_id,
        seat=seat,
        timeout=timeout,
    )
