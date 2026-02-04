# miletalk/assistants/supermate/tool_mapper.py
"""
SuperMate 工具映射器

将 SuperMate 的工具调用格式映射到评估框架的标准格式。

SuperMate 工具调用格式（从源码分析）：

1. CarControl（车辆控制）:
{
    "type": "CarControl",
    "domain": "airconditioner",  # 或 seat, left_front_window, skylight, childlock 等
    "action": "set_temp",        # 或 on, off, set_air_quantity, set_heating 等
    "param": {"temp": 25, "temp_delta": 2, "zone": "driver"},
    "tool_call_id": "control_hvac_event_123_1763953500000"
}

2. MediaControl（媒体控制）:
{
    "type": "MediaControl",
    "domain": "music",
    "action": "play",
    "param": {"song_name": "..."},
    "tool_call_id": "..."
}

3. Navigation（导航）:
{
    "type": "Navigation",
    "action": "start_navigation",  # 或 search_poi
    "params": {"destination": "北京天安门", "keywords": "加油站"},
    "tool_call_id": "..."
}

4. Logging（日志/COT）:
{
    "type": "Logging",
    "domain": "agent_tools",
    "content": {"role": "偏好引擎", "tool": "...", "direction": "input/output"}
}

5. SearchWebResult（网页搜索结果）:
{
    "type": "SearchWebResult",
    "query": "...",
    "result": "...",
    "sources": [...]
}
"""
from __future__ import annotations
from typing import Dict, Any, List
import json


