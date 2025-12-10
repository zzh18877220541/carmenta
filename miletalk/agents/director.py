# src/agents/director.py
from __future__ import annotations
from typing import List, Union, Optional
from datetime import datetime
import re
import json
from pathlib import Path
from dotenv import load_dotenv
from queue import Queue

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.runnables import RunnablePassthrough

# 导入配置和模型
from miletalk.llmconfig import get_llm
from miletalk.core.models import (
    Topic, Scenario, MemoryTopic, ScriptSchedule, Script, 
    GeneralTopic, ToolCallTopic, PreSchedule, MemorySchedule, StandardSchedule,
    TopicType
)
from miletalk.core.output_patches import fix_json_output
from miletalk.workflows.scheduler import script_schedule_factory

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=ENV_FILE, override=False)

# 提示词文件路径
PROMPTS_DIR = Path(__file__).resolve().parents[2] / "prompts" / "Director"

RESET = "\033[0m"
COLORS = {
    "banner": "\033[95m",
    "title": "\033[94m",
    "info": "\033[96m",
    "success": "\033[92m",
    "detail": "\033[90m",
    "warning": "\033[93m",
}

def _colorize(text: str, tone: str) -> str:
    color = COLORS.get(tone, "")
    return f"{color}{text}{RESET if color else ''}"


LOG_DIR = Path(__file__).resolve().parents[2] / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOG_DIR / "director.log"


def _log(message: str, tone: str = "detail") -> None:
    lines = message.splitlines() or [""]
    colored_lines = [_colorize(line, tone) if tone else line for line in lines]

    for line in colored_lines:
        print(line)

    with LOG_FILE.open("a", encoding="utf-8") as fp:
        for raw_line in lines:
            fp.write(f"{raw_line}\n")


