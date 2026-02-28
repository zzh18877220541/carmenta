# miletalk/utils/token_tracker.py
"""
Token 使用追踪与费用计算模块 - 零侵入设计

启用方式：
    MILETALK_TOKEN_TRACKING=1 python scripts/run_pipeline.py

输出位置：
    output/{timestamp}/token_usage.log
    
特点：
    - 实时追踪每次 LLM 调用的 token 使用
    - 按 Agent 分别统计
    - 根据模型价目表计算费用
    - 支持多模型混用场景
"""
import os
import threading
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
from collections import defaultdict
from dataclasses import dataclass, field

from langchain_core.callbacks import BaseCallbackHandler


# ============================================================
# 模型价目表（单位：USD per 1M tokens）
# ============================================================

# 价格配置：(input_price, output_price) per 1M tokens
MODEL_PRICING = {
    # DeepSeek
    "deepseek-chat": (0.14, 0.28),          # 缓存命中：0.014, 0.28
    "deepseek-reasoner": (0.55, 2.19),      # 缓存命中：0.14, 2.19
    
    # Claude (Anthropic)
    "claude-3-5-sonnet-20241022": (3.0, 15.0),
    "claude-3-5-haiku-20241022": (0.8, 4.0),
    "claude-3-opus-20240229": (15.0, 75.0),
    
    # GPT-4
    "gpt-4o": (2.5, 10.0),
    "gpt-4o-mini": (0.15, 0.6),
    "gpt-4-turbo": (10.0, 30.0),
    
    # Gemini
    "gemini-1.5-flash": (0.075, 0.30),
    "gemini-1.5-pro": (1.25, 5.0),
    "gemini-2.0-flash": (0.10, 0.40),
    "gemini-3-flash": (0.50, 3.00),     # Gemini 3 Flash
    "gemini-2.5-flash": (0.15, 0.60),   # Gemini 2.5 Flash
    
    # 默认（未知模型）
    "default": (1.0, 3.0),
}

# 汇率：USD to CNY
USD_TO_CNY = 7.25


# ============================================================
# 数据结构
# ============================================================

@dataclass
class TokenRecord:
    """单次调用的 Token 记录"""
    agent: str
    model: str
    input_tokens: int
    output_tokens: int
    total_tokens: int
    input_cost_usd: float
    output_cost_usd: float
    total_cost_usd: float
    session_id: Optional[int] = None
    turn_id: Optional[int] = None
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class AgentTokenStats:
    """Agent Token 统计"""
    call_count: int = 0
    total_input_tokens: int = 0
    total_output_tokens: int = 0
    total_cost_usd: float = 0.0
    models_used: Dict[str, int] = field(default_factory=lambda: defaultdict(int))
    
    @property
    def total_tokens(self) -> int:
        return self.total_input_tokens + self.total_output_tokens
    
    @property
    def total_cost_cny(self) -> float:
        return self.total_cost_usd * USD_TO_CNY


# ============================================================
# TokenTracker 核心
# ============================================================

