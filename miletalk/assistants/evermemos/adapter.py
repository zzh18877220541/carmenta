# miletalk/assistants/evermemos/adapter.py
"""
EverMemOS 适配器 - 专用车机记忆系统

特点：
- 调用外部 API
- 有自己的工具系统和记忆管理
- 工具调用需要映射到我们的格式
- 记忆管理是黑盒，无法获取内部操作
"""
from __future__ import annotations
from typing import List, Optional, Dict, Any
from datetime import datetime
import json
import requests

from miletalk.assistants.interface import (
    AssistantInterface,
    AssistantContext,
    AssistantResponse,
)
from miletalk.core.models import ToolCall


# ============================================================
# 工具映射器
# ============================================================

class EverMemOSToolMapper:
    """
    EverMemOS 工具映射器
    
    将 EverMemOS 的工具调用格式映射到我们的标准格式
    """
    
    # EverMemOS 工具名到我们的工具名的映射
    TOOL_NAME_MAP = {
        # 导航相关
        "navigate": "start_navigation",
        "navigation_query": "query_navigation_by_date",
        "search_navigation": "query_navigation_by_destination",
        
        # 车控相关
        "vehicle_control": "car_control",
        "climate_control": "car_control",
        
        # 信息查询
        "weather": "get_weather",
        "poi_search": "search_poi",
        
        # 通讯相关
        "call": "make_phone_call",
        "message": "send_message",
        
        # 媒体相关
        "play_music": "play_music",
        
        # 其他
        "reminder": "set_reminder",
    }
    
    def map_tool_call(self, evermemos_action: Dict[str, Any]) -> Dict[str, Any]:
        """
        将单个 EverMemOS action 映射到我们的工具调用格式
        
        Args:
            evermemos_action: EverMemOS 的 action 格式
                {
                    "action_type": "navigate",
                    "parameters": {"destination": "..."},
                    "result": "..."
                }
        
        Returns:
            我们的工具调用格式
            {
                "name": "start_navigation",
                "args": {"destination": "..."},
                "result": "..."
            }
        """
        action_type = evermemos_action.get("action_type", "")
        parameters = evermemos_action.get("parameters", {})
        result = evermemos_action.get("result", "")
        
        # 映射工具名
        tool_name = self.TOOL_NAME_MAP.get(action_type, action_type)
        
        # 映射参数（某些工具可能需要参数转换）
        mapped_args = self._map_parameters(action_type, parameters)
        
        return {
            "name": tool_name,
            "args": mapped_args,
            "result": result,
        }
    
    def _map_parameters(self, action_type: str, parameters: Dict) -> Dict:
        """映射参数（处理不同系统的参数命名差异）"""
        # 大多数情况下直接返回原参数
        # 特殊情况在这里处理
        
        if action_type == "vehicle_control":
            # EverMemOS 可能使用不同的参数名
            return {
                "function": parameters.get("control_type", parameters.get("function", "")),
                "action": parameters.get("action", ""),
            }
        
        if action_type == "climate_control":
            # 气候控制映射到 car_control
            return {
                "function": "air_conditioning",
                "action": parameters.get("action", "on"),
                "temperature": parameters.get("temperature"),
            }
        
        return parameters
    
    def map_tool_calls(self, evermemos_actions: List[Dict]) -> List[Dict]:
        """
        映射多个 EverMemOS actions
        
        Args:
            evermemos_actions: EverMemOS actions 列表
        
        Returns:
            我们的工具调用格式列表
        """
        return [self.map_tool_call(action) for action in evermemos_actions]


# ============================================================
# EverMemOSAdapter 类
# ============================================================

