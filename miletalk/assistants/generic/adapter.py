# miletalk/assistants/generic/adapter.py
"""
通用 API 助手适配器 - 支持任何符合 MileTalk Assistant Protocol 的助手系统

使用方式：
1. 直接使用（如果助手完全符合协议）：
   adapter = GenericAPIAdapter(api_endpoint="http://your-assistant:8080")

2. 自定义 ResponseMapper（如果响应格式不同）：
   mapper = ResponseMapper(
       text_field="reply",
       tool_calls_field="function_calls",
   )
   adapter = GenericAPIAdapter(
       api_endpoint="http://your-assistant:8080",
       response_mapper=mapper,
   )

3. 继承并完全自定义：
   class MyAssistantAdapter(GenericAPIAdapter):
       def _transform_response(self, raw_response):
           # 自定义转换逻辑
           ...

协议文档：docs/ASSISTANT_PROTOCOL.md
"""
from __future__ import annotations
from abc import ABC
from typing import Dict, Any, Optional, List, Callable
from datetime import datetime
import requests
import logging

from miletalk.assistants.interface import (
    AssistantInterface,
    AssistantContext,
    AssistantResponse,
)
from miletalk.core.models import ToolCall

logger = logging.getLogger(__name__)


# ============================================================
# ResponseMapper - 响应格式适配器
# ============================================================