class TokenTracker:
    """Token 使用追踪器"""
    
    _instance: Optional["TokenTracker"] = None
    _lock = threading.Lock()
    
    def __new__(cls):
        """单例模式"""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        
        self.enabled = False
        self.output_file: Optional[Path] = None
        self.start_time: datetime = None
        
        # 统计数据
        self.agent_stats: Dict[str, AgentTokenStats] = defaultdict(AgentTokenStats)
        self.all_records: List[TokenRecord] = []
        self.pending_calls: Dict[str, dict] = {}  # run_id -> {agent, model, session_id, turn_id}
        
        self._data_lock = threading.Lock()
    
    def enable(self, output_dir: Path):
        """启用 Token 追踪"""
        self.enabled = True
        self.output_file = output_dir / "token_usage.log"
        self.start_time = datetime.now()
        
        # 写入头部
        self._write_line("=" * 80)
        self._write_line(f"MileTalk Token 使用追踪")
        self._write_line(f"启动时间: {self.start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        self._write_line(f"汇率: 1 USD = {USD_TO_CNY} CNY")
        self._write_line("=" * 80)
        self._write_line("")
        self._write_line(f"{'Agent':<20} {'Model':<25} {'Input':>8} {'Output':>8} {'Total':>8} {'Cost($)':>10} {'Location':<12}")
        self._write_line("-" * 80)
    
    def _write_line(self, line: str):
        """写入一行到日志文件"""
        if self.output_file:
            with open(self.output_file, 'a', encoding='utf-8') as f:
                f.write(line + "\n")
                f.flush()
    
    def _get_model_price(self, model: str) -> tuple:
        """获取模型价格"""
        # 尝试精确匹配
        if model in MODEL_PRICING:
            return MODEL_PRICING[model]
        
        # 尝试部分匹配
        model_lower = model.lower()
        for key, price in MODEL_PRICING.items():
            if key in model_lower or model_lower in key:
                return price
        
        # 返回默认价格
        return MODEL_PRICING["default"]
    
    def _calculate_cost(self, model: str, input_tokens: int, output_tokens: int) -> tuple:
        """计算费用"""
        input_price, output_price = self._get_model_price(model)
        
        input_cost = (input_tokens / 1_000_000) * input_price
        output_cost = (output_tokens / 1_000_000) * output_price
        total_cost = input_cost + output_cost
        
        return input_cost, output_cost, total_cost
    
    def record_start(
        self, 
        run_id: str, 
        agent: str, 
        model: str = "unknown",
        session_id: int = None, 
        turn_id: int = None
    ):
        """记录调用开始"""
        if not self.enabled:
            return
        
        with self._data_lock:
            self.pending_calls[run_id] = {
                "agent": agent,
                "model": model,
                "session_id": session_id,
                "turn_id": turn_id,
            }
    
    def record_end(
        self, 
        run_id: str, 
        input_tokens: int = 0, 
        output_tokens: int = 0,
        model: str = None
    ):
        """记录调用结束"""
        if not self.enabled:
            return
        
        with self._data_lock:
            if run_id not in self.pending_calls:
                return
            
            call_info = self.pending_calls.pop(run_id)
            
            # 如果提供了新的 model，使用新的
            final_model = model or call_info.get("model", "unknown")
            
            # 计算费用
            input_cost, output_cost, total_cost = self._calculate_cost(
                final_model, input_tokens, output_tokens
            )
            
            # 创建记录
            record = TokenRecord(
                agent=call_info["agent"],
                model=final_model,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                total_tokens=input_tokens + output_tokens,
                input_cost_usd=input_cost,
                output_cost_usd=output_cost,
                total_cost_usd=total_cost,
                session_id=call_info.get("session_id"),
                turn_id=call_info.get("turn_id"),
            )
            
            # 更新统计
            stats = self.agent_stats[record.agent]
            stats.call_count += 1
            stats.total_input_tokens += input_tokens
            stats.total_output_tokens += output_tokens
            stats.total_cost_usd += total_cost
            stats.models_used[final_model] += 1
            
            self.all_records.append(record)
            
            # 实时写入
            self._write_record(record)
    
    def _write_record(self, record: TokenRecord):
        """实时写入记录"""
        location = ""
        if record.session_id is not None:
            location = f"S{record.session_id}"
            if record.turn_id is not None:
                location += f"/T{record.turn_id}"
        
        # 截断模型名称
        model_short = record.model[:23] + ".." if len(record.model) > 25 else record.model
        
        line = (
            f"{record.agent:<20} {model_short:<25} "
            f"{record.input_tokens:>8} {record.output_tokens:>8} {record.total_tokens:>8} "
            f"${record.total_cost_usd:>8.4f} {location:<12}"
        )
        self._write_line(line)
    
    def print_report(self):
        """生成最终报告"""
        if not self.enabled:
            return
        
        self._write_line("")
        self._write_line("=" * 80)
        self._write_line("                          Token 使用统计报告")
        self._write_line("=" * 80)
        self._write_line("")
        
        # 按费用排序
        sorted_agents = sorted(
            self.agent_stats.items(),
            key=lambda x: x[1].total_cost_usd,
            reverse=True
        )
        
        # 总计
        total_input = sum(s.total_input_tokens for _, s in sorted_agents)
        total_output = sum(s.total_output_tokens for _, s in sorted_agents)
        total_cost_usd = sum(s.total_cost_usd for _, s in sorted_agents)
        total_cost_cny = total_cost_usd * USD_TO_CNY
        total_calls = sum(s.call_count for _, s in sorted_agents)
        
        # 表头
        self._write_line(f"{'Agent':<20} {'Calls':>6} {'Input':>10} {'Output':>10} {'Total':>10} {'Cost($)':>10} {'Cost(¥)':>10}")
        self._write_line("-" * 80)
        
        # 各 Agent 统计
        for agent, stats in sorted_agents:
            self._write_line(
                f"{agent:<20} {stats.call_count:>6} "
                f"{stats.total_input_tokens:>10} {stats.total_output_tokens:>10} "
                f"{stats.total_tokens:>10} "
                f"${stats.total_cost_usd:>9.4f} ¥{stats.total_cost_cny:>9.4f}"
            )
        
        self._write_line("-" * 80)
        self._write_line(
            f"{'总计':<20} {total_calls:>6} "
            f"{total_input:>10} {total_output:>10} "
            f"{total_input + total_output:>10} "
            f"${total_cost_usd:>9.4f} ¥{total_cost_cny:>9.4f}"
        )
        
        # 模型使用分布
        self._write_line("")
        self._write_line("📊 模型使用分布:")
        self._write_line("-" * 80)
        
        model_totals = defaultdict(lambda: {"calls": 0, "cost": 0.0})
        for record in self.all_records:
            model_totals[record.model]["calls"] += 1
            model_totals[record.model]["cost"] += record.total_cost_usd
        
        for model, data in sorted(model_totals.items(), key=lambda x: x[1]["cost"], reverse=True):
            pct = (data["cost"] / total_cost_usd * 100) if total_cost_usd > 0 else 0
            self._write_line(f"  {model:<40} {data['calls']:>6} 次  ${data['cost']:>8.4f} ({pct:>5.1f}%)")
        
        # 费用摘要
        self._write_line("")
        self._write_line("=" * 80)
        self._write_line(f"💰 总费用: ${total_cost_usd:.4f} (¥{total_cost_cny:.4f})")
        self._write_line(f"📝 总调用: {total_calls} 次")
        self._write_line(f"📊 总Token: {total_input + total_output:,} (输入: {total_input:,}, 输出: {total_output:,})")
        self._write_line("=" * 80)
        
        # 控制台输出摘要
        print(f"💰 [Token追踪] 总费用: ${total_cost_usd:.4f} (¥{total_cost_cny:.4f})")
        print(f"📊 [Token追踪] 总Token: {total_input + total_output:,} | 报告: {self.output_file}")
    
    def get_current_cost(self) -> dict:
        """获取当前费用统计（用于实时显示）"""
        with self._data_lock:
            total_cost_usd = sum(s.total_cost_usd for s in self.agent_stats.values())
            total_tokens = sum(s.total_tokens for s in self.agent_stats.values())
            return {
                "cost_usd": total_cost_usd,
                "cost_cny": total_cost_usd * USD_TO_CNY,
                "total_tokens": total_tokens,
                "call_count": sum(s.call_count for s in self.agent_stats.values()),
            }
    
    def get_session_stats(self, session_id: int) -> dict:
        """获取指定 session 的 token 统计
        
        Args:
            session_id: 会话 ID
            
        Returns:
            dict: {
                "total_input": int,
                "total_output": int,
                "total_cost_usd": float,
                "agent_breakdown": {"agent_name": {"input": int, "output": int, "cost": float}}
            }
        """
        with self._data_lock:
            session_records = [r for r in self.all_records if r.session_id == session_id]
            agent_breakdown: Dict[str, Dict] = {}
            for r in session_records:
                if r.agent not in agent_breakdown:
                    agent_breakdown[r.agent] = {"input": 0, "output": 0, "cost": 0.0}
                agent_breakdown[r.agent]["input"] += r.input_tokens
                agent_breakdown[r.agent]["output"] += r.output_tokens
                agent_breakdown[r.agent]["cost"] += r.total_cost_usd
            return {
                "total_input": sum(r.input_tokens for r in session_records),
                "total_output": sum(r.output_tokens for r in session_records),
                "total_cost_usd": sum(r.total_cost_usd for r in session_records),
                "agent_breakdown": agent_breakdown,
            }
    
    def get_total_stats(self) -> dict:
        """获取全局累计 token 统计
        
        Returns:
            dict: {
                "total_input": int,
                "total_output": int, 
                "total_cost_usd": float,
            }
        """
        with self._data_lock:
            total_input = sum(s.total_input_tokens for s in self.agent_stats.values())
            total_output = sum(s.total_output_tokens for s in self.agent_stats.values())
            total_cost_usd = sum(s.total_cost_usd for s in self.agent_stats.values())
            return {
                "total_input": total_input,
                "total_output": total_output,
                "total_cost_usd": total_cost_usd,
            }


# ============================================================
# LangChain Callback（零侵入）
# ============================================================

class TokenTrackingCallback(BaseCallbackHandler):
    """
    LangChain Token 追踪回调
    
    通过 LangChain 的 Callbacks 机制自动追踪 Token 使用
    """
    
    def __init__(
        self, 
        agent_name: str = "unknown", 
        model: str = "unknown",
        session_id: int = None, 
        turn_id: int = None
    ):
        super().__init__()
        self.agent_name = agent_name
        self.model = model
        self.session_id = session_id
        self.turn_id = turn_id
        self.tracker = TokenTracker()
    
    def on_llm_start(self, serialized: Dict, prompts: List[str], **kwargs):
        """LLM 调用开始"""
        run_id = str(kwargs.get("run_id", id(self)))
        
        # 尝试从 serialized 中获取模型名称
        model = self.model
        if serialized and "kwargs" in serialized:
            model = serialized["kwargs"].get("model_name", model)
            model = serialized["kwargs"].get("model", model)
        
        self.tracker.record_start(
            run_id=run_id,
            agent=self.agent_name,
            model=model,
            session_id=self.session_id,
            turn_id=self.turn_id,
        )
    
    def on_chat_model_start(self, serialized: Dict, messages, **kwargs):
        """Chat 模型调用开始"""
        run_id = str(kwargs.get("run_id", id(self)))
        
        # 尝试从 serialized 中获取模型名称
        model = self.model
        if serialized and "kwargs" in serialized:
            model = serialized["kwargs"].get("model_name", model)
            model = serialized["kwargs"].get("model", model)
        
        self.tracker.record_start(
            run_id=run_id,
            agent=self.agent_name,
            model=model,
            session_id=self.session_id,
            turn_id=self.turn_id,
        )
    
    def on_llm_end(self, response, **kwargs):
        """LLM 调用结束"""
        run_id = str(kwargs.get("run_id", id(self)))
        
        # 从 response 中提取 token 使用情况
        input_tokens = 0
        output_tokens = 0
        model = None
        
        if hasattr(response, 'llm_output') and response.llm_output:
            usage = response.llm_output.get('token_usage', {})
            input_tokens = usage.get('prompt_tokens', 0) or usage.get('input_tokens', 0)
            output_tokens = usage.get('completion_tokens', 0) or usage.get('output_tokens', 0)
            model = response.llm_output.get('model_name')
        
        # 尝试从 generations 获取
        if hasattr(response, 'generations') and response.generations:
            for gen_list in response.generations:
                for gen in gen_list:
                    if hasattr(gen, 'generation_info') and gen.generation_info:
                        info = gen.generation_info
                        if 'token_usage' in info:
                            usage = info['token_usage']
                            input_tokens = input_tokens or usage.get('prompt_tokens', 0)
                            output_tokens = output_tokens or usage.get('completion_tokens', 0)
        
        self.tracker.record_end(
            run_id=run_id,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            model=model,
        )


# ============================================================
# 全局函数
# ============================================================

def is_token_tracking_enabled() -> bool:
    """检查是否启用 Token 追踪（默认开启，设置 MILETALK_TOKEN_TRACKING=0 可关闭）"""
    return os.environ.get("MILETALK_TOKEN_TRACKING", "1").lower() not in ("0", "false", "no")


def get_token_tracker() -> TokenTracker:
    """获取 TokenTracker 单例"""
    return TokenTracker()


def create_token_callback(
    agent_name: str,
    model: str = "unknown",
    session_id: int = None,
    turn_id: int = None
) -> Optional[TokenTrackingCallback]:
    """创建 Token 追踪回调（如果启用了追踪）"""
    if not is_token_tracking_enabled():
        return None
    return TokenTrackingCallback(
        agent_name=agent_name,
        model=model,
        session_id=session_id,
        turn_id=turn_id
    )
