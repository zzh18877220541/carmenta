# miletalk/assistants/supermate/assistant.py
"""
SuperMate 助手 - 通用记忆系统助手

特点：
- 使用我们提供的工具
- 记忆管理透明可见
- 可以是任何支持 function calling 的 LLM
- 不使用 Skill 系统，直接暴露所有工具
"""
from __future__ import annotations
from typing import List, Optional, Dict, Any
from datetime import datetime
import json

from langchain_core.messages import HumanMessage, AIMessage, ToolMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate

from miletalk.assistants.interface import (
    AssistantInterface,
    AssistantContext,
    AssistantResponse,
)
from miletalk.config import get_prompts_dir
from miletalk.llm import get_llm
from miletalk.core.models import Turn, ToolCall
from miletalk.core.output_patches import fix_json_output
from miletalk.core.tools import (
    set_navigation_tools,
    set_current_time,
    ALL_TOOLS,
    TOOL_MAP,
)

PROMPTS_DIR = get_prompts_dir("Assistant")

# 最大工具调用次数
MAX_TOOL_ITERATIONS = 5


# ============================================================
# 辅助函数
# ============================================================

def _format_time(dt) -> str:
    """格式化时间为字符串"""
    if dt is None:
        return "无"
    return dt.strftime("%Y-%m-%d %H:%M:%S") if hasattr(dt, 'strftime') else str(dt)


def _format_date_only(dt) -> str:
    """只格式化日期部分"""
    if dt is None:
        return "无"
    return dt.strftime("%Y-%m-%d") if hasattr(dt, 'strftime') else str(dt)


def _build_context_message(context: AssistantContext) -> str:
    """从 AssistantContext 构建上下文消息内容"""
    parts = []
    
    # 场景信息
    if context.scenario:
        parts.append(f"<scenario>\n{json.dumps(context.scenario, ensure_ascii=False)}\n</scenario>")
    
    # 时间信息
    parts.append(f"<start_time>\n{_format_time(context.current_time)}\n</start_time>")
    
    # 当前日期
    if context.current_time:
        parts.append(f"<current_date>\n{_format_date_only(context.current_time)}\n</current_date>")
    
    # 阶段信息
    parts.append(f"<current_stage>\n第 {context.stage_index} 个，共 {context.total_stages} 个\n{context.current_stage}\n</current_stage>")
    
    # 对话历史
    turns_json = json.dumps(
        [turn.model_dump(mode="json") for turn in context.turns],
        ensure_ascii=False
    )
    parts.append(f"<turns>\n{turns_json}\n</turns>")
    
    # 记忆（使用召回的记忆）
    memories_json = json.dumps(
        [m.model_dump(mode="json") for m in context.recalled_memories],
        ensure_ascii=False
    )
    parts.append(f"<memories>\n{memories_json}\n</memories>")
    
    # 记忆召回信息
    parts.append(f"<memory_recall_info>\n是否需要向用户询问信息：{context.needs_user_info}\n缺失的信息：{context.missing_info}\n是否有需要提醒的记忆：{context.has_reminder}\n需要提醒的内容：{context.reminder_content}\n</memory_recall_info>")
    
    return "\n\n".join(parts)


# ============================================================
# SuperMateAssistant 类
# ============================================================

