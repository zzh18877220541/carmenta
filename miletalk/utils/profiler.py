# miletalk/utils/profiler.py
"""
性能监控模块 - 最小侵入设计

启用方式：
    MILETALK_PROFILING=1 python scripts/run_pipeline.py

输出位置：
    output/{timestamp}/profiling.log
"""
import os
import time
import threading
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
from collections import defaultdict
from dataclasses import dataclass, field

from langchain_core.callbacks import BaseCallbackHandler


# ============================================================
# 数据结构
# ============================================================

@dataclass
class CallRecord:
    """单次调用记录"""
    agent: str
    start_time: float
    end_time: float = 0.0
    duration: float = 0.0
    session_id: Optional[int] = None
    turn_id: Optional[int] = None
    tokens: int = 0
    
    def finish(self):
        self.end_time = time.time()
        self.duration = self.end_time - self.start_time


@dataclass
class AgentStats:
    """Agent 统计"""
    call_count: int = 0
    total_duration: float = 0.0
    total_tokens: int = 0
    durations: List[float] = field(default_factory=list)
    
    @property
    def avg_duration(self) -> float:
        return self.total_duration / self.call_count if self.call_count > 0 else 0.0
    
    @property
    def max_duration(self) -> float:
        return max(self.durations) if self.durations else 0.0
    
    @property
    def min_duration(self) -> float:
        return min(self.durations) if self.durations else 0.0


# ============================================================
# Profiler 核心
# ============================================================