class ResponseMapper:
    """
    响应格式映射器
    
    用于将不同助手的响应格式转换为 MileTalk 标准格式。
    支持从 /capabilities 声明自动构建。
    
    使用方式：
    1. 从 capabilities 自动构建（推荐）：
       mapper = ResponseMapper.from_capabilities(capabilities_dict)
    
    2. 简单字段映射：
       mapper = ResponseMapper(
           text_field="reply",
           tool_calls_field="actions",
       )
    
    3. 完整的工具格式映射：
       mapper = ResponseMapper(
           text_field="reply",
           tool_calls_field="function_calls",
           tool_name_field="type",
           tool_args_fields=["domain", "action", "param"],
           tool_name_mapping={"CarControl": "car_control"},
       )
    
    4. 预设格式：
       mapper = ResponseMapper.supermate_style()
       mapper = ResponseMapper.openai_style()
    """
    
    def __init__(
        self,
        text_field: str = "response",
        tool_calls_field: str = "tool_calls",
        memory_operations_field: Optional[str] = "memory_operations",
        # 工具调用结构映射
        tool_name_field: str = "name",
        tool_args_fields: Optional[List[str]] = None,
        tool_result_field: str = "result",
        tool_name_mapping: Optional[Dict[str, str]] = None,
        # 自定义转换函数（优先级最高）
        tool_call_transformer: Optional[Callable[[Dict], Dict]] = None,
        memory_op_transformer: Optional[Callable[[Dict], Dict]] = None,
    ):
        """
        初始化响应映射器
        
        Args:
            text_field: 回复文本的字段名
            tool_calls_field: 工具调用数组的字段名
            memory_operations_field: 记忆操作的字段名（None 表示不解析）
            tool_name_field: 工具名称字段（默认 "name"）
            tool_args_fields: 参数字段列表（None 表示使用 "arguments" 或 "args"）
            tool_result_field: 结果字段（默认 "result"）
            tool_name_mapping: 工具名称映射（助手格式 -> MileTalk 标准）
            tool_call_transformer: 自定义工具调用转换函数
            memory_op_transformer: 自定义记忆操作转换函数
        """
        self.text_field = text_field
        self.tool_calls_field = tool_calls_field
        self.memory_operations_field = memory_operations_field
        
        # 工具调用结构映射
        self.tool_name_field = tool_name_field
        self.tool_args_fields = tool_args_fields
        self.tool_result_field = tool_result_field
        self.tool_name_mapping = tool_name_mapping or {}
        
        # 自定义转换函数
        self.tool_call_transformer = tool_call_transformer
        self.memory_op_transformer = memory_op_transformer
    
    def extract_text(self, raw_response: Dict) -> str:
        """提取回复文本"""
        return raw_response.get(self.text_field, "")
    
    def extract_tool_calls(self, raw_response: Dict) -> List[Dict]:
        """提取并转换工具调用"""
        raw_calls = raw_response.get(self.tool_calls_field, [])
        if not raw_calls:
            return []
        
        # 优先使用自定义转换函数
        if self.tool_call_transformer:
            return [self.tool_call_transformer(tc) for tc in raw_calls]
        
        # 使用结构映射转换
        return [self._transform_tool_call(tc) for tc in raw_calls]
    
    def _transform_tool_call(self, tc: Dict) -> Dict:
        """使用结构映射转换单个工具调用"""
        # 1. 提取工具名称
        raw_name = tc.get(self.tool_name_field, "")
        
        # 2. 映射工具名称
        name = self.tool_name_mapping.get(raw_name, raw_name)
        if not name and "name" in tc:
            name = tc["name"]
        
        # 3. 提取参数
        if self.tool_args_fields:
            # 从指定字段收集参数
            args = {}
            for field in self.tool_args_fields:
                if field in tc:
                    args[field] = tc[field]
        else:
            # 使用标准字段
            args = tc.get("arguments", tc.get("args", {}))
        
        # 4. 提取结果
        result = tc.get(self.tool_result_field)
        
        return {
            "name": name.lower() if name else "",
            "args": args,
            "result": result,
        }
    
    def extract_memory_operations(self, raw_response: Dict) -> Optional[List[Dict]]:
        """提取并转换记忆操作"""
        if not self.memory_operations_field:
            return None
        
        raw_ops = raw_response.get(self.memory_operations_field, [])
        if not raw_ops:
            return None
        
        if self.memory_op_transformer:
            return [self.memory_op_transformer(op) for op in raw_ops]
        
        return raw_ops
    
    # ========== 从 capabilities 构建 ==========
    
    @classmethod
    def from_capabilities(cls, capabilities: Dict) -> Optional["ResponseMapper"]:
        """
        从 /capabilities 声明构建 ResponseMapper
        
        这是推荐的方式：助手在 capabilities 中声明格式，
        MileTalk 自动构建映射器。
        
        Args:
            capabilities: /capabilities 接口返回的数据
            
        Returns:
            ResponseMapper 实例，如果声明不完整则返回 None
        """
        response_format = capabilities.get("response_format")
        if not response_format:
            return None
        
        # 文本字段
        text_field = response_format.get("text_field", "response")
        
        # 工具调用配置
        tool_calls_config = response_format.get("tool_calls", {})
        if not tool_calls_config.get("enabled", True):
            tool_calls_field = None
        else:
            tool_calls_field = tool_calls_config.get("field", "tool_calls")
        
        # 工具调用结构
        structure = tool_calls_config.get("structure", {})
        tool_name_field = structure.get("name_field", "name")
        tool_args_fields = structure.get("args_fields")  # 可能为 None
        tool_result_field = structure.get("result_field", "result")
        
        # ⭐ 关键：工具名称映射
        tool_name_mapping = tool_calls_config.get("name_mapping", {})
        
        # 记忆操作配置
        memory_ops_config = response_format.get("memory_operations", {})
        if not memory_ops_config.get("enabled", False):
            memory_operations_field = None
        else:
            memory_operations_field = memory_ops_config.get("field", "memory_operations")
        
        return cls(
            text_field=text_field,
            tool_calls_field=tool_calls_field or "tool_calls",
            memory_operations_field=memory_operations_field,
            tool_name_field=tool_name_field,
            tool_args_fields=tool_args_fields,
            tool_result_field=tool_result_field,
            tool_name_mapping=tool_name_mapping,
        )
    
    # ========== 预设格式 ==========
    
    @classmethod
    def standard(cls) -> "ResponseMapper":
        """MileTalk 标准格式"""
        return cls()
    
    @classmethod
    def supermate_style(cls) -> "ResponseMapper":
        """SuperMate 风格格式"""
        return cls(
            text_field="response",
            tool_calls_field="function_calls",
            memory_operations_field=None,
            tool_name_field="type",
            tool_args_fields=["domain", "action", "param", "params"],
            tool_name_mapping={
                "CarControl": "car_control",
                "Navigation": "start_navigation",
                "MediaControl": "music_play",
                "Search": "search_poi",
                "Weather": "get_weather",
            },
        )
    
    @classmethod
    def openai_style(cls) -> "ResponseMapper":
        """OpenAI Function Calling 风格"""
        def transform_tool(tc: Dict) -> Dict:
            if "function" in tc:
                func = tc["function"]
                args = func.get("arguments", {})
                # OpenAI 返回的 arguments 可能是 JSON 字符串
                if isinstance(args, str):
                    import json
                    try:
                        args = json.loads(args)
                    except:
                        pass
                return {
                    "name": func.get("name", ""),
                    "args": args,
                    "result": tc.get("result"),
                }
            return tc
        
        return cls(
            text_field="content",
            tool_calls_field="tool_calls",
            tool_call_transformer=transform_tool,
        )


