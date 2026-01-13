# miletalk/agents/world_knowledge.py
"""
世界知识智能体 - 处理需要外部知识的工具调用

对于 search_poi、get_weather、get_system_status、express_tracking、ip_location 等工具，
使用 LLM 生成合理的模拟返回值。
"""
from __future__ import annotations
from typing import Dict, Any, Optional
from datetime import datetime
import json

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

from miletalk.config import get_agent_model, get_agent_temperature
from miletalk.llm import get_llm


# ============================================================
# 提示词模板
# ============================================================

WORLD_KNOWLEDGE_PROMPT = """你是一个模拟器，负责为车机助手的工具调用生成合理的返回值。

## 任务

根据工具名称和参数，生成一个合理、真实感强的返回值。返回值应该：
1. 符合工具的预期输出格式
2. 内容合理、自然
3. 如果涉及位置，使用中国常见地名
4. 如果涉及天气，根据季节生成合理数据

## 工具说明

### search_poi
搜索地点，返回格式：
{{"name": "地点名称", "address": "详细地址", "lat": 纬度, "lng": 经度}}

### get_weather
查询天气，返回格式：
{{"location": "地点", "weather": "天气状况", "temperature": 温度, "humidity": 湿度百分比, "wind": "风向风力"}}

### get_system_status
获取车辆状态，返回格式：
{{"item": "状态值", ...}} 根据查询项返回

### express_tracking
查询快递，返回格式：
{{"status": "运输中/已签收/...", "latest_info": "最新物流信息", "estimated_delivery": "预计送达时间"}}

### ip_location
IP定位，返回格式：
{{"ip": "IP地址", "country": "国家", "province": "省份", "city": "城市", "isp": "运营商"}}

### take_picture
车载摄像头拍照识别，返回格式：
{{"status": "success", "image_url": "http://internal/camera/snapshot_时间戳.jpg", "visual_description": "详细描述拍摄到的画面内容，包括环境、物体、状态等", "recognition_result": "针对purpose的识别结果"}}

根据 purpose 参数生成合理的视觉描述：
- 识别地锁：描述地锁的状态（升起/放下）、位置、周围环境
- 查看停车位：描述车位是否有车、车位编号、周围情况
- 识别路标：描述路标内容、指示方向等

### get_current_location
获取当前位置，返回格式：
{{"address": "详细地址", "city": "城市", "district": "区县", "lat": 纬度, "lng": 经度, "poi_name": "附近地标"}}

### read_latest_message
读取未读消息，返回格式：
{{"unread_count": 数量, "messages": [{{"sender": "发送人", "content": "消息内容", "time": "时间", "app": "wechat/sms"}}]}}

## 当前上下文

当前日期：{current_date}
当前时间：{current_time}

## 输入

工具名称：{tool_name}
工具参数：{tool_args}

## 输出要求

直接输出 JSON 格式的返回值，不要有任何解释。
"""


# ============================================================
# WorldKnowledgeAgent 类
# ============================================================

class WorldKnowledgeAgent:
    """
    世界知识智能体
    
    使用 LLM 为需要外部知识的工具调用生成合理的模拟返回值。
    """
    
    def __init__(self, llm=None):
        """初始化世界知识智能体"""
        if llm is None:
            # 使用快速、便宜的模型
            llm = get_llm(
                get_agent_model("world_knowledge"),
                temperature=get_agent_temperature("world_knowledge")
            )
        self.llm = llm
        self.prompt = ChatPromptTemplate.from_template(WORLD_KNOWLEDGE_PROMPT)
        self.output_parser = JsonOutputParser()
        
        self.chain = self.prompt | self.llm | self.output_parser
    
    def generate_result(
        self, 
        tool_name: str, 
        tool_args: Dict[str, Any],
        current_time: Optional[datetime] = None,
        callbacks: list = None
    ) -> Dict[str, Any]:
        """
        为工具调用生成模拟返回值
        
        Args:
            tool_name: 工具名称
            tool_args: 工具参数
            current_time: 当前时间（用于生成合理的天气等数据）
            callbacks: 回调列表
        
        Returns:
            模拟的工具返回值
        """
        if current_time is None:
            current_time = datetime.now()
        
        payload = {
            "tool_name": tool_name,
            "tool_args": json.dumps(tool_args, ensure_ascii=False),
            "current_date": current_time.strftime("%Y-%m-%d"),
            "current_time": current_time.strftime("%H:%M:%S"),
        }
        
        config = {"callbacks": callbacks} if callbacks else {}
        
        try:
            result = self.chain.invoke(payload, config=config)
            return result
        except Exception as e:
            # 返回默认错误响应
            return {"error": f"生成失败: {str(e)}"}


# ============================================================
# 模块级实例
# ============================================================

# 添加 world_knowledge 到 llmconfig.py 的配置中
# 这里先使用 DEEPSEEK 作为默认模型
try:
    world_knowledge_agent = WorldKnowledgeAgent()
except Exception:
    # 如果配置不存在，延迟初始化
    world_knowledge_agent = None


def get_world_knowledge_agent() -> WorldKnowledgeAgent:
    """获取世界知识智能体实例"""
    global world_knowledge_agent
    if world_knowledge_agent is None:
        world_knowledge_agent = WorldKnowledgeAgent()
    return world_knowledge_agent