class SuperMateToolMapper:
    """
    SuperMate 工具映射器
    
    将 SuperMate 的工具调用格式映射到评估框架的标准格式。
    """
    
    # SuperMate type 到我们的工具名的映射
    TYPE_TO_TOOL_MAP = {
        # 车控相关
        "CarControl": "car_control",
        
        # 媒体相关
        "MediaControl": "media_control",
        
        # 导航相关
        "Navigation": "navigation",
        
        # 搜索相关
        "SearchWebResult": "web_search",
        
        # 日志（通常不需要映射，但保留）
        "Logging": "logging",
    }
    
    # CarControl domain 到具体功能的映射
    CAR_CONTROL_DOMAIN_MAP = {
        "airconditioner": "空调",
        "seat": "座椅",
        "left_front_window": "主驾车窗",
        "right_front_window": "副驾车窗",
        "left_rear_window": "后排左车窗",
        "right_rear_window": "后排右车窗",
        "all_windows": "全部车窗",
        "skylight": "天窗",
        "childlock": "儿童锁",
    }
    
    # CarControl action 到中文的映射
    CAR_CONTROL_ACTION_MAP = {
        "set_temp": "设置温度",
        "set_air_quantity": "设置风量",
        "set_air_supply": "设置送风",
        "on": "开启",
        "off": "关闭",
        "set_heating": "设置加热",
        "set_ventilation": "设置通风",
        "open": "打开",
        "close": "关闭",
    }
    
    # MediaControl action 映射
    MEDIA_CONTROL_ACTION_MAP = {
        "play": "播放",
        "pause": "暂停",
        "next": "下一首",
        "prev": "上一首",
        "volume_up": "增大音量",
        "volume_down": "减小音量",
        "set_volume": "设置音量",
    }
    
    def map_tool_call(self, supermate_tool: Dict[str, Any]) -> Dict[str, Any]:
        """
        将单个 SuperMate tool_call 映射到我们的工具调用格式
        
        Args:
            supermate_tool: SuperMate 格式的工具调用
            
        Returns:
            标准格式的工具调用
        """
        tool_type = supermate_tool.get("type", "")
        
        # 映射工具名
        tool_name = self.TYPE_TO_TOOL_MAP.get(tool_type, tool_type.lower())
        
        # 根据不同类型构建参数
        if tool_type == "CarControl":
            args = {
                "domain": supermate_tool.get("domain", ""),
                "action": supermate_tool.get("action", ""),
                "param": supermate_tool.get("param", {}),
            }
        elif tool_type == "MediaControl":
            args = {
                "domain": supermate_tool.get("domain", "music"),
                "action": supermate_tool.get("action", ""),
                "param": supermate_tool.get("param", {}),
            }
        elif tool_type == "Navigation":
            args = {
                "action": supermate_tool.get("action", ""),
                "params": supermate_tool.get("params", supermate_tool.get("param", {})),
            }
        elif tool_type == "SearchWebResult":
            args = {
                "query": supermate_tool.get("query", ""),
                "result": supermate_tool.get("result", ""),
                "sources": supermate_tool.get("sources", []),
            }
        elif tool_type == "Logging":
            # Logging 通常是 COT 日志，不需要特殊处理
            args = supermate_tool.get("content", {})
        else:
            # 其他类型，保留原始结构
            args = {k: v for k, v in supermate_tool.items() if k not in ("type", "tool_call_id")}
        
        return {
            "name": tool_name,
            "args": args,
            "result": "",  # SuperMate API 不返回工具执行结果
            "raw": supermate_tool,  # 保留原始数据用于调试
            "tool_call_id": supermate_tool.get("tool_call_id", ""),
        }
    
    def map_tool_calls(self, supermate_tools: List[Dict]) -> List[Dict]:
        """
        映射多个 SuperMate tool_calls
        
        Args:
            supermate_tools: SuperMate 格式的工具调用列表
            
        Returns:
            标准格式的工具调用列表（过滤掉 Logging 类型）
        """
        if not supermate_tools:
            return []
        # 过滤掉 Logging 类型（COT 日志不需要输出）
        return [
            self.map_tool_call(tool) 
            for tool in supermate_tools 
            if tool.get("type") != "Logging"
        ]
    
    @staticmethod
    def format_tool_call_for_display(tool_call: Dict[str, Any]) -> str:
        """
        格式化工具调用用于控制台显示
        
        Args:
            tool_call: 工具调用字典（原始 SuperMate 格式）
        
        Returns:
            格式化的字符串，如 "🚗 空调/设置温度"
        """
        tool_type = tool_call.get("type", "unknown")
        
        if tool_type == "CarControl":
            domain = tool_call.get("domain", "")
            action = tool_call.get("action", "")
            domain_cn = SuperMateToolMapper.CAR_CONTROL_DOMAIN_MAP.get(domain, domain)
            action_cn = SuperMateToolMapper.CAR_CONTROL_ACTION_MAP.get(action, action)
            return f"🚗 {domain_cn}/{action_cn}"
        
        elif tool_type == "MediaControl":
            domain = tool_call.get("domain", "music")
            action = tool_call.get("action", "")
            action_cn = SuperMateToolMapper.MEDIA_CONTROL_ACTION_MAP.get(action, action)
            return f"🎵 {domain}/{action_cn}"
        
        elif tool_type == "Navigation":
            action = tool_call.get("action", "")
            params = tool_call.get("params", tool_call.get("param", {}))
            if action == "start_navigation":
                dest = params.get("destination", "未知")
                return f"🧭 导航到: {dest}"
            elif action == "search_poi":
                keywords = params.get("keywords", "未知")
                return f"🔍 搜索POI: {keywords}"
            else:
                return f"🧭 Navigation/{action}"
        
        elif tool_type == "SearchWebResult":
            query = tool_call.get("query", "")
            return f"🌐 网页搜索: {query}"
        
        elif tool_type == "Logging":
            content = tool_call.get("content", {})
            tool = content.get("tool", "unknown")
            return f"📋 日志: {tool}"
        
        else:
            # 通用格式
            parts = [tool_type]
            if "domain" in tool_call:
                parts.append(tool_call["domain"])
            if "action" in tool_call:
                parts.append(tool_call["action"])
            return "/".join(parts)
    
    @staticmethod
    def format_param_for_display(tool_call: Dict[str, Any]) -> str:
        """
        格式化工具调用参数用于控制台显示
        
        Args:
            tool_call: 工具调用字典（原始 SuperMate 格式）
        
        Returns:
            格式化的参数字符串
        """
        tool_type = tool_call.get("type", "")
        
        if tool_type == "CarControl":
            param = tool_call.get("param", {})
            parts = []
            
            # 温度
            if "temp" in param:
                parts.append(f"温度={param['temp']}°C")
            if "temp_delta" in param:
                delta = param['temp_delta']
                parts.append(f"温度{'↑' if delta > 0 else '↓'}{abs(delta)}°C")
            
            # 风量
            if "level" in param:
                parts.append(f"档位={param['level']}")
            if "level_delta" in param:
                delta = param['level_delta']
                parts.append(f"档位{'↑' if delta > 0 else '↓'}{abs(delta)}")
            
            # 区域
            if "zone" in param:
                zone_map = {"driver": "主驾", "copilot": "副驾", "all": "全车"}
                zone = zone_map.get(param['zone'], param['zone'])
                parts.append(f"区域={zone}")
            
            # 开度
            if "open" in param:
                parts.append(f"开度={int(param['open']*100)}%")
            
            return ", ".join(parts) if parts else str(param)
        
        elif tool_type == "MediaControl":
            param = tool_call.get("param", {})
            parts = []
            if "song_name" in param:
                parts.append(f"歌曲={param['song_name']}")
            if "volume" in param:
                parts.append(f"音量={param['volume']}")
            return ", ".join(parts) if parts else str(param)
        
        elif tool_type == "Navigation":
            params = tool_call.get("params", tool_call.get("param", {}))
            return ", ".join(f"{k}={v}" for k, v in params.items())
        
        else:
            # 通用格式
            param = tool_call.get("param", tool_call.get("params", {}))
            if param:
                return json.dumps(param, ensure_ascii=False)
            return ""