class SuperMateAssistant(AssistantInterface):
    """
    SuperMate 助手 - 通用记忆系统助手
    
    特点：
    - 使用我们提供的工具
    - 记忆管理透明可见
    - 可以是任何支持 function calling 的 LLM
    - 不使用 Skill 系统，直接暴露所有工具
    """

    def __init__(
        self,
        llm=None,
        tools: List = None,
        system_prompt: str = None,
        navigation_tools=None,
    ):
        """
        初始化 SuperMate 助手
        
        Args:
            llm: LangChain LLM 实例
            tools: 工具列表（可选，默认使用 ALL_TOOLS）
            system_prompt: 系统提示词（可选，默认使用 assistant.md）
            navigation_tools: 导航工具实例（可选）
        """
        if llm is None:
            raise ValueError("SuperMateAssistant 需要提供 LLM 实例")
        
        self.llm = llm
        self.tools = tools if tools is not None else ALL_TOOLS
        self.tool_map = {t.name: t for t in self.tools}
        self.navigation_tools = navigation_tools
        
        # 注入导航工具
        if navigation_tools:
            set_navigation_tools(navigation_tools)
        
        # 加载系统提示词
        if system_prompt:
            self.system_prompt = system_prompt
        else:
            self.system_prompt = self._load_default_system_prompt()
        
        # 绑定工具到 LLM
        if self.tools:
            self.llm_with_tools = llm.bind_tools(self.tools)
        else:
            self.llm_with_tools = llm
    
    @property
    def assistant_type(self) -> str:
        return "supermate"
    
    @property
    def supports_memory_operations(self) -> bool:
        return True  # 使用我们的工具，可以追踪记忆操作
    
    @property
    def has_internal_tools(self) -> bool:
        return False  # 使用我们的工具
    
    @property
    def has_internal_memory(self) -> bool:
        return False  # 依赖外部记忆管理
    
    def _load_default_system_prompt(self) -> str:
        """加载默认系统提示词"""
        prompt_path = PROMPTS_DIR / "assistant.md"
        with open(prompt_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 提取 "## 输入变量" 之前的内容
        split_markers = ["## 输入变量", "## 输入信息", "## Input"]
        for marker in split_markers:
            if marker in content:
                content = content.split(marker)[0].strip()
                break
        
        # 注入工具列表
        tools_desc = self._format_tools_for_prompt()
        content = content.replace("{available_tools}", tools_desc)
        content = content.replace("{available_skills}", "（无可用技能）")
        
        return content
    
    def _format_tools_for_prompt(self) -> str:
        """格式化工具列表用于提示词"""
        lines = []
        for tool in self.tools:
            lines.append(f"- **{tool.name}**: {tool.description}")
        return "\n".join(lines) if lines else "（无可用工具）"
    
    def _execute_tool(self, tool_call: Dict[str, Any]) -> str:
        """执行工具调用"""
        tool_name = tool_call.get("name")
        tool_args = tool_call.get("args", {})
        
        if tool_name not in self.tool_map:
            return f"错误: 未知工具 '{tool_name}'"
        
        tool = self.tool_map[tool_name]
        try:
            result = tool.invoke(tool_args)
            return result
        except Exception as e:
            return f"工具执行错误: {str(e)}"
    
    # 导航相关工具名称
    NAVIGATION_TOOLS = {"query_navigation_by_date", "query_navigation_by_destination"}
    
    def _extract_navigation_tool_results(self, tool_results: List[Dict]) -> List[Dict]:
        """从工具调用结果中提取导航相关的结果"""
        return [r for r in tool_results if r.get("name") in self.NAVIGATION_TOOLS]
    
    def _run_tool_loop(
        self, 
        messages: List, 
        max_iterations: int = MAX_TOOL_ITERATIONS,
        callbacks: list = None,
        formatter = None,
        tool_results_collector: List[Dict] = None,
    ) -> AIMessage:
        """执行工具调用循环"""
        config = {"callbacks": callbacks} if callbacks else {}
        
        for iteration in range(max_iterations):
            response = self.llm_with_tools.invoke(messages, config=config)
            
            if not response.tool_calls:
                return response
            
            # 输出 AI 的预告文本
            if response.content:
                if formatter:
                    formatter.thought_output(response.content, "")
                else:
                    timestamp = datetime.now().strftime("%H:%M:%S")
                    print(f"    💬 [{timestamp}] {response.content}")
            
            messages.append(response)
            
            for tool_call in response.tool_calls:
                tool_name = tool_call.get("name")
                tool_id = tool_call.get("id")
                tool_args = tool_call.get("args", {})
                
                if formatter:
                    formatter.tool_call_output(tool_name, tool_args, "")
                else:
                    timestamp = datetime.now().strftime("%H:%M:%S")
                    print(f"  🔧 [{timestamp}] 调用工具: {tool_name}({json.dumps(tool_args, ensure_ascii=False)})")
                
                result = self._execute_tool(tool_call)
                
                if formatter:
                    formatter.tool_result_output(result, "")
                else:
                    timestamp = datetime.now().strftime("%H:%M:%S")
                    result_preview = result[:100] + "..." if len(result) > 100 else result
                    print(f"  📋 [{timestamp}] 工具结果: {result_preview}")
                
                if tool_results_collector is not None:
                    tool_results_collector.append({
                        "name": tool_name,
                        "args": tool_args,
                        "result": result,
                    })
                
                messages.append(ToolMessage(
                    content=result,
                    tool_call_id=tool_id,
                    name=tool_name
                ))
        
        print(f"⚠️  达到最大工具调用次数 ({max_iterations})，强制结束")
        return self.llm_with_tools.invoke(messages, config=config)
    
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
        # 设置当前时间
        if context.current_time:
            set_current_time(context.current_time)
        
        # 打印阶段信息
        timestamp = datetime.now().strftime("%H:%M:%S")
        current_preview = context.current_stage[:50] + "..." if len(context.current_stage) > 50 else context.current_stage
        print(f"🤖 [{timestamp}] [SuperMate] 助手响应阶段 [{context.stage_index + 1}/{context.total_stages}]: \"{current_preview}\"")
        
        # 构建消息
        context_message = _build_context_message(context)
        
        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=context_message)
        ]
        
        # 收集工具调用结果
        tool_results_collector = []
        
        try:
            response = self._run_tool_loop(
                messages=messages,
                max_iterations=MAX_TOOL_ITERATIONS,
                callbacks=callbacks,
                formatter=formatter,
                tool_results_collector=tool_results_collector,
            )
            
            response_text = response.content
            
            # 尝试解析 JSON
            try:
                fixed_text = fix_json_output(response_text)
                assistant_turn_data = json.loads(fixed_text)
            except json.JSONDecodeError:
                assistant_turn_data = {"text": response_text, "tool_call": None}
            
        except Exception as exc:
            timestamp = datetime.now().isoformat()
            print(f"[{timestamp}] SuperMateAssistant 调用失败: {exc}")
            raise

        # 处理 tool_call
        primary_tool_call = None
        navigation_destination = None
        
        for tool_result in tool_results_collector:
            if tool_result.get("name") == "start_navigation":
                primary_tool_call = ToolCall(
                    name="start_navigation",
                    arguments=tool_result.get("args", {})
                )
                navigation_destination = tool_result.get("args", {}).get("destination")
                break
        
        # 如果没有 start_navigation，尝试从响应文本解析
        if not primary_tool_call:
            raw_tool_call = assistant_turn_data.get("tool_call")
            if raw_tool_call:
                if isinstance(raw_tool_call, list) and len(raw_tool_call) > 0:
                    raw_tool_call = raw_tool_call[0]
                if isinstance(raw_tool_call, dict):
                    primary_tool_call = ToolCall(**raw_tool_call)
        
        # 提取导航工具结果
        navigation_tool_results = self._extract_navigation_tool_results(tool_results_collector)
        
        return AssistantResponse(
            text=assistant_turn_data.get("text", ""),
            tool_calls=tool_results_collector,
            primary_tool_call=primary_tool_call,
            navigation_destination=navigation_destination,
            navigation_tool_results=navigation_tool_results,
        )


# ============================================================
# 工厂函数
# ============================================================

def get_supermate_assistant(
    llm,
    tools: List = None,
    system_prompt: str = None,
    navigation_tools=None,
) -> SuperMateAssistant:
    """
    获取 SuperMate 助手实例
    
    Args:
        llm: LangChain LLM 实例
        tools: 工具列表（可选）
        system_prompt: 系统提示词（可选）
        navigation_tools: 导航工具实例（可选）
    
    Returns:
        SuperMateAssistant 实例
    """
    return SuperMateAssistant(
        llm=llm,
        tools=tools,
        system_prompt=system_prompt,
        navigation_tools=navigation_tools,
    )