class GenericAPIAdapter(AssistantInterface):
    """
    通用 API 助手适配器
    
    支持任何符合 MileTalk Assistant Protocol 的助手系统。
    
    协议要求的端点：
    - POST /chat: 核心对话接口
    - GET /health: 健康检查
    - POST /reset: 重置用户数据
    - POST /session/start: 会话开始（可选）
    - POST /session/end: 会话结束（可选）
    - GET /capabilities: 能力声明（可选，用于格式适配）
    
    兼容性：
    - 通过 ResponseMapper 支持不同的响应格式
    - 可以从 /capabilities 自动获取格式声明
    - 也可以手动指定 ResponseMapper
    """
    
    # 协议版本
    PROTOCOL_VERSION = "1.1"
    
    def __init__(
        self,
        api_endpoint: str,
        user_id: str = "miletalk_eval",
        timeout: float = 60.0,
        assistant_name: str = "generic",
        response_mapper: Optional[ResponseMapper] = None,
    ):
        """
        初始化通用 API 适配器
        
        Args:
            api_endpoint: 助手 API 端点 (如 http://localhost:8080)
            user_id: 用户标识（用于区分不同用户的记忆）
            timeout: 请求超时时间（秒）
            assistant_name: 助手名称（用于日志）
            response_mapper: 响应格式映射器（None 则自动检测或使用标准格式）
        """
        self.api_endpoint = api_endpoint.rstrip("/")
        self.user_id = user_id
        self.timeout = timeout
        self.assistant_name = assistant_name
        
        # 响应格式映射器
        self._response_mapper = response_mapper
        
        # 当前会话 ID
        self._current_session_id: Optional[str] = None
        
        # 助手能力缓存
        self._capabilities: Optional[Dict] = None
        
        # HTTP Session
        self._session = requests.Session()
        self._session.headers.update({"Content-Type": "application/json"})
        
        # 状态
        self._initialized = False
    
    # ========== AssistantInterface 实现 ==========
    
    @property
    def assistant_type(self) -> str:
        return f"generic_api:{self.assistant_name}"
    
    @property
    def supports_memory_operations(self) -> bool:
        """是否支持返回记忆操作（取决于助手能力声明）"""
        if self._capabilities:
            memory_info = self._capabilities.get("features", {}).get("memory", {})
            return memory_info.get("operations_visible", False)
        return False
    
    @property
    def has_internal_tools(self) -> bool:
        """是否有内部工具系统"""
        return True  # 假设外部助手都有自己的工具系统
    
    @property
    def has_internal_memory(self) -> bool:
        """是否有内部记忆管理"""
        return True  # 假设外部助手都有自己的记忆系统
    
    def initialize(self, **kwargs) -> None:
        """初始化适配器（检查服务可用性，获取能力声明，配置 ResponseMapper）"""
        # 健康检查
        if self.health_check():
            self._initialized = True
            print(f"✅ [{self.assistant_name}] 服务已就绪: {self.api_endpoint}")
        else:
            self._initialized = False
            print(f"⚠️  [{self.assistant_name}] 服务不可用: {self.api_endpoint}")
            return
        
        # 获取能力声明
        self._capabilities = self.get_capabilities()
        if self._capabilities:
            features = self._capabilities.get("features", {})
            print(f"   📋 能力声明:")
            print(f"      • 时间注入: {'支持' if features.get('time_injection') else '不支持'}")
            print(f"      • 会话管理: {'支持' if features.get('session_management') else '不支持'}")
            
            # 从 capabilities 构建 ResponseMapper（如果没有手动指定）
            if self._response_mapper is None:
                self._response_mapper = self._build_mapper_from_capabilities(self._capabilities)
                if self._response_mapper:
                    print(f"   🔄 已从 capabilities 配置响应格式映射")
        
        # 使用默认 Mapper
        if self._response_mapper is None:
            self._response_mapper = ResponseMapper.standard()
            print(f"   🔄 使用标准响应格式")
    
    def _build_mapper_from_capabilities(self, capabilities: Dict) -> Optional[ResponseMapper]:
        """从 capabilities 声明构建 ResponseMapper"""
        response_format = capabilities.get("response_format")
        if not response_format:
            return None
        
        text_field = response_format.get("text_field", "response")
        
        tool_calls_config = response_format.get("tool_calls", {})
        tool_calls_field = tool_calls_config.get("field", "tool_calls") if tool_calls_config.get("enabled", True) else None
        
        memory_ops_config = response_format.get("memory_operations", {})
        memory_ops_field = memory_ops_config.get("field", "memory_operations") if memory_ops_config.get("enabled", False) else None
        
        return ResponseMapper(
            text_field=text_field,
            tool_calls_field=tool_calls_field or "tool_calls",
            memory_operations_field=memory_ops_field,
        )
    
    def cleanup(self) -> None:
        """清理资源"""
        # 结束当前会话
        if self._current_session_id:
            self.end_session()
        
        self._session.close()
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
        """
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # 日志输出
        stage_desc = context.current_stage.description if hasattr(context.current_stage, 'description') else str(context.current_stage)
        current_preview = stage_desc[:50] + "..." if len(stage_desc) > 50 else stage_desc
        print(f"🤖 [{timestamp}] [{self.assistant_name}] 助手响应阶段 [{context.stage_index + 1}/{context.total_stages}]: \"{current_preview}\"")
        
        if context.current_time:
            print(f"    ⏰ 模拟时间: {context.current_time.isoformat()}")
        
        # 确保服务可用
        if not self._initialized:
            self.initialize()
            if not self._initialized:
                return AssistantResponse(
                    text=f"抱歉，{self.assistant_name} 服务当前不可用。",
                    metadata={"error": "服务不可用"},
                )
        
        try:
            # 构建请求
            payload = self._build_chat_request(user_input, context)
            
            # 发送请求
            raw_response = self._send_chat_request(payload)
            
            # 转换响应
            response = self._transform_response(raw_response)
            
            # 输出处理时间
            processing_time = raw_response.get("metadata", {}).get("processing_time_ms", 0)
            if not processing_time:
                processing_time = raw_response.get("processing_time_ms", 0)
            if processing_time:
                print(f"    ⏱️  处理耗时: {processing_time:.0f}ms")
            
            # 输出工具调用信息
            if response.tool_calls and formatter:
                for tc in response.tool_calls:
                    formatter.tool_call_output(tc, f" [{self.assistant_name}]")
            
            return response
            
        except Exception as e:
            print(f"❌ [{timestamp}] [{self.assistant_name}] 调用失败: {e}")
            logger.exception(f"{self.assistant_name} API call failed")
            return AssistantResponse(
                text=f"抱歉，我遇到了一些问题：{str(e)}",
                metadata={"error": str(e)},
            )
    
    # ========== 协议方法 ==========
    
    def health_check(self) -> bool:
        """
        健康检查 (GET /health)
        
        协议要求：必须实现
        """
        try:
            resp = self._session.get(
                f"{self.api_endpoint}/health",
                timeout=5
            )
            if resp.status_code == 200:
                data = resp.json()
                return data.get("status") == "ok"
            return False
        except Exception as e:
            logger.warning(f"[{self.assistant_name}] Health check failed: {e}")
            return False
    
    def reset_user_data(self, target: str = "all") -> bool:
        """
        重置用户数据 (POST /reset)
        
        协议要求：必须实现
        
        Args:
            target: 重置目标 (all, memory, conversation)
        """
        try:
            print(f"🧹 [{self.assistant_name}] 重置用户数据: target={target}")
            resp = self._session.post(
                f"{self.api_endpoint}/reset",
                json={
                    "user_id": self.user_id,
                    "target": target,
                },
                timeout=30
            )
            result = resp.json()
            
            if result.get("success"):
                print(f"✅ [{self.assistant_name}] 重置成功")
                return True
            else:
                print(f"❌ [{self.assistant_name}] 重置失败: {result.get('error')}")
                return False
                
        except Exception as e:
            print(f"❌ [{self.assistant_name}] 重置请求失败: {e}")
            return False
    
    def start_session(self, session_id: Optional[str] = None) -> bool:
        """
        会话开始 (POST /session/start)
        
        协议要求：推荐实现
        """
        if session_id is None:
            session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        self._current_session_id = session_id
        
        try:
            print(f"🚗 [{self.assistant_name}] 会话开始: {session_id}")
            resp = self._session.post(
                f"{self.api_endpoint}/session/start",
                json={
                    "user_id": self.user_id,
                    "session_id": session_id,
                },
                timeout=10
            )
            return resp.status_code == 200
        except requests.exceptions.RequestException:
            # 端点不存在，忽略（可选接口）
            logger.debug(f"[{self.assistant_name}] /session/start not implemented")
            return True
        except Exception as e:
            logger.warning(f"[{self.assistant_name}] Session start failed: {e}")
            return False
    
    def end_session(self) -> bool:
        """
        会话结束 (POST /session/end)
        
        协议要求：推荐实现
        """
        if not self._current_session_id:
            return True
        
        try:
            print(f"🚗 [{self.assistant_name}] 会话结束: {self._current_session_id}")
            resp = self._session.post(
                f"{self.api_endpoint}/session/end",
                json={
                    "user_id": self.user_id,
                    "session_id": self._current_session_id,
                },
                timeout=10
            )
            self._current_session_id = None
            return resp.status_code == 200
        except requests.exceptions.RequestException:
            # 端点不存在，忽略（可选接口）
            self._current_session_id = None
            return True
        except Exception as e:
            logger.warning(f"[{self.assistant_name}] Session end failed: {e}")
            self._current_session_id = None
            return False
    
    # ========== 记忆快照（Bad Case 重放） ==========
    
    @property
    def supports_memory_snapshot(self) -> bool:
        """通过探测 /memories/export 端点判断是否支持"""
        try:
            resp = self._session.get(
                f"{self.api_endpoint}/memories/export",
                params={"user_id": self.user_id},
                timeout=5,
            )
            return resp.status_code == 200
        except Exception:
            return False
    
    def export_memories(self, user_id: str = "miletalk_eval") -> List[Dict[str, Any]]:
        """GET /memories/export"""
        try:
            resp = self._session.get(
                f"{self.api_endpoint}/memories/export",
                params={"user_id": user_id or self.user_id},
                timeout=30,
            )
            if resp.status_code == 200:
                data = resp.json()
                if data.get("success"):
                    return data.get("memories", [])
            logger.warning(f"[{self.assistant_name}] 导出记忆失败: HTTP {resp.status_code}")
            return []
        except Exception as e:
            logger.warning(f"[{self.assistant_name}] 导出记忆请求失败: {e}")
            return []
    
    def import_memories(self, memories: List[Dict[str, Any]], user_id: str = "miletalk_eval") -> bool:
        """POST /memories/import"""
        try:
            resp = self._session.post(
                f"{self.api_endpoint}/memories/import",
                json={"user_id": user_id or self.user_id, "memories": memories},
                timeout=60,
            )
            if resp.status_code == 200:
                data = resp.json()
                return data.get("success", False)
            logger.warning(f"[{self.assistant_name}] 导入记忆失败: HTTP {resp.status_code}")
            return False
        except Exception as e:
            logger.warning(f"[{self.assistant_name}] 导入记忆请求失败: {e}")
            return False
    
    def get_capabilities(self) -> Optional[Dict]:
        """
        获取能力声明 (GET /capabilities)
        
        协议要求：推荐实现
        """
        try:
            resp = self._session.get(
                f"{self.api_endpoint}/capabilities",
                timeout=5
            )
            if resp.status_code == 200:
                return resp.json()
            return None
        except Exception:
            return None
    
    # ========== 请求/响应处理 ==========
    
    def _build_chat_request(
        self,
        user_input: str,
        context: AssistantContext,
    ) -> Dict[str, Any]:
        """
        构建 /chat 请求体
        
        注意：根据协议设计，不包含 user_profile。
        黑盒助手应通过对话逐步了解用户，而不是直接获取用户档案。
        
        子类可以覆盖此方法来自定义请求格式。
        """
        payload = {
            "message": user_input,
            "user_id": self.user_id,
        }
        
        # 会话 ID
        if self._current_session_id:
            payload["session_id"] = self._current_session_id
        
        # 时间注入（协议核心要求）
        if context.current_time:
            payload["current_time"] = context.current_time.isoformat()
        
        # 位置注入（供外部助手初始化导航起点）
        if context.current_location:
            payload["current_location"] = context.current_location
        
        # 场景上下文注入（供外部助手的世界知识工具）
        if context.scenario:
            payload["scenario_description"] = context.scenario.get("description", "")
        if context.user_profile and context.user_profile.city:
            payload["user_city"] = context.user_profile.city
        
        # 最近对话历史（供路况等需要上下文的工具）
        if context.turns:
            recent = context.turns[-4:]
            lines = []
            for t in recent:
                speaker = "用户" if getattr(t, "speaker", "") == "user" else "助手"
                text = getattr(t, "text", "") or ""
                if text:
                    lines.append(f"{speaker}: {text}")
            if lines:
                payload["recent_conversation"] = "\n".join(lines)
        
        return payload
    
    def _send_chat_request(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        发送 /chat 请求
        
        子类可以覆盖此方法来自定义请求行为
        """
        try:
            resp = self._session.post(
                f"{self.api_endpoint}/chat",
                json=payload,
                timeout=self.timeout
            )
            return resp.json()
            
        except requests.Timeout:
            logger.error(f"[{self.assistant_name}] Request timeout after {self.timeout}s")
            return {"success": False, "error": "请求超时"}
        except requests.RequestException as e:
            logger.error(f"[{self.assistant_name}] Request failed: {e}")
            return {"success": False, "error": str(e)}
    
    def _transform_response(self, raw_response: Dict[str, Any]) -> AssistantResponse:
        """
        将原始响应转换为 AssistantResponse
        
        使用 ResponseMapper 处理不同的响应格式。
        子类可以覆盖此方法来完全自定义转换逻辑。
        """
        # 检查请求是否成功
        if not raw_response.get("success", True):
            return AssistantResponse(
                text=f"请求失败: {raw_response.get('error', '未知错误')}",
                metadata={"error": raw_response.get("error")},
            )
        
        # 使用 ResponseMapper 提取数据
        mapper = self._response_mapper or ResponseMapper.standard()
        
        # 提取回复文本
        text = mapper.extract_text(raw_response)
        
        # 提取工具调用
        tool_calls = mapper.extract_tool_calls(raw_response)
        
        # 提取记忆操作（可能为 None）
        memory_operations = mapper.extract_memory_operations(raw_response)
        
        # 解析主要工具调用（导航等关键行为）
        primary_tool_call = self._extract_primary_tool_call(tool_calls)
        
        # 解析导航相关结果
        navigation_results = self._extract_navigation_results(tool_calls)
        
        return AssistantResponse(
            text=text,
            tool_calls=tool_calls,
            primary_tool_call=primary_tool_call,
            memory_operations=memory_operations,
            navigation_tool_results=navigation_results,
            metadata=raw_response.get("metadata", {}),
        )
    
    def _extract_primary_tool_call(self, tool_calls: List[Dict]) -> Optional[ToolCall]:
        """提取主要工具调用（如导航）"""
        PRIMARY_TOOLS = {"start_navigation", "navigation"}
        
        for tc in tool_calls:
            if tc.get("name") in PRIMARY_TOOLS:
                return ToolCall(
                    name=tc["name"],
                    arguments=tc.get("args", {}),
                )
        return None
    
    def _extract_navigation_results(self, tool_calls: List[Dict]) -> List[Dict]:
        """提取导航相关工具结果"""
        NAV_TOOLS = {
            "query_navigation_by_date",
            "query_navigation_by_destination",
            "calculate_date",
        }
        
        results = []
        for tc in tool_calls:
            if tc.get("name") in NAV_TOOLS:
                results.append({
                    "name": tc["name"],
                    "result": tc.get("result"),
                })
        return results


# ============================================================
# 工厂函数
# ============================================================

def get_generic_api_adapter(
    api_endpoint: str,
    user_id: str = "miletalk_eval",
    timeout: float = 60.0,
    assistant_name: str = "generic",
) -> GenericAPIAdapter:
    """
    获取通用 API 适配器实例
    
    Args:
        api_endpoint: 助手 API 端点
        user_id: 用户标识
        timeout: 请求超时时间（秒）
        assistant_name: 助手名称
    
    Returns:
        GenericAPIAdapter 实例
    """
    return GenericAPIAdapter(
        api_endpoint=api_endpoint,
        user_id=user_id,
        timeout=timeout,
        assistant_name=assistant_name,
    )
