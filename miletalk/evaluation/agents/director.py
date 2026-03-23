# src/agents/director.py
"""
导演智能体 - 负责判断对话阶段进度
"""
from __future__ import annotations
from typing import List, Optional, Dict, Any
from datetime import datetime
import json

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.exceptions import OutputParserException

from miletalk.configs import get_prompts_dir, colorize
from miletalk.llm import get_llm, load_prompt_with_kvcache
from miletalk.core.models import Script, Turn, Session
from miletalk.core.output_patches import fix_json_output

PROMPTS_DIR = get_prompts_dir("Director")


class DirectorAgent:
    """
    导演智能体，负责判断对话阶段进度
    
    职责：
    - 接收完整的 script、本轮对话、当前阶段
    - 判断下一阶段应该是什么
    - 如果当前阶段未完成，下一阶段 = 当前阶段
    - 如果当前阶段完成了，甚至后面的阶段也完成了，跳到对应的阶段
    """
    
    def __init__(self, llm):
        self.llm = llm
        self.output_parser = JsonOutputParser()
        # 使用 KVCache 优化的 prompt 加载
        self.prompt = load_prompt_with_kvcache(PROMPTS_DIR / "director.md")
        self.chain = self._create_chain(self.prompt)
        
        # 阶段状态管理（按 script.id 存储）
        self._stage_states: Dict[str, Dict[str, Any]] = {}
        
        print(colorize("=" * 60, "banner"))
        print(colorize(" 导演智能体初始化完成 ", "title"))
        print(colorize("=" * 60, "banner"))

    def _load_prompt_from_file(self, filename: str) -> str:
        """从 markdown 文件加载提示词"""
        prompt_path = PROMPTS_DIR / filename
        with open(prompt_path, 'r', encoding='utf-8') as f:
            return f.read()
    
    def _create_chain(self, prompt: ChatPromptTemplate):
        """创建 LangChain 链"""
        
        def format_stage_turns(x):
            """格式化当前阶段的所有对话"""
            stage_turns = x.get("stage_turns", [])
            if not stage_turns:
                return "（当前阶段暂无历史对话）"
            
            lines = []
            for i, turn in enumerate(stage_turns):
                # 标注最后一轮为本轮
                is_last = (i >= len(stage_turns) - 2)  # 最后两个 turn（user + assistant）
                marker = " 【本轮】" if is_last else ""
                speaker = "用户" if turn.get("speaker") == "user" else "助手"
                text = turn.get("text", "")
                lines.append(f"[{i+1}] {speaker}{marker}: {text}")
            
            return "\n".join(lines)
        
        return (
            {
                "script": lambda x: json.dumps(x["script"], ensure_ascii=False, indent=2),
                "stages": lambda x: json.dumps(x["stages"], ensure_ascii=False, indent=2),
                "current_stage": lambda x: x["current_stage"],
                "current_stage_index": lambda x: x["current_stage_index"],
                "stage_turns": format_stage_turns,
                "user_turn": lambda x: x["user_turn"],
                "assistant_turn": lambda x: x["assistant_turn"],
            }
            | prompt
            | self.llm
            | fix_json_output
            | self.output_parser
        )
    
    def _get_script_id(self, script: Script) -> str:
        """获取脚本的唯一标识"""
        return script.schedule.id
    
    def _get_stage_state(self, script: Script) -> Dict[str, Any]:
        """获取当前脚本的阶段状态，如果不存在则初始化"""
        script_id = self._get_script_id(script)
        
        if script_id not in self._stage_states:
            # 初始化状态：current_stage 为第一个阶段的描述字符串
            first_stage = script.stages[0] if script.stages else None
            first_stage_desc = first_stage.description if hasattr(first_stage, 'description') else str(first_stage) if first_stage else ""
            self._stage_states[script_id] = {
                "current_stage": first_stage_desc,
                "stage_index": 0
            }
        
        return self._stage_states[script_id]
    
    def get_current_stage(self, script: Script) -> tuple[str, int]:
        """获取当前阶段和索引
        
        Returns:
            (current_stage, stage_index)
        """
        state = self._get_stage_state(script)
        return state["current_stage"], state["stage_index"]
    
    def judge_next_stage(
        self, 
        script: Script, 
        user_turn: Turn, 
        assistant_turn: Turn,
        stage_turns: List[Turn] = None,
        callbacks: list = None
    ) -> tuple[str, int, bool]:
        """判断下一阶段
        
        Args:
            script: 脚本对象
            user_turn: 用户轮次
            assistant_turn: 助手轮次
            stage_turns: 当前阶段的所有轮次（包括本轮）
            
        Returns:
            (next_stage, next_stage_index, is_end)
            - next_stage: 下一阶段内容
            - next_stage_index: 下一阶段索引
            - is_end: 是否结束对话
        """
        state = self._get_stage_state(script)
        current_stage = state["current_stage"]
        current_index = state["stage_index"]
        
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # 格式化 stage_turns 为 dict 列表
        stage_turns_data = []
        if stage_turns:
            stage_turns_data = [t.model_dump(mode="json") for t in stage_turns]
        
        # 调用 LLM 判断
        # 将 Stage 对象转换为可序列化的格式
        stages_data = [s.model_dump(mode="json") if hasattr(s, 'model_dump') else s for s in script.stages]
        current_stage_data = current_stage.model_dump(mode="json") if hasattr(current_stage, 'model_dump') else current_stage
        
        payload = {
            "script": script.model_dump(mode="json"),
            "stages": stages_data,
            "current_stage": current_stage_data,
            "current_stage_index": current_index,
            "stage_turns": stage_turns_data,
            "user_turn": user_turn.text or "",
            "assistant_turn": assistant_turn.text or "",
        }
        
        try:
            # 构建 config，支持回调
            config = {}
            if callbacks:
                config["callbacks"] = callbacks
            
            result = self.chain.invoke(payload, config=config if config else None)
        except OutputParserException as exc:
            print(f"[{timestamp}] DirectorAgent 解析失败: {exc}")
            # 失败时保持当前阶段
            return current_stage, current_index, False
        except Exception as exc:
            print(f"[{timestamp}] DirectorAgent 调用失败: {exc}")
            return current_stage, current_index, False
        
        # 解析结果
        next_stage_index = result.get("next_stage_index", current_index)
        reason = result.get("reason", "")
        
        # 边界检查
        if next_stage_index < 0:
            next_stage_index = 0
        if next_stage_index >= len(script.stages):
            next_stage_index = len(script.stages) - 1
        
        next_stage_obj = script.stages[next_stage_index]
        next_stage = next_stage_obj.description if hasattr(next_stage_obj, 'description') else str(next_stage_obj)
        
        # 判断是否结束：已经是最后一个阶段且导演判断完成
        is_last_stage = (next_stage_index == len(script.stages) - 1)
        # 如果导演认为应该前进但已经是最后阶段，则结束
        should_advance = result.get("should_advance", False)
        is_end = is_last_stage and should_advance and (next_stage_index == current_index or next_stage_index > current_index)
        
        # 更新状态（存储描述字符串而非 Stage 对象）
        script_id = self._get_script_id(script)
        self._stage_states[script_id] = {
            "current_stage": next_stage,
            "stage_index": next_stage_index
        }
        
        # 打印判断结果
        stage_change = "→" if next_stage_index != current_index else "="
        end_str = " 🏁 对话结束" if is_end else ""
        print(f"🎬 [{timestamp}] 导演判断: [{current_index + 1}] {stage_change} [{next_stage_index + 1}]{end_str}")
        if reason:
            reason_preview = reason[:60] + "..." if len(reason) > 60 else reason
            print(f"🎬 [{timestamp}] 理由: {reason_preview}")
        
        return next_stage, next_stage_index, is_end
    
    def reset_stage_state(self, script: Script = None):
        """重置阶段状态
        
        Args:
            script: 如果指定，只重置该脚本的状态；否则重置所有状态
        """
        if script:
            script_id = self._get_script_id(script)
            if script_id in self._stage_states:
                del self._stage_states[script_id]
        else:
            self._stage_states.clear()


# 创建全局实例
other_kwargs = {
    "response_format": {
        "type": "json_object"
    },
}
from miletalk.configs import get_agent_model, get_agent_temperature
llm = get_llm(get_agent_model("director"), temperature=get_agent_temperature("director"), other_kwargs=other_kwargs)
director = DirectorAgent(llm)




