# src/agents/navigator.py
"""
导航智能体 - 负责导航记录的目的地提取

职责：
1. 目的地提取：当 Assistant 调用导航工具时，提取模糊地点描述
"""
from __future__ import annotations
from typing import Dict, Any
from datetime import datetime
import json
from pathlib import Path
from dotenv import load_dotenv

from langchain_core.output_parsers import JsonOutputParser
from langchain_core.exceptions import OutputParserException

from miletalk.llmconfig import get_llm, get_agent_model, get_agent_temperature, load_prompt_with_kvcache
from miletalk.core.output_patches import fix_json_output

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=ENV_FILE, override=False)

PROMPTS_DIR = Path(__file__).resolve().parents[2] / "prompts" / "Navigator"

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


class NavigatorAgent:
    """
    导航智能体
    
    职责：
    1. 目的地提取：从对话上下文中提取模糊地点描述
    2. 时间解析：将用户的相对时间表达转换为具体日期范围
    3. 历史回溯：根据时间范围检索导航记录并加载到上下文
    """
    
    def __init__(self, llm):
        self.llm = llm
        self.output_parser = JsonOutputParser()
        
        # 加载提示词
        self.extract_prompt = self._create_extract_prompt()
        
        # 创建 chains
        self.extract_chain = self._create_extract_chain()
        
        print(_colorize("=" * 60, "banner"))
        print(_colorize(" 导航智能体初始化完成 ", "title"))
        print(_colorize("=" * 60, "banner"))
    
    def _load_prompt_from_file(self, filename: str) -> str:
        """从 markdown 文件加载提示词"""
        prompt_path = PROMPTS_DIR / filename
        if prompt_path.exists():
            with open(prompt_path, 'r', encoding='utf-8') as f:
                return f.read()
        else:
            raise FileNotFoundError(f"提示词文件不存在: {prompt_path}")
    
    def _create_extract_prompt(self):
        """创建目的地提取提示词（使用 KVCache 优化）"""
        return load_prompt_with_kvcache(PROMPTS_DIR / "navigator_extract.md")
    
    def _create_extract_chain(self):
        """创建目的地提取链"""
        return (
            {
                "user_text": lambda x: x.get("user_text", ""),
                "assistant_text": lambda x: x.get("assistant_text", ""),
                "tool_call_args": lambda x: json.dumps(
                    x.get("tool_call_args", {}), 
                    ensure_ascii=False
                ),
            }
            | self.extract_prompt
            | self.llm
            | fix_json_output
            | self.output_parser
        )
    
    def extract_destination(
        self,
        user_text: str,
        assistant_text: str,
        tool_call_args: Dict[str, Any],
        callbacks: list = None
    ) -> Dict[str, Any]:
        """
        从对话上下文中提取模糊地点描述
        
        Args:
            user_text: 用户说的话
            assistant_text: 助手的回复
            tool_call_args: 导航工具的调用参数
            callbacks: LangChain 回调列表
        
        Returns:
            {
                "destination": str,  # 模糊地点描述
                "reasoning": str
            }
        """
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"🧭 [{timestamp}] 导航提取: 分析目的地...")
        
        payload = {
            "user_text": user_text,
            "assistant_text": assistant_text,
            "tool_call_args": tool_call_args,
        }
        
        try:
            config = {}
            if callbacks:
                config["callbacks"] = callbacks
            
            result = self.extract_chain.invoke(payload, config=config if config else None)
            
            destination = result.get("destination", "未知地点")
            print(f"🧭 [{timestamp}] 导航提取: {destination}")
            
            return result
            
        except OutputParserException as exc:
            print(f"🧭 [{timestamp}] 导航提取解析失败: {exc}")
            return {
                "destination": "未知地点",
                "reasoning": f"解析失败: {exc}"
            }
        except Exception as exc:
            print(f"🧭 [{timestamp}] 导航提取失败: {exc}")
            return {
                "destination": "未知地点",
                "reasoning": f"提取失败: {exc}"
            }


# 创建全局实例
other_kwargs = {
    "response_format": {
        "type": "json_object"
    },
}

llm = get_llm(
    get_agent_model("navigator"),
    temperature=get_agent_temperature("navigator"),
    other_kwargs=other_kwargs
)
navigator = NavigatorAgent(llm)

