# miletalk/assistants/supermate/response_parser.py
"""
SuperMate 响应解析器

解析 SuperMate API 的响应，转换为评估框架的标准格式。
"""
from __future__ import annotations
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field

from miletalk.assistants.interface import AssistantResponse
from miletalk.core.models import ToolCall
from .tool_mapper import SuperMateToolMapper


@dataclass
class ParsedResponse:
    """解析后的响应数据"""
    success: bool = True
    text: str = ""
    tool_calls: List[Dict[str, Any]] = field(default_factory=list)
    raw_tool_calls: List[Dict[str, Any]] = field(default_factory=list)
    raw_tool_results: List[Dict[str, Any]] = field(default_factory=list)
    primary_tool_call: Optional[ToolCall] = None
    navigation_destination: Optional[str] = None
    navigation_tool_results: List[Dict] = field(default_factory=list)
    event_id: str = ""
    processing_time_ms: float = 0.0
    error: Optional[str] = None


class SuperMateResponseParser:
    """
    SuperMate 响应解析器
    
    解析 SuperMate API 的响应，提取文本、工具调用等信息。
    """
    
    def __init__(self, tool_mapper: Optional[SuperMateToolMapper] = None):
        """
        初始化解析器
        
        Args:
            tool_mapper: 工具映射器实例，如果不提供则创建新实例
        """
        self.tool_mapper = tool_mapper or SuperMateToolMapper()
    
    def parse(self, raw_response: Dict[str, Any]) -> ParsedResponse:
        """
        解析 SuperMate API 响应
        
        Args:
            raw_response: API 原始响应
                {
                    "success": true,
                    "response": "好的，已将空调温度调高2度",
                    "tts_responses": ["好的，已将空调温度调高2度"],
                    "function_calls": [
                        {
                            "type": "CarControl",
                            "domain": "airconditioner",
                            "action": "set_temp",
                            "param": {"temp_delta": 2}
                        }
                    ],
                    "function_calls_summary": [...],  # 简化版
                    "event_id": "xxx",
                    "processing_time_ms": 1234.56
                }
        
        Returns:
            ParsedResponse 数据对象
        """
        # 检查是否成功
        if not raw_response.get("success", False):
            error_msg = raw_response.get("error", "未知错误")
            return ParsedResponse(
                success=False,
                text=f"抱歉，我遇到了一些问题：{error_msg}",
                error=error_msg,
            )
        
        # 提取回复文本
        text = raw_response.get("response", "")
        
        # 提取并映射工具调用（优先使用 function_calls，其次 function_calls_summary）
        raw_tool_calls = raw_response.get("function_calls", []) or raw_response.get("function_calls_summary", [])
        tool_calls = self.tool_mapper.map_tool_calls(raw_tool_calls)
        
        # 提取工具结果（由 eval_api_server 自动响应生成）
        raw_tool_results = raw_response.get("tool_results", []) or raw_response.get("tool_results_summary", [])
        
        # 提取主要工具调用（如导航）
        primary_tool_call = None
        navigation_destination = None
        
        for tc in tool_calls:
            if tc.get("name") == "navigation":
                raw = tc.get("raw", {})
                action = raw.get("action", "")
                if action == "start_navigation":
                    primary_tool_call = ToolCall(
                        name="start_navigation",
                        arguments=tc.get("args", {}),
                    )
                    # 从原始数据中提取目的地
                    params = raw.get("params", raw.get("param", {}))
                    navigation_destination = params.get("destination")
                    break
        
        # 提取导航工具结果
        navigation_tool_results = [
            tc for tc in tool_calls
            if tc.get("name") == "navigation" and tc.get("args", {}).get("action") in {
                "query_navigation_by_date", 
                "query_navigation_by_destination",
                "search_poi",
                "search_navigation_history"
            }
        ]
        
        return ParsedResponse(
            success=True,
            text=text,
            tool_calls=tool_calls,
            raw_tool_calls=raw_tool_calls,
            raw_tool_results=raw_tool_results,
            primary_tool_call=primary_tool_call,
            navigation_destination=navigation_destination,
            navigation_tool_results=navigation_tool_results,
            event_id=raw_response.get("event_id", ""),
            processing_time_ms=raw_response.get("processing_time_ms", 0.0),
        )
    
    def to_assistant_response(
        self, 
        parsed: ParsedResponse, 
        raw_response: Dict[str, Any]
    ) -> AssistantResponse:
        """
        将解析结果转换为 AssistantResponse
        
        Args:
            parsed: 解析后的响应数据
            raw_response: 原始 API 响应（用于 metadata）
            
        Returns:
            AssistantResponse 实例
        """
        return AssistantResponse(
            text=parsed.text,
            tool_calls=parsed.tool_calls,
            primary_tool_call=parsed.primary_tool_call,
            navigation_destination=parsed.navigation_destination,
            navigation_tool_results=parsed.navigation_tool_results,
            memory_operations=None,  # SuperMate 是黑盒，无法获取内部记忆操作
            metadata={
                "raw_response": raw_response,
                "raw_function_calls": parsed.raw_tool_calls,
                "raw_tool_results": parsed.raw_tool_results,
                "event_id": parsed.event_id,
                "processing_time_ms": parsed.processing_time_ms,
                "error": parsed.error,
            },
        )
    
    def parse_and_convert(self, raw_response: Dict[str, Any]) -> AssistantResponse:
        """
        解析并直接转换为 AssistantResponse（便捷方法）
        
        Args:
            raw_response: API 原始响应
            
        Returns:
            AssistantResponse 实例
        """
        parsed = self.parse(raw_response)
        return self.to_assistant_response(parsed, raw_response)