class EverMemOSAdapter(AssistantInterface):
    """
    EverMemOS 适配器
    
    特点：
    - 调用外部 API
    - 有自己的工具系统和记忆管理
    - 工具调用需要映射到我们的格式
    - 记忆管理是黑盒
    """

    def __init__(
        self,
        api_endpoint: str,
        api_key: str,
        timeout: int = 30,
        user_id: str = None,
    ):
        """
        初始化 EverMemOS 适配器
        
        Args:
            api_endpoint: EverMemOS API 端点
            api_key: API 密钥
            timeout: 请求超时时间（秒）
            user_id: 用户 ID（可选，用于多用户场景）
        """
        self.api_endpoint = api_endpoint.rstrip("/")
        self.api_key = api_key
        self.timeout = timeout
        self.user_id = user_id or "default_user"
        
        self.tool_mapper = EverMemOSToolMapper()
        
        # 会话 ID（用于维护对话上下文）
        self._session_id: Optional[str] = None
    
    @property
    def assistant_type(self) -> str:
        return "evermemos"
    
    @property
    def supports_memory_operations(self) -> bool:
        return False  # 黑盒，无法获取内部记忆操作
    
    @property
    def has_internal_tools(self) -> bool:
        return True  # 有自己的工具系统
    
    @property
    def has_internal_memory(self) -> bool:
        return True  # 有自己的记忆系统
    
    def initialize(self, **kwargs) -> None:
        """初始化会话"""
        # 创建新会话
        try:
            response = self._call_api("/sessions", method="POST", data={
                "user_id": self.user_id,
            })
            self._session_id = response.get("session_id")
            print(f"🔗 [EverMemOS] 会话已创建: {self._session_id}")
        except Exception as e:
            print(f"⚠️  [EverMemOS] 会话创建失败: {e}")
            self._session_id = None
    
    def cleanup(self) -> None:
        """清理会话"""
        if self._session_id:
            try:
                self._call_api(f"/sessions/{self._session_id}", method="DELETE")
                print(f"🔗 [EverMemOS] 会话已关闭: {self._session_id}")
            except Exception as e:
                print(f"⚠️  [EverMemOS] 会话关闭失败: {e}")
            finally:
                self._session_id = None
    
    def _call_api(
        self,
        endpoint: str,
        method: str = "POST",
        data: Dict = None,
    ) -> Dict:
        """
        调用 EverMemOS API
        
        Args:
            endpoint: API 端点（相对路径）
            method: HTTP 方法
            data: 请求数据
        
        Returns:
            API 响应
        """
        url = f"{self.api_endpoint}{endpoint}"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        
        try:
            if method == "GET":
                response = requests.get(url, headers=headers, timeout=self.timeout)
            elif method == "POST":
                response = requests.post(url, headers=headers, json=data, timeout=self.timeout)
            elif method == "DELETE":
                response = requests.delete(url, headers=headers, timeout=self.timeout)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"EverMemOS API 调用失败: {e}")
    
    def _build_request(
        self,
        user_input: str,
        context: AssistantContext,
    ) -> Dict:
        """
        构建 EverMemOS API 请求
        
        Args:
            user_input: 用户输入
            context: 助手上下文
        
        Returns:
            API 请求数据
        """
        # 构建对话历史
        messages = []
        for turn in context.turns:
            role = "user" if turn.speaker == "user" else "assistant"
            messages.append({
                "role": role,
                "content": turn.text or "",
            })
        
        # 添加当前用户输入
        messages.append({
            "role": "user",
            "content": user_input,
        })
        
        # 构建请求
        request = {
            "session_id": self._session_id,
            "user_id": self.user_id,
            "messages": messages,
            "context": {
                "scenario": context.scenario,
                "current_time": context.current_time.isoformat() if context.current_time else None,
                "stage": context.current_stage,
            },
        }
        
        # 如果有用户档案，添加到请求中
        if context.user_profile:
            request["user_profile"] = context.user_profile.model_dump(mode="json")
        
        return request
    
    def _parse_response(self, raw_response: Dict) -> AssistantResponse:
        """
        解析 EverMemOS API 响应
        
        Args:
            raw_response: API 原始响应
        
        Returns:
            AssistantResponse
        """
        # 提取回复文本
        text = raw_response.get("response", raw_response.get("text", ""))
        
        # 提取并映射工具调用
        actions = raw_response.get("actions", [])
        tool_calls = self.tool_mapper.map_tool_calls(actions)
        
        # 提取主要工具调用（如导航）
        primary_tool_call = None
        navigation_destination = None
        
        for tc in tool_calls:
            if tc.get("name") == "start_navigation":
                primary_tool_call = ToolCall(
                    name="start_navigation",
                    arguments=tc.get("args", {}),
                )
                navigation_destination = tc.get("args", {}).get("destination")
                break
        
        # 提取导航工具结果
        navigation_tool_results = [
            tc for tc in tool_calls
            if tc.get("name") in {"query_navigation_by_date", "query_navigation_by_destination"}
        ]
        
        return AssistantResponse(
            text=text,
            tool_calls=tool_calls,
            primary_tool_call=primary_tool_call,
            navigation_destination=navigation_destination,
            navigation_tool_results=navigation_tool_results,
            memory_operations=None,  # 黑盒，无法获取
            metadata={"raw_response": raw_response},
        )
    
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
        """
        timestamp = datetime.now().strftime("%H:%M:%S")
        stage_desc = context.current_stage.description if hasattr(context.current_stage, 'description') else str(context.current_stage)
        current_preview = stage_desc[:50] + "..." if len(stage_desc) > 50 else stage_desc
        print(f"🤖 [{timestamp}] [EverMemOS] 助手响应阶段 [{context.stage_index + 1}/{context.total_stages}]: \"{current_preview}\"")
        
        # 确保有会话
        if not self._session_id:
            self.initialize()
        
        # 构建请求
        request = self._build_request(user_input, context)
        
        try:
            # 调用 API
            raw_response = self._call_api("/chat", data=request)
            
            # 解析响应
            response = self._parse_response(raw_response)
            
            # 输出工具调用信息
            if response.tool_calls and formatter:
                for tc in response.tool_calls:
                    formatter.tool_call_output(tc, " [EverMemOS]")
                    if tc.get("result"):
                        formatter.tool_result_output(tc.get("result"), " [EverMemOS]")
            
            return response
            
        except Exception as e:
            print(f"❌ [{timestamp}] [EverMemOS] API 调用失败: {e}")
            # 返回错误响应
            return AssistantResponse(
                text=f"抱歉，我遇到了一些问题：{str(e)}",
                metadata={"error": str(e)},
            )


# ============================================================
# 工厂函数
# ============================================================

def get_evermemos_adapter(
    api_endpoint: str,
    api_key: str,
    timeout: int = 30,
    user_id: str = None,
) -> EverMemOSAdapter:
    """
    获取 EverMemOS 适配器实例
    
    Args:
        api_endpoint: EverMemOS API 端点
        api_key: API 密钥
        timeout: 请求超时时间（秒）
        user_id: 用户 ID（可选）
    
    Returns:
        EverMemOSAdapter 实例
    """
    return EverMemOSAdapter(
        api_endpoint=api_endpoint,
        api_key=api_key,
        timeout=timeout,
        user_id=user_id,
    )