class DirectorAgent:
    """
    导演智能体，负责生成场景脚本
    """
    
    def __init__(self, llm):

        self.llm = llm
        self.output_parser = JsonOutputParser()
        self.script_queue = Queue()
        self.pre_time = None
        self.memory_topic_time = None

        self.prompts = {
            "standard": self._create_standard_prompt(),
            "pre": self._create_pre_prompt(),
            "memory": self._create_memory_prompt(),
        }

        _log("=" * 60, "banner")
        _log(" 导演智能体初始化完成 ", "title")
        _log("=" * 60, "banner")
        
        self.chains = {
            schedule_type: self._create_chain(prompt)
            for schedule_type, prompt in self.prompts.items()
        }

    def _load_prompt_from_file(self, filename: str) -> str:
        """从 markdown 文件加载提示词"""
        prompt_path = PROMPTS_DIR / filename
        with open(prompt_path, 'r', encoding='utf-8') as f:
            return f.read()

    def _create_standard_prompt(self) -> ChatPromptTemplate:
        prompt_content = self._load_prompt_from_file("director_standard.md")
        return ChatPromptTemplate.from_template(prompt_content)
    

    def _create_pre_prompt(self) -> ChatPromptTemplate:
        prompt_content = self._load_prompt_from_file("director_pre.md")
        return ChatPromptTemplate.from_template(prompt_content)

    def _create_memory_prompt(self) -> ChatPromptTemplate:
        prompt_content = self._load_prompt_from_file("director_memory.md")
        return ChatPromptTemplate.from_template(prompt_content)
    
    
    def _create_chain(self, prompt: ChatPromptTemplate):
        return (
            {
                "scenario": lambda x: x["scenario"].model_dump_json(indent=2),
                "all_topics": lambda x: json.dumps(
                    [topic.model_dump() for topic in x["all_topics"]],
                    ensure_ascii=False,
                    indent=2
                ),
                "memory_topics": lambda x: json.dumps(
                    [topic.model_dump() for topic in x["memory_topics"]],
                    ensure_ascii=False,
                    indent=2
                ) or [],
                "pre_time": lambda _: self.pre_time or "无",
                "tool_topics": lambda x: json.dumps(
                    [topic.model_dump() for topic in x["tool_topics"]],
                    ensure_ascii=False,
                    indent=2
                ),
                "memory_topic_time": lambda _:self.memory_topic_time or "无",
                "insert_number": lambda x: x.get("insert_number") or "无",
            }
            | prompt
            | self.llm
            | fix_json_output  # 应用输出修复
            | self.output_parser
        )

    def run(self, all_topics: List[GeneralTopic], tool_topics: List[ToolCallTopic]):
        """
        执行脚本生成
        检查传入的 schedule 类型
        - 传入Standard_Schedule： 直接生成脚本
        - 传入Pre_Schedule：进入记忆脚本生成流程
        """
        # 判断            
        schedule = script_schedule_factory.schedule_queue.get()
        if isinstance(schedule, PreSchedule):
            # 记忆脚本生成流程
            return self.run_memory_schedule(schedule, all_topics, tool_topics)
        else: 
            # 标准脚本生成流程
            return self._gen_script_and_put(schedule, all_topics, tool_topics)

    def run_memory_schedule(self, schedule: PreSchedule, all_topics: List[GeneralTopic], tool_topics: List[ToolCallTopic], memory_topic_time: Optional[datetime]=None):
        """
        记忆脚本生成流程
        """
        
        # 先生成pre_script
        self._gen_script_and_put(schedule, all_topics, tool_topics)

        # 创建插入的标准脚本
        insert_number = schedule.insert_number
        for _ in range(insert_number):
            self.run(all_topics, tool_topics)
        
        # 最后创建memory_script
        memory_schedule = script_schedule_factory.registry.get(schedule.related_memory_schedule_id)
        assert memory_schedule is not None, "related_id索引错误，无法找到对应的memory_schedule"
        assert memory_schedule.id == script_schedule_factory.schedule_queue.get().id, "两种方式索引到的memory_schedule不一致"
        self._gen_script_and_put(memory_schedule, all_topics, tool_topics)

    def _gen_script_and_put(self, schedule: ScriptSchedule, all_topics: List[GeneralTopic], tool_topics: List[ToolCallTopic]):
        try:
            memory_topics = []
            insert_number = None
            memory_topic_time = self.memory_topic_time
            type = ""

            if isinstance(schedule, StandardSchedule):
                type = "standard"
                insert_number = schedule.insert_number
            elif isinstance(schedule, PreSchedule):
                type = "pre"
                insert_number = schedule.insert_number
                memory_topics = schedule.pre_memories
            elif isinstance(schedule, MemorySchedule):
                type = "memory"
                # 记忆脚本生成后，清空 memory_topic_time
                self.memory_topic_time = None

            payload_preview = {
                "scenario": schedule.scenario.model_dump(mode="json"),
                "all_topics_preview": [topic.model_dump(mode="json") for topic in all_topics[:3]],
                "tool_topics_preview": [topic.model_dump(mode="json") for topic in tool_topics[:3]],
                "memory_topics": [topic.model_dump(mode="json") for topic in memory_topics],
                "insert_number": insert_number,
                "memory_topic_time": memory_topic_time.isoformat() if memory_topic_time else None,
                "pre_time": self.pre_time.isoformat() if isinstance(self.pre_time, datetime) else self.pre_time,
            }

            scenario_name = getattr(schedule.scenario, "name", "未知场景")
            _log(f"[导演] 准备生成 {type.upper()} 脚本 · 场景: {scenario_name}", "info")
            _log("提示词输入预览(部分):", "detail")
            _log(json.dumps(payload_preview, ensure_ascii=False, indent=2), "detail")

            script_data = self.chains[type].invoke({
                "scenario": schedule.scenario,
                "all_topics": all_topics,
                "tool_topics": tool_topics,
                "memory_topics": memory_topics,
                "insert_number": insert_number,
                "memory_topic_time": memory_topic_time,
                "pre_time": self.pre_time or "无",
            })
            _log("模型返回结果:", "detail")
            _log(json.dumps(script_data, ensure_ascii=False, indent=2), "detail")
            
            # 将解析后的数据转换为 Script 对象
            start_time = datetime.strptime(script_data["start_time"], "%Y-%m-%d %H:%M:%S")
            end_time = datetime.strptime(script_data["end_time"], "%Y-%m-%d %H:%M:%S")
            memory_topic_time= datetime.strptime(script_data["memory_topic_time"], "%Y-%m-%d %H:%M:%S") if "memory_topic_time" in script_data else None
            topics = script_data.get("topics", [])
            stages = script_data.get("stages", [])

            # 变量更新逻辑
            schedule.start_time = start_time
            schedule.end_time = end_time
            if memory_topic_time:
                self.memory_topic_time = memory_topic_time
            self.pre_time = end_time

            pre_script = Script(
                schedule=schedule,
                topics=topics,
                stages=stages
            )
            
            self.script_queue.put(pre_script)
            print(_colorize(f"[导演] 已生成脚本并入队: {scenario_name} ({type})", "success"))
        except Exception as e:
            print(f"导演智能体引用PreSchedule生成记忆脚本失败: {e}")
            raise e

# 创建全局实例
# 使用默认的 deepseek LLM
other_kwargs = {
    "response_format": {
        "type": "json_object"
    },
    # "reasoning": {
    #     "effort": "low",
    # }
}
llm = get_llm("DEEPSEEK", other_kwargs=other_kwargs)
director = DirectorAgent(llm)
