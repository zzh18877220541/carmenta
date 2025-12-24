# src/agents/screenwriter.py
"""
编剧智能体 - 负责生成场景脚本
"""
from __future__ import annotations
from typing import List, Optional
from datetime import datetime
import json
from pathlib import Path
from dotenv import load_dotenv
from queue import Queue

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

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
PROMPTS_DIR = Path(__file__).resolve().parents[2] / "prompts" / "Screenwriter"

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
LOG_FILE = LOG_DIR / "screenwriter.log"


def _log(message: str, tone: str = "detail") -> None:
    lines = message.splitlines() or [""]
    colored_lines = [_colorize(line, tone) if tone else line for line in lines]

    for line in colored_lines:
        print(line)

    with LOG_FILE.open("a", encoding="utf-8") as fp:
        for raw_line in lines:
            fp.write(f"{raw_line}\n")


class ScreenwriterAgent:
    """
    编剧智能体，负责生成场景脚本
    
    职责：
    - 根据场景和话题生成对话流程（stages）和涉及的话题（topics）
    - 时间填充由 TimeSchedulerAgent 负责
    """
    
    def __init__(self, llm):
        self.llm = llm
        self.output_parser = JsonOutputParser()
        self.script_queue = Queue()
        
        # 时间状态（由 time_scheduler 管理，这里只做传递）
        self.pre_time: Optional[datetime] = None
        self.memory_topic_time: Optional[datetime] = None

        self.prompts = {
            "standard": self._create_standard_prompt(),
            "pre": self._create_pre_prompt(),
            "memory": self._create_memory_prompt(),
        }

        _log("=" * 60, "banner")
        _log(" 编剧智能体初始化完成 ", "title")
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
        prompt_content = self._load_prompt_from_file("screenwriter_standard.md")
        return ChatPromptTemplate.from_template(prompt_content)
    
    def _create_pre_prompt(self) -> ChatPromptTemplate:
        prompt_content = self._load_prompt_from_file("screenwriter_pre.md")
        return ChatPromptTemplate.from_template(prompt_content)

    def _create_memory_prompt(self) -> ChatPromptTemplate:
        prompt_content = self._load_prompt_from_file("screenwriter_memory.md")
        return ChatPromptTemplate.from_template(prompt_content)
    
    def _create_chain(self, prompt: ChatPromptTemplate):
        """创建 LangChain 链 - 只处理内容生成，不处理时间"""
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
                ) if x.get("memory_topics") else "[]",
                "tool_topics": lambda x: json.dumps(
                    [topic.model_dump() for topic in x["tool_topics"]],
                    ensure_ascii=False,
                    indent=2
                ),
            }
            | prompt
            | self.llm
            | fix_json_output
            | self.output_parser
        )

    def run(self, all_topics: List[GeneralTopic], tool_topics: List[ToolCallTopic]):
        """
        执行脚本生成
        检查传入的 schedule 类型
        - 传入Standard_Schedule： 直接生成脚本
        - 传入Pre_Schedule：进入记忆脚本生成流程
        """
        schedule = script_schedule_factory.schedule_queue.get()
        if isinstance(schedule, PreSchedule):
            # 记忆脚本生成流程
            return self.run_memory_schedule(schedule, all_topics, tool_topics)
        else: 
            # 标准脚本生成流程
            return self._gen_script_and_put(schedule, all_topics, tool_topics)

    def run_memory_schedule(self, schedule: PreSchedule, all_topics: List[GeneralTopic], tool_topics: List[ToolCallTopic]):
        """
        记忆脚本生成流程
        """
        # 先生成 pre_script
        self._gen_script_and_put(schedule, all_topics, tool_topics)

        # 创建插入的标准脚本
        insert_number = schedule.insert_number
        for _ in range(insert_number):
            self.run(all_topics, tool_topics)
        
        # 最后创建 memory_script
        memory_schedule = script_schedule_factory.registry.get(schedule.related_memory_schedule_id)
        assert memory_schedule is not None, "related_id索引错误，无法找到对应的memory_schedule"
        assert memory_schedule.id == script_schedule_factory.schedule_queue.get().id, "两种方式索引到的memory_schedule不一致"
        self._gen_script_and_put(memory_schedule, all_topics, tool_topics)

    def _gen_script_and_put(self, schedule: ScriptSchedule, all_topics: List[GeneralTopic], tool_topics: List[ToolCallTopic]):
        """生成脚本并放入队列"""
        # 延迟导入避免循环依赖
        from miletalk.agents.time_scheduler import time_scheduler
        
        try:
            memory_topics = []
            insert_number = None
            schedule_type = ""

            if isinstance(schedule, StandardSchedule):
                schedule_type = "standard"
                insert_number = schedule.insert_number
            elif isinstance(schedule, PreSchedule):
                schedule_type = "pre"
                insert_number = schedule.insert_number
                memory_topics = schedule.pre_memories
            elif isinstance(schedule, MemorySchedule):
                schedule_type = "memory"

            scenario_name = getattr(schedule.scenario, "name", "未知场景")
            _log(f"[编剧] 准备生成 {schedule_type.upper()} 脚本 · 场景: {scenario_name}", "info")

            # ========== 第一步：调用 LLM 生成内容（topics, stages） ==========
            payload = {
                "scenario": schedule.scenario,
                "all_topics": all_topics,
                "tool_topics": tool_topics,
                "memory_topics": memory_topics,
            }
            
            _log("提示词输入预览(部分):", "detail")
            _log(json.dumps({
                "scenario": schedule.scenario.model_dump(mode="json"),
                "all_topics_count": len(all_topics),
                "tool_topics_count": len(tool_topics),
                "memory_topics": [topic.model_dump(mode="json") for topic in memory_topics],
            }, ensure_ascii=False, indent=2), "detail")

            script_data = self.chains[schedule_type].invoke(payload)
            
            _log("编剧返回结果:", "detail")
            _log(json.dumps(script_data, ensure_ascii=False, indent=2), "detail")
            
            topics = script_data.get("topics", [])
            stages = script_data.get("stages", [])

            # ========== 第二步：调用 TimeScheduler 填充时间 ==========
            time_result = time_scheduler.schedule_time(
                scenario=schedule.scenario,
                schedule_type=schedule_type,
                pre_time=self.pre_time,
                stages_count=len(stages),
                insert_number=insert_number,
                memory_topic_time=self.memory_topic_time if schedule_type == "memory" else None,
            )
            
            start_time = time_result["start_time"]
            end_time = time_result["end_time"]
            result_memory_topic_time = time_result.get("memory_topic_time")

            # ========== 第三步：更新状态 ==========
            schedule.start_time = start_time
            schedule.end_time = end_time
            self.pre_time = end_time
            
            # memory_topic_time 传递逻辑
            if schedule_type == "pre" and result_memory_topic_time:
                # Pre 脚本产生 memory_topic_time
                # 1. 存入 schedule，供 User agent 使用正确的时间
                schedule.memory_topic_time = result_memory_topic_time
                # 2. 存入 self，供后续 Memory 脚本使用
                self.memory_topic_time = result_memory_topic_time
            elif schedule_type == "memory":
                # Memory 脚本使用并消费 memory_topic_time
                schedule.memory_topic_time = self.memory_topic_time
                self.memory_topic_time = None

            # ========== 第四步：创建 Script 对象并入队 ==========
            script = Script(
                schedule=schedule,
                topics=topics,
                stages=stages
            )
            
            self.script_queue.put(script)
            print(_colorize(f"[编剧] 已生成脚本并入队: {scenario_name} ({schedule_type})", "success"))
            
        except Exception as e:
            print(f"编剧智能体生成脚本失败: {e}")
            raise e


# 创建全局实例
other_kwargs = {
    "response_format": {
        "type": "json_object"
    },
}
from miletalk.llmconfig import get_agent_model, get_agent_temperature
llm = get_llm(get_agent_model("screenwriter"), temperature=get_agent_temperature("screenwriter"), other_kwargs=other_kwargs)
screenwriter = ScreenwriterAgent(llm)