class Profiler:
    """性能监控核心类"""
    
    _instance: Optional["Profiler"] = None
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
        self.start_time: float = 0.0
        
        # 统计数据
        self.agent_stats: Dict[str, AgentStats] = defaultdict(AgentStats)
        self.all_records: List[CallRecord] = []
        self.pending_calls: Dict[str, CallRecord] = {}  # run_id -> record
        
        self._data_lock = threading.Lock()
    
    def enable(self, output_dir: Path):
        """启用性能监控"""
        self.enabled = True
        self.output_file = output_dir / "profiling.log"
        self.start_time = time.time()
        
        # 写入头部
        self._write_line("=" * 70)
        self._write_line(f"MileTalk 性能监控")
        self._write_line(f"启动时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self._write_line("=" * 70)
        self._write_line("")
    
    def _write_line(self, line: str):
        """写入一行到日志文件（实时刷新）"""
        if self.output_file:
            with open(self.output_file, 'a', encoding='utf-8') as f:
                f.write(line + "\n")
                f.flush()  # 确保实时写入
    
    def record_start(self, run_id: str, agent: str, session_id: int = None, turn_id: int = None):
        """记录调用开始"""
        if not self.enabled:
            return
        
        record = CallRecord(
            agent=agent,
            start_time=time.time(),
            session_id=session_id,
            turn_id=turn_id,
        )
        
        with self._data_lock:
            self.pending_calls[run_id] = record
    
    def record_end(self, run_id: str, tokens: int = 0):
        """记录调用结束"""
        if not self.enabled:
            return
        
        with self._data_lock:
            if run_id not in self.pending_calls:
                return
            
            record = self.pending_calls.pop(run_id)
            record.finish()
            record.tokens = tokens
            
            # 更新统计
            stats = self.agent_stats[record.agent]
            stats.call_count += 1
            stats.total_duration += record.duration
            stats.total_tokens += tokens
            stats.durations.append(record.duration)
            
            self.all_records.append(record)
            
            # 实时写入
            self._write_call_record(record)
    
    def _write_call_record(self, record: CallRecord):
        """实时写入调用记录"""
        elapsed = record.end_time - self.start_time
        location = ""
        if record.session_id is not None:
            location = f" [S{record.session_id}"
            if record.turn_id is not None:
                location += f"/T{record.turn_id}"
            location += "]"
        
        line = f"[{elapsed:7.1f}s] {record.agent:<20} {record.duration:6.2f}s{location}"
        if record.tokens > 0:
            line += f" ({record.tokens} tokens)"
        
        self._write_line(line)
    
    def print_report(self):
        """生成最终报告"""
        if not self.enabled:
            return
        
        total_time = time.time() - self.start_time
        
        self._write_line("")
        self._write_line("=" * 70)
        self._write_line("                         性能统计报告")
        self._write_line("=" * 70)
        self._write_line("")
        
        # 按耗时排序
        sorted_agents = sorted(
            self.agent_stats.items(),
            key=lambda x: x[1].total_duration,
            reverse=True
        )
        
        total_llm_time = sum(s.total_duration for _, s in sorted_agents)
        
        # 表头
        self._write_line(f"{'Agent':<20} {'调用次数':>8} {'总耗时':>10} {'平均':>8} {'最大':>8} {'占比':>8}")
        self._write_line("-" * 70)
        
        # 各 Agent 统计
        for agent, stats in sorted_agents:
            pct = (stats.total_duration / total_llm_time * 100) if total_llm_time > 0 else 0
            self._write_line(
                f"{agent:<20} {stats.call_count:>8} "
                f"{stats.total_duration:>9.1f}s {stats.avg_duration:>7.2f}s "
                f"{stats.max_duration:>7.2f}s {pct:>7.1f}%"
            )
        
        self._write_line("-" * 70)
        total_calls = sum(s.call_count for _, s in sorted_agents)
        self._write_line(f"{'总计':<20} {total_calls:>8} {total_llm_time:>9.1f}s")
        
        # 最慢的调用
        self._write_line("")
        self._write_line("🔥 最慢的 10 次调用:")
        self._write_line("-" * 70)
        
        slowest = sorted(self.all_records, key=lambda x: x.duration, reverse=True)[:10]
        for i, record in enumerate(slowest, 1):
            location = ""
            if record.session_id is not None:
                location = f"S{record.session_id}"
                if record.turn_id is not None:
                    location += f"/T{record.turn_id}"
            self._write_line(f"#{i:<2} {record.agent:<20} {record.duration:>6.2f}s  {location}")
        
        # 总结
        self._write_line("")
        self._write_line("-" * 70)
        self._write_line(f"Pipeline 总耗时: {total_time:.1f}s")
        self._write_line(f"LLM 调用耗时:    {total_llm_time:.1f}s ({total_llm_time/total_time*100:.1f}%)")
        self._write_line(f"其他耗时:        {total_time - total_llm_time:.1f}s ({(total_time - total_llm_time)/total_time*100:.1f}%)")
        self._write_line("=" * 70)
        
        print(f"📊 [性能监控] 报告已保存: {self.output_file}")


# ============================================================
# LangChain Callback（零侵入）
# ============================================================

class TimingCallback(BaseCallbackHandler):
    """
    LangChain 计时回调
    
    通过 LangChain 的 Callbacks 机制自动监控所有 LLM 调用
    """
    
    def __init__(self, agent_name: str = "unknown", session_id: int = None, turn_id: int = None):
        super().__init__()
        self.agent_name = agent_name
        self.session_id = session_id
        self.turn_id = turn_id
        self.profiler = Profiler()
    
    def on_llm_start(self, serialized: Dict[str, Any], prompts: List[str], **kwargs):
        """LLM 调用开始"""
        run_id = str(kwargs.get("run_id", id(self)))
        self.profiler.record_start(
            run_id=run_id,
            agent=self.agent_name,
            session_id=self.session_id,
            turn_id=self.turn_id,
        )
    
    def on_llm_end(self, response, **kwargs):
        """LLM 调用结束"""
        run_id = str(kwargs.get("run_id", id(self)))
        
        # 尝试获取 token 数量
        tokens = 0
        if hasattr(response, 'llm_output') and response.llm_output:
            usage = response.llm_output.get('token_usage', {})
            tokens = usage.get('total_tokens', 0)
        
        self.profiler.record_end(run_id=run_id, tokens=tokens)


# ============================================================
# 全局函数
# ============================================================

def is_profiling_enabled() -> bool:
    """检查是否启用性能监控"""
    return os.environ.get("MILETALK_PROFILING", "").lower() in ("1", "true", "yes")


def get_profiler() -> Profiler:
    """获取 Profiler 单例"""
    return Profiler()


def create_timing_callback(agent_name: str, session_id: int = None, turn_id: int = None) -> Optional[TimingCallback]:
    """创建计时回调（如果启用了监控）"""
    if not is_profiling_enabled():
        return None
    return TimingCallback(agent_name=agent_name, session_id=session_id, turn_id=turn_id)





