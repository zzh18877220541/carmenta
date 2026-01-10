# src/agents/time_scheduler.py
"""
时间调度智能体 - 负责为脚本填充时间信息
"""
from __future__ import annotations
from typing import Optional, Dict
from datetime import datetime
import json
from pathlib import Path
from dotenv import load_dotenv

from langchain_core.output_parsers import JsonOutputParser

from miletalk.llmconfig import get_llm, load_prompt_with_kvcache
from miletalk.core.models import Scenario
from miletalk.core.output_patches import fix_json_output

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=ENV_FILE, override=False)

PROMPTS_DIR = Path(__file__).resolve().parents[2] / "prompts" / "TimeScheduler"

RESET = "\033[0m"
COLORS = {
    "banner": "\033[95m",
    "title": "\033[94m",
    "info": "\033[96m",
    "success": "\033[92m",
    "detail": "\033[90m",
    "warning": "\033[93m",
    "error": "\033[91m",
}

def _colorize(text: str, tone: str) -> str:
    color = COLORS.get(tone, "")
    return f"{color}{text}{RESET if color else ''}"


class TimeSchedulerAgent:
    """
    时间调度智能体，负责为脚本填充时间信息
    
    职责：
    - 根据场景、脚本类型、上下文时间生成合理的 start_time 和 end_time
    - 对于 pre 类型，生成 memory_topic_time
    - 对于 memory 类型，确保时间约束正确
    
    路由机制：
    - standard: 使用 time_scheduler_standard.md
    - pre: 使用 time_scheduler_pre.md
    - memory: 使用 time_scheduler_memory.md
    """
    
    def __init__(self, llm):
        self.llm = llm
        self.output_parser = JsonOutputParser()
        
        # 为每种类型创建独立的 chain
        self.chains: Dict[str, any] = {
            "standard": self._create_chain_for_type("standard"),
            "pre": self._create_chain_for_type("pre"),
            "memory": self._create_chain_for_type("memory"),
        }
        
        print(_colorize("=" * 60, "banner"))
        print(_colorize(" 时间调度智能体初始化完成 ", "title"))
        print(_colorize("=" * 60, "banner"))

    def _load_prompt_from_file(self, filename: str) -> str:
        """从 markdown 文件加载提示词"""
        prompt_path = PROMPTS_DIR / filename
        with open(prompt_path, 'r', encoding='utf-8') as f:
            return f.read()
    
    def _create_chain_for_type(self, schedule_type: str):
        """为指定类型创建 LangChain 链（使用 KVCache 优化）"""
        prompt_file = f"time_scheduler_{schedule_type}.md"
        prompt = load_prompt_with_kvcache(PROMPTS_DIR / prompt_file)
        
        def format_time(dt):
            if dt is None:
                return "无"
            return dt.strftime("%Y-%m-%d %H:%M:%S") if hasattr(dt, 'strftime') else str(dt)
        
        # 根据类型定义不同的输入映射
        if schedule_type == "standard":
            input_mapping = {
                "scenario": lambda x: x["scenario"].model_dump_json(indent=2),
                "pre_time": lambda x: format_time(x.get("pre_time")),
                "stages_count": lambda x: x.get("stages_count", 10),
            }
        elif schedule_type == "pre":
            input_mapping = {
                "scenario": lambda x: x["scenario"].model_dump_json(indent=2),
                "pre_time": lambda x: format_time(x.get("pre_time")),
                "stages_count": lambda x: x.get("stages_count", 10),
                "insert_number": lambda x: x.get("insert_number") if x.get("insert_number") is not None else "无",
            }
        elif schedule_type == "memory":
            input_mapping = {
                "scenario": lambda x: x["scenario"].model_dump_json(indent=2),
                "stages_count": lambda x: x.get("stages_count", 10),
                "memory_topic_time": lambda x: format_time(x.get("memory_topic_time")),
            }
        else:
            raise ValueError(f"未知的 schedule_type: {schedule_type}")
        
        return (
            input_mapping
            | prompt
            | self.llm
            | fix_json_output
            | self.output_parser
        )
    
    def schedule_time(
        self,
        scenario: Scenario,
        schedule_type: str,  # "standard", "pre", "memory"
        pre_time: Optional[datetime] = None,
        stages_count: int = 10,
        insert_number: Optional[int] = None,
        memory_topic_time: Optional[datetime] = None,
        callbacks: list = None,
    ) -> dict:
        """
        为脚本生成时间信息
        
        Args:
            scenario: 场景对象
            schedule_type: 脚本类型 ("standard", "pre", "memory")
            pre_time: 上一个脚本的结束时间
            stages_count: 任务阶段数量（用于估算时长）
            insert_number: 记忆间隔天数（仅 pre 类型需要）
            memory_topic_time: 记忆事件时间（仅 memory 类型需要，由输入传入）
            
        Returns:
            {
                "start_time": datetime,
                "end_time": datetime,
                "memory_topic_time": datetime | None
            }
        """
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"⏰ [{timestamp}] 时间调度: {schedule_type.upper()} · {scenario.name}")
        
        # 根据类型路由到对应的 chain
        if schedule_type not in self.chains:
            raise ValueError(f"未知的 schedule_type: {schedule_type}")
        
        chain = self.chains[schedule_type]
        
        insert_number_for_prompt = (insert_number + 1) if insert_number is not None else None
        
        payload = {
            "scenario": scenario,
            "pre_time": pre_time,
            "stages_count": stages_count,
            "insert_number": insert_number_for_prompt,
            "memory_topic_time": memory_topic_time,
        }
        
        try:
            # 构建 config，支持回调
            config = {}
            if callbacks:
                config["callbacks"] = callbacks
            
            result = chain.invoke(payload, config=config if config else None)
        except Exception as exc:
            print(f"⏰ [{timestamp}] 时间调度失败: {exc}")
            raise
        
        # 解析时间字符串为 datetime 对象
        start_time = datetime.strptime(result["start_time"], "%Y-%m-%d %H:%M:%S")
        end_time = datetime.strptime(result["end_time"], "%Y-%m-%d %H:%M:%S")
        
        # memory_topic_time 处理
        result_memory_topic_time = None
        if schedule_type == "pre" and result.get("memory_topic_time"):
            result_memory_topic_time = datetime.strptime(result["memory_topic_time"], "%Y-%m-%d %H:%M:%S")
        elif schedule_type == "memory" and memory_topic_time:
            # memory 类型直接使用输入的 memory_topic_time，不依赖 LLM 返回
            result_memory_topic_time = memory_topic_time
        
        # 打印结果
        print(f"⏰ [{timestamp}] 生成时间: {start_time.strftime('%m-%d %H:%M')} → {end_time.strftime('%m-%d %H:%M')}", end="")
        if result_memory_topic_time:
            print(f" | 记忆事件: {result_memory_topic_time.strftime('%m-%d %H:%M')}")
        else:
            print()
        
        return {
            "start_time": start_time,
            "end_time": end_time,
            "memory_topic_time": result_memory_topic_time,
        }


# 创建全局实例
other_kwargs = {
    "response_format": {
        "type": "json_object"
    },
}

from miletalk.llmconfig import get_agent_model, get_agent_temperature
llm = get_llm(get_agent_model("time_scheduler"), temperature=get_agent_temperature("time_scheduler"), other_kwargs=other_kwargs)
time_scheduler = TimeSchedulerAgent(llm)
