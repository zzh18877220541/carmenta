"""
Console Output Formatter - 控制台输出格式化器

提供彩色的控制台输出，特别高亮显示"我的思考"部分
线程安全实现，支持并行生成
"""

from typing import Dict
from .base import OutputFormatter
from miletalk.core.models import Turn, UserProfile
import threading


class ConsoleOutputFormatter(OutputFormatter):
    """控制台输出格式化器
    
    特性：
    - 彩色输出，不同角色使用不同颜色
    - 特别高亮"我的思考"部分（洋红色）
    - 清晰的会话和轮次分隔
    - 显示标记和工具调用信息
    - 线程安全，支持并行生成
    """
    
    # 类级别的输出锁，确保所有实例共享
    _output_lock = threading.Lock()
    
    # ANSI 颜色代码
    RESET = "\033[0m"
    COLORS = {
        "user": "\033[96m",        # 青色 - 用户
        "assistant": "\033[92m",   # 绿色 - 助手
        "session": "\033[95m",     # 紫色 - 会话标题
        "turn": "\033[94m",        # 蓝色 - 轮次标记
        "detail": "\033[90m",      # 灰色 - 详细信息
        "tool": "\033[93m",        # 黄色 - 工具调用（旧）
        "tool_call": "\033[38;5;208m",   # 橙色 - 调用工具
        "tool_result": "\033[94m",       # 蓝色 - 工具结果
        "flag": "\033[33m",        # 橙黄色 - 标记
        "divider": "\033[90m",     # 灰色 - 分隔线
        "thinking": "\033[35m",    # 洋红色 - 思考部分（重点高亮）
        "stage": "\033[36m",       # 青色 - 阶段信息
        "reason": "\033[33m",      # 黄色 - 理由说明
        "speech": "\033[97m",      # 亮白色 - 实际说话内容
        "memory": "\033[35m",      # 紫色 - 记忆操作
        "warning": "\033[93m",     # 黄色 - 警告
        "error": "\033[91m",       # 红色 - 错误
    }
    
    def _colorize(self, text: str, color_key: str) -> str:
        """给文本添加颜色
        
        Args:
            text: 要着色的文本
            color_key: 颜色键名
            
        Returns:
            带ANSI颜色代码的文本
        """
        color = self.COLORS.get(color_key, "")
        return f"{color}{text}{self.RESET}"
    
    def user_profile_display(self, user_profile: UserProfile):
        """显示用户档案（线程安全）"""
        with self._output_lock:
            divider = "═" * 70
            print(self._colorize(f"\n{divider}", "divider"))
            print(self._colorize("  👤 用户档案", "session"))
            print(self._colorize(divider, "divider"))
            
            # 基本信息
            basic_info = f"  姓名: {user_profile.name} | 性别: {user_profile.gender}"
            if user_profile.age:
                basic_info += f" | 年龄: {user_profile.age}岁"
            print(self._colorize(basic_info, "user"))
            
            # 所在城市
            if user_profile.city:
                print(self._colorize(f"  🌆 所在城市: {user_profile.city}", "detail"))
            
            # 地址信息
            print(self._colorize(f"  🏠 家庭住址: {user_profile.home_address}", "user"))
            if user_profile.work_address:
                print(self._colorize(f"  💼 工作地址: {user_profile.work_address}", "detail"))
            
            # 老家信息
            if user_profile.hometown_city or user_profile.hometown_address:
                hometown_info = "  🏡 老家: "
                if user_profile.hometown_city:
                    hometown_info += user_profile.hometown_city
                if user_profile.hometown_address:
                    if user_profile.hometown_city:
                        hometown_info += f" - {user_profile.hometown_address}"
                    else:
                        hometown_info += user_profile.hometown_address
                print(self._colorize(hometown_info, "detail"))
            
            # 孩子信息
            if user_profile.child_name or user_profile.child_age:
                print(self._colorize("  👶 孩子信息:", "detail"))
                child_basic = "    "
                if user_profile.child_name:
                    child_basic += f"姓名: {user_profile.child_name}"
                if user_profile.child_age:
                    if user_profile.child_name:
                        child_basic += f" | "
                    child_basic += f"年龄: {user_profile.child_age}岁"
                if user_profile.child_school_type:
                    child_basic += f" | 学校类型: {user_profile.child_school_type}"
                print(self._colorize(child_basic, "detail"))
                if user_profile.child_school_address:
                    print(self._colorize(f"    🏫 学校地址: {user_profile.child_school_address}", "detail"))
            
            # 常去地点
            if user_profile.frequent_places:
                print(self._colorize(f"  📍 常去地点:", "detail"))
                for place in user_profile.frequent_places:
                    place_type = place.get('type', '')
                    place_name = place.get('name', '未知')
                    place_addr = place.get('address', '未知')
                    # 格式：类型: 名称（地址）
                    if place_type:
                        print(self._colorize(f"    • {place_type}: {place_name}（{place_addr}）", "detail"))
                    else:
                        print(self._colorize(f"    • {place_name}（{place_addr}）", "detail"))
            
            # 偏好信息
            if user_profile.music_preference:
                print(self._colorize(f"  🎵 音乐偏好: {user_profile.music_preference}", "detail"))
            if user_profile.driving_style:
                print(self._colorize(f"  🚗 驾驶风格: {user_profile.driving_style}", "detail"))
            
            # 车辆信息
            if user_profile.car_model:
                print(self._colorize(f"  🚙 车型: {user_profile.car_model}", "detail"))
            if user_profile.plate_number:
                print(self._colorize(f"  🔢 车牌: {user_profile.plate_number}", "detail"))
            
            # 其他信息
            if user_profile.metadata:
                print(self._colorize("  📋 其他信息:", "detail"))
                for key, value in user_profile.metadata.items():
                    print(self._colorize(f"    • {key}: {value}", "detail"))
            
            print(self._colorize(divider, "divider"))
    
    def address_selection_start(self, city: str, use_api: bool):
        """地址选取开始（线程安全）
        
        Args:
            city: 目标城市
            use_api: 是否使用高德地图 API
        """
        with self._output_lock:
            source = "高德地图 API" if use_api else "本地预置数据"
            print(self._colorize(f"\n  📍 [地址选取] 城市: {city} | 数据源: {source}", "detail"))
    
    def address_selection_result(
        self, 
        address_type: str, 
        name: str, 
        address: str,
        from_cache: bool = False
    ):
        """地址选取结果（线程安全）
        
        Args:
            address_type: 地址类型（如：住宅、办公、健身房等）
            name: 地点名称
            address: 完整地址
            from_cache: 是否来自缓存
        """
        with self._output_lock:
            cache_tag = " [缓存]" if from_cache else ""
            print(self._colorize(f"    ✓ {address_type}: {name}{cache_tag}", "detail"))
            print(self._colorize(f"      {address}", "detail"))
    
    def address_selection_fallback(self, reason: str, fallback_city: str = None):
        """地址选取回退（线程安全）
        
        Args:
            reason: 回退原因
            fallback_city: 回退使用的城市（可选）
        """
        with self._output_lock:
            if fallback_city:
                print(self._colorize(f"    ⚠️ {reason}，使用 {fallback_city} 的数据", "warning"))
            else:
                print(self._colorize(f"    ⚠️ {reason}", "warning"))
    
    def address_selection_complete(self, total_count: int):
        """地址选取完成（线程安全）
        
        Args:
            total_count: 选取的地址总数
        """
        with self._output_lock:
            print(self._colorize(f"    ── 共选取 {total_count} 个真实地址 ──", "detail"))
    
    def session_start(self, session_id: int, total_sessions: int, scenario_name: str, 
                      start_time=None, end_time=None, memory_topic_time=None):
        """会话开始 - 打印会话头部（线程安全）"""
        with self._output_lock:
            divider = "═" * 70
            print(self._colorize(f"\n{divider}", "divider"))
            header = f"  📋 会话 {session_id}/{total_sessions} - {scenario_name}"
            print(self._colorize(header, "session"))
            
            # 打印时间信息
            if start_time:
                time_str = start_time.strftime("%Y-%m-%d %H:%M:%S") if hasattr(start_time, 'strftime') else str(start_time)
                print(self._colorize(f"  ⏰ 开始时间: {time_str}", "detail"))
            if end_time:
                time_str = end_time.strftime("%Y-%m-%d %H:%M:%S") if hasattr(end_time, 'strftime') else str(end_time)
                print(self._colorize(f"  ⏰ 结束时间: {time_str}", "detail"))
            if memory_topic_time:
                time_str = memory_topic_time.strftime("%Y-%m-%d %H:%M:%S") if hasattr(memory_topic_time, 'strftime') else str(memory_topic_time)
                print(self._colorize(f"  🧠 记忆话题时间: {time_str}", "detail"))
            
            print(self._colorize(divider, "divider"))
    
    def turn_start(self, speaker: str, turn_id: int):
        """输出轮次开始标题（线程安全）
        
        用于在工具调用之前输出轮次标题
        
        Args:
            speaker: "user" 或 "assistant"
            turn_id: 轮次 ID
        """
        with self._output_lock:
            if speaker == "user":
                speaker_label = "👤 用户"
                color_key = "user"
            else:
                speaker_label = "🤖 助手"
                color_key = "assistant"
            
            header = f"\n  [{speaker_label}] Turn {turn_id}"
            print(self._colorize(header, color_key))
    
    def turn_content(self, turn: Turn):
        """输出轮次内容（线程安全）
        
        用于在工具调用之后输出轮次的文本内容和标记
        
        Args:
            turn: 对话轮次对象
        """
        with self._output_lock:
            color_key = "user" if turn.speaker == "user" else "assistant"
            
            # 打印对话内容
            if turn.text:
                self._print_text_with_thinking(turn.text, color_key)
            
            # 打印标记和工具调用
            self._print_flags_and_tools(turn)
    
    def turn_output(self, turn: Turn, turn_id: int):
        """输出单个对话轮次（线程安全）
        
        这是组合方法，适用于不需要分开输出标题和内容的场景
        """
        with self._output_lock:
            # 确定说话者信息
            if turn.speaker == "user":
                speaker_label = "👤 用户"
                color_key = "user"
            else:
                speaker_label = "🤖 助手"
                color_key = "assistant"
            
            # 打印说话者和轮次标题
            header = f"\n  [{speaker_label}] Turn {turn_id}"
            print(self._colorize(header, color_key))
            
            # 打印对话内容，特别处理"我的思考"部分
            if turn.text:
                self._print_text_with_thinking(turn.text, color_key)
            
            # 打印标记和工具调用
            self._print_flags_and_tools(turn)
    
    def _print_text_with_thinking(self, text: str, base_color: str):
        """打印文本，解析JSON格式的思考过程并用不同颜色高亮
        
        Args:
            text: 要打印的文本
            base_color: 基础颜色键名
        """
        import json
        
        # 尝试解析为JSON（用户的新格式）
        try:
            data = json.loads(text)
            
            # 如果是JSON格式，按照结构化方式显示
            if isinstance(data, dict):
                # 显示思考过程
                print(self._colorize("    💭 思考过程:", "thinking"))
                
                if "stage" in data:
                    print(self._colorize(f"      当前阶段: {data['stage']}", "stage"))
                
                if "last_stage" in data:
                    print(self._colorize(f"      上一阶段: {data['last_stage']}", "stage"))
                
                if "stage_reason" in data:
                    print(self._colorize(f"      阶段判断: {data['stage_reason']}", "reason"))
                
                # 显示实际说话内容
                if "text" in data:
                    print(self._colorize(f"\n    💬 说话内容:", "speech"))
                    print(self._colorize(f"      {data['text']}", "speech"))
                
                if "text_reason" in data:
                    print(self._colorize(f"      理由: {data['text_reason']}", "reason"))
                
                # 显示其他推理过程
                if "query_reason" in data:
                    print(self._colorize(f"\n    🔍 Query判断: {data['query_reason']}", "reason"))
                
                if "end_reason" in data:
                    print(self._colorize(f"    ✓ End判断: {data['end_reason']}", "reason"))
                
                return
        except (json.JSONDecodeError, TypeError):
            pass
        
        # 如果不是JSON格式，使用原来的逻辑（兼容旧格式）
        lines = text.split('\n')
        in_thinking = False
        in_code_block = False
        
        for line in lines:
            stripped = line.strip()
            
            # 检测"我的思考"开始
            if stripped.startswith("我的思考") or stripped.startswith("我的思考："):
                in_thinking = True
                print(self._colorize(f"    {line}", "thinking"))
                continue
            
            # 检测代码块开始（思考结束）
            if stripped.startswith("```"):
                in_thinking = False
                in_code_block = not in_code_block
                print(self._colorize(f"    {line}", base_color))
                continue
            
            # 根据当前状态选择颜色
            if in_thinking:
                print(self._colorize(f"    {line}", "thinking"))
            else:
                print(self._colorize(f"    {line}", base_color))
    
    def _print_flags_and_tools(self, turn: Turn):
        """打印标记和工具调用信息
        
        Args:
            turn: 对话轮次对象
        """
        # 收集标记
        flags = []
        if turn.query:
            flags.append("🔍 查询")
        if turn.answer:
            flags.append("💬 回答")
        if turn.end:
            flags.append("✓ 结束")
        if turn.error:
            flags.append("❌ 错误")
        
        # 注意：工具调用已在 tool_call_output 中输出，这里不再重复
        
        # 打印标记
        if flags:
            flags_text = f"    [{' | '.join(flags)}]"
            print(self._colorize(flags_text, "flag"))
    
    def session_end(self):
        """会话结束（线程安全）"""
        with self._output_lock:
            print(self._colorize("\n  ✓ 会话结束", "detail"))
    
    def thought_output(self, text: str, prefix: str = ""):
        """输出 AI 预告文本（线程安全）
        
        在调用工具之前输出 AI 说的话
        
        Args:
            text: AI 的预告文本
            prefix: 前缀
        """
        from datetime import datetime
        with self._output_lock:
            timestamp = datetime.now().strftime("%H:%M:%S")
            print(self._colorize(f"    💬 [{timestamp}]{prefix} {text}", "assistant"))
    
    def tool_call_output(self, tool_call: dict, prefix: str = ""):
        """输出工具调用信息（线程安全）
        
        Args:
            tool_call: 工具调用字典（任意格式，直接 JSON 输出）
            prefix: 前缀标识（如 "[Router]"）
        """
        import json
        from datetime import datetime
        with self._output_lock:
            timestamp = datetime.now().strftime("%H:%M:%S")
            tool_str = json.dumps(tool_call, ensure_ascii=False)
            print(self._colorize(f"  🔧 [{timestamp}]{prefix} 工具调用: {tool_str}", "tool_call"))
    
    def tool_result_output(self, result: dict | str, prefix: str = "", max_length: int = 300):
        """输出工具结果信息（线程安全）
        
        Args:
            result: 工具执行结果（dict 或 str，dict 会 JSON 序列化）
            prefix: 前缀标识（如 "[Router]"）
            max_length: 结果预览最大长度（默认300字符）
        """
        import json
        from datetime import datetime
        with self._output_lock:
            timestamp = datetime.now().strftime("%H:%M:%S")
            if isinstance(result, dict):
                result_str = json.dumps(result, ensure_ascii=False)
            else:
                result_str = str(result)
            result_preview = result_str[:max_length] + "..." if len(result_str) > max_length else result_str
            print(self._colorize(f"  📋 [{timestamp}]{prefix} 工具结果: {result_preview}", "tool_result"))
    
    def environment_output(self, description: str):
        """输出环境描述（线程安全）
        
        Args:
            description: 环境描述文本
        """
        from datetime import datetime
        with self._output_lock:
            timestamp = datetime.now().strftime("%H:%M:%S")
            print(self._colorize(f"  🌍 [{timestamp}] 环境: {description}", "detail"))
    
    def conversation_complete(self, total_sessions: int):
        """对话完成 - 打印总结（线程安全）"""
        with self._output_lock:
            print(self._colorize("\n" + "═" * 70, "divider"))
            print(self._colorize(f"  ✓ 对话生成完成！共 {total_sessions} 个会话", "session"))
            print(self._colorize("═" * 70 + "\n", "divider"))
    
    def memory_operation(self, operation_type: str, details: dict):
        """输出记忆操作（线程安全）
        
        Args:
            operation_type: 操作类型 ('add', 'update', 'delete', 'noop', 'error')
            details: 操作详情字典
        """
        with self._output_lock:
            self._memory_operation_impl(operation_type, details)
    
    def _memory_operation_impl(self, operation_type: str, details: dict):
        """记忆操作的实际实现（不加锁，由调用者负责）"""
        if operation_type == 'start':
            # 记忆管理开始
            print(self._colorize("      🧠 [记忆管理] 分析对话...", "memory"))
            if 'user_text' in details:
                user_preview = details['user_text'][:80]
                if len(details['user_text']) > 80:
                    user_preview += "..."
                print(self._colorize(f"        用户: {user_preview}", "detail"))
            if 'assistant_text' in details:
                assistant_preview = details['assistant_text'][:80]
                if len(details['assistant_text']) > 80:
                    assistant_preview += "..."
                print(self._colorize(f"        助手: {assistant_preview}", "detail"))
            if 'memory_count' in details:
                print(self._colorize(f"        当前记忆数: {details['memory_count']}", "detail"))
        
        elif operation_type == 'manager_output':
            # 显示管理器输出
            print(self._colorize(f"      🧠 [记忆管理] 管理器输出:", "memory"))
            if 'output' in details:
                for line in details['output'].strip().split('\n'):
                    if line.strip():
                        print(self._colorize(f"        {line.strip()}", "detail"))
        
        elif operation_type == 'result':
            # 显示执行结果
            success = details.get('success', 0)
            failure = details.get('failure', 0)
            total = details.get('total', 0)
            print(self._colorize(f"      🧠 [记忆管理] 执行结果: {total} 个操作 (成功: {success}, 失败: {failure})", "memory"))
        
        elif operation_type == 'add':
            # 添加记忆
            content_preview = details.get('content', '')[:50]
            if len(details.get('content', '')) > 50:
                content_preview += "..."
            retention_type = details.get('retention_type', '')
            print(self._colorize(f"        ✓ 添加记忆: {content_preview} ({retention_type})", "memory"))
            if 'reason' in details and details['reason']:
                print(self._colorize(f"          原因: {details['reason']}", "detail"))
        
        elif operation_type == 'update':
            # 更新记忆
            content_preview = details.get('content', '')[:50]
            if len(details.get('content', '')) > 50:
                content_preview += "..."
            memory_id = details.get('memory_id', '')
            print(self._colorize(f"        ✓ 更新记忆: {memory_id} - {content_preview}", "memory"))
            if 'reason' in details and details['reason']:
                print(self._colorize(f"          原因: {details['reason']}", "detail"))
        
        elif operation_type == 'delete':
            # 删除记忆
            memory_id = details.get('memory_id', '')
            print(self._colorize(f"        ✓ 删除记忆: {memory_id}", "memory"))
            if 'reason' in details and details['reason']:
                print(self._colorize(f"          原因: {details['reason']}", "detail"))
        
        elif operation_type == 'noop':
            # 无操作
            reason = details.get('reason', '')
            print(self._colorize(f"        - 无操作: {reason}", "detail"))
        
        elif operation_type == 'error':
            # 错误
            error_msg = details.get('error', '')
            print(self._colorize(f"      🧠 [记忆管理] 错误: {error_msg}", "error"))
            if 'traceback' in details:
                print(self._colorize(f"        {details['traceback']}", "error"))
        
        elif operation_type == 'unknown':
            # 未知操作
            action = details.get('action', 'unknown')
            print(self._colorize(f"        ? 未知操作: {action}", "warning"))
        
        elif operation_type == 'empty':
            # 没有操作
            print(self._colorize(f"        - 没有记忆操作", "detail"))
        
        elif operation_type == 'expired_cleanup':
            # 过期记忆清理
            count = details.get('count', 0)
            current_time = details.get('current_time')
            date_str = current_time.strftime("%Y-%m-%d") if hasattr(current_time, 'strftime') else str(current_time)
            print(self._colorize(f"\n      🗑️  [记忆清理] 清除 {count} 条过期记忆 (当前日期: {date_str})", "warning"))
            
            expired_details = details.get('details', [])
            for mem in expired_details:
                content_preview = mem.get('content', '')[:50]
                if len(mem.get('content', '')) > 50:
                    content_preview += "..."
                invalid_at = mem.get('invalid_at', '')
                print(self._colorize(f"        ✗ 已删除: {content_preview}", "detail"))
                print(self._colorize(f"          过期日期: {invalid_at}", "detail"))
    
    def review_output(self, result: dict, reasoning_max_length: int = 100):
        """输出审核结果（线程安全）
        
        Args:
            result: 审核结果字典
            reasoning_max_length: 推理文字显示的最大长度
        """
        with self._output_lock:
            self._review_output_impl(result, reasoning_max_length)
    
    def _review_output_impl(self, result: dict, reasoning_max_length: int):
        """审核结果输出的实际实现（不加锁，由调用者负责）"""
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        print(self._colorize(f"\n{'='*60}", "session"))
        print(self._colorize(f"  📋 [{timestamp}] 审核结果详情", "session"))
        print(self._colorize(f"{'='*60}", "session"))
        
        # 打印每条评审
        reviews = result.get("reviews", [])
        for review in reviews:
            pair_id = review.get("turn_id", review.get("pair_id", "?"))
            user_q = review.get("user_question", "")[:50]
            assistant_a = review.get("assistant_answer", "")[:80]
            
            print(self._colorize(f"\n  ── 对话对 #{pair_id} ──", "turn"))
            print(self._colorize(f"  👤 用户: {user_q}...", "detail"))
            print(self._colorize(f"  🤖 助手: {assistant_a}...", "detail"))
            
            # 1. 工具使用
            tool_usage = review.get("tool_usage", {})
            classification = tool_usage.get("classification", "not_applicable")
            cls_emoji_map = {
                "correct_call": ("🟢", "assistant"),
                "error_call": ("🔴", "error"),
                "missed_call": ("🔴", "error"),
                "tool_unavailable": ("🟡", "warning"),
                "not_applicable": ("⚪", "detail"),
            }
            cls_emoji, cls_color = cls_emoji_map.get(classification, ("⚪", "detail"))
            tu_calls = tool_usage.get("tool_calls", [])
            calls_str = f" → {', '.join(tu_calls)}" if tu_calls else ""
            print(self._colorize(f"  {cls_emoji} 工具: {classification}{calls_str}", cls_color))
            for issue in tool_usage.get("issues", []):
                print(self._colorize(f"     ⚠️  {issue}", "warning"))
            
            # 2. 记忆使用
            mem_usage = review.get("memory_usage", {})
            if mem_usage:
                mu_icon = "✓" if mem_usage.get("score") else "✗"
                mu_color = "turn" if mem_usage.get("score") else "error"
                print(self._colorize(f"  📚 记忆: {mu_icon}", mu_color))
                mu_reasoning = mem_usage.get("reasoning", "")
                if mu_reasoning:
                    preview = mu_reasoning[:reasoning_max_length]
                    if len(mu_reasoning) > reasoning_max_length:
                        preview += "..."
                    print(self._colorize(f"     💭 {preview}", "detail"))
                for issue in mem_usage.get("issues", []):
                    print(self._colorize(f"     ⚠️  {issue}", "warning"))
            
            # 3. 回复质量
            resp_quality = review.get("response_quality", {})
            if resp_quality:
                rq_icon = "✓" if resp_quality.get("score") else "✗"
                rq_color = "turn" if resp_quality.get("score") else "error"
                rq_issues = resp_quality.get("issues", [])
                if not resp_quality.get("score") or rq_issues:
                    print(self._colorize(f"  💬 回复质量: {rq_icon}", rq_color))
                    for issue in rq_issues:
                        print(self._colorize(f"     ⚠️  {issue}", "warning"))
            
            # 4. 答案准确性
            answer_acc = review.get("answer_accuracy", {})
            acc_score = answer_acc.get("score", "not_applicable") if answer_acc else "not_applicable"
            if acc_score and acc_score != "not_applicable":
                acc_display = {"correct": "🟢 正确", "partially_correct": "🟡 部分正确", "incorrect": "🔴 错误"}
                print(self._colorize(f"  🎯 答案准确性: {acc_display.get(acc_score, acc_score)}", "turn"))
                acc_reasoning = answer_acc.get("reasoning", "")
                if acc_reasoning:
                    preview = acc_reasoning[:reasoning_max_length]
                    if len(acc_reasoning) > reasoning_max_length:
                        preview += "..."
                    print(self._colorize(f"     💭 {preview}", "detail"))
                for issue in answer_acc.get("issues", []):
                    print(self._colorize(f"     ⚠️  {issue}", "warning"))
            
            # 5. 建议
            suggestions = review.get("suggestions", [])
            if suggestions:
                print(self._colorize(f"  💡 建议:", "turn"))
                for sug in suggestions[:3]:
                    print(self._colorize(f"     - {sug}", "detail"))
        
        # 打印总结
        summary = result.get("session_summary", {})
        if summary:
            print(self._colorize(f"\n  ── 总结 ──", "turn"))
            
            # 工具统计
            ts = summary.get("tool_statistics", {})
            if ts:
                correct = ts.get("correct_calls", 0)
                errors = ts.get("error_calls", 0)
                missed = ts.get("missed_calls", 0)
                unavail = ts.get("tool_unavailable", 0)
                total = ts.get("total_tool_scenes", 0)
                if total > 0:
                    rate = correct / total * 100
                    emoji = "🟢" if errors == 0 and missed == 0 else "🔴"
                    parts = [f"{correct}/{total} 正确 ({rate:.0f}%)"]
                    if errors > 0:
                        parts.append(f"{errors} 错误")
                    if missed > 0:
                        parts.append(f"{missed} 遗漏")
                    if unavail > 0:
                        parts.append(f"{unavail} 不可用")
                    print(self._colorize(f"  {emoji} 工具: {', '.join(parts)}", "assistant" if errors == 0 and missed == 0 else "error"))
            
            # 记忆错误
            mem_errors = summary.get("memory_errors", 0)
            if mem_errors > 0:
                print(self._colorize(f"  🔴 记忆错误: {mem_errors}", "error"))
            
            # 记忆测试结果
            mem_test = summary.get("memory_test_result", "")
            if mem_test:
                test_map = {"correct": "🟢 正确", "partially_correct": "🟡 部分正确", "incorrect": "🔴 错误"}
                print(self._colorize(f"  🧠 记忆测试: {test_map.get(mem_test, mem_test)}", "turn"))
            
            # 答案准确性
            acc_score = summary.get("answer_accuracy_score", "")
            if acc_score and acc_score != "not_applicable":
                acc_map = {"correct": "🟢 正确", "partially_correct": "🟡 部分正确", "incorrect": "🔴 错误"}
                print(self._colorize(f"  🎯 答案准确性: {acc_map.get(acc_score, acc_score)}", "turn"))
            
            # 常见问题
            common_issues = summary.get("common_issues", [])
            if common_issues:
                print(self._colorize(f"  ⚠️  常见问题: {', '.join(common_issues)}", "warning"))
            
            # 总体评价
            assessment = summary.get("overall_assessment", "")
            if assessment:
                assessment_preview = assessment[:200]
                if len(assessment) > 200:
                    assessment_preview += "..."
                print(self._colorize(f"  📝 总体评价: {assessment_preview}", "detail"))
        
        print(self._colorize(f"{'='*60}\n", "session"))
    
    def review_empty(self, session_id: int = None):
        """输出无需审核的提示（线程安全）"""
        with self._output_lock:
            from datetime import datetime
            timestamp = datetime.now().strftime("%H:%M:%S")
            session_info = f" (Session {session_id})" if session_id else ""
            print(self._colorize(f"📋 [{timestamp}] 审核{session_info}: 本 session 没有需要评审的回复 (answer=True)", "detail"))
    
    def review_count(self, count: int, session_id: int = None):
        """输出待审核数量（线程安全）"""
        with self._output_lock:
            from datetime import datetime
            timestamp = datetime.now().strftime("%H:%M:%S")
            session_info = f" (Session {session_id})" if session_id else ""
            print(self._colorize(f"📋 [{timestamp}] 审核{session_info}: 发现 {count} 条需要评审的回复", "turn"))
    
    def review_error(self, error: str, session_id: int = None):
        """输出审核错误（线程安全）"""
        with self._output_lock:
            from datetime import datetime
            timestamp = datetime.now().strftime("%H:%M:%S")
            session_info = f" (Session {session_id})" if session_id else ""
            print(self._colorize(f"📋 [{timestamp}] 审核{session_info} 失败: {error}", "error"))
    
    def session_warning(self, message: str):
        """输出会话警告信息（线程安全）
        
        Args:
            message: 警告信息
        """
        from datetime import datetime
        with self._output_lock:
            timestamp = datetime.now().strftime("%H:%M:%S")
            print(self._colorize(f"\n  ⚠️  [{timestamp}] {message}", "warning"))
    
    def error_output(self, message: str):
        """输出错误信息（线程安全）
        
        Args:
            message: 错误信息
        """
        from datetime import datetime
        with self._output_lock:
            timestamp = datetime.now().strftime("%H:%M:%S")
            print(self._colorize(f"\n  ❌ [{timestamp}] {message}", "error"))
    
    def assistant_latency(self, turn_id: int, latency_seconds: float):
        """输出助手回复延迟（线程安全）"""
        with self._output_lock:
            print(self._colorize(f"    [Turn {turn_id}] TTFT: {latency_seconds:.2f}s", "detail"))
    
    def session_metrics(self, session_id: int, visible_tokens: Dict[str, int], agent_stats: Dict[str, Dict]):
        """输出 session 级性能指标（线程安全）"""
        with self._output_lock:
            divider = "─" * 50
            print(self._colorize(f"\n  {divider}", "divider"))
            print(self._colorize(f"  Session {session_id} Metrics", "session"))
            print(self._colorize(f"  {divider}", "divider"))
            
            # 可见 token
            user_tokens = visible_tokens.get("user", 0)
            assistant_tokens = visible_tokens.get("assistant", 0)
            total_visible = visible_tokens.get("total", 0)
            print(self._colorize(f"    Visible tokens: {total_visible:,} (user: {user_tokens:,}, assistant: {assistant_tokens:,})", "detail"))
            
            # Agent token 明细
            if agent_stats:
                total_agent_input = sum(s.get("input", 0) for s in agent_stats.values())
                total_agent_output = sum(s.get("output", 0) for s in agent_stats.values())
                total_agent_cost = sum(s.get("cost", 0.0) for s in agent_stats.values())
                print(self._colorize(f"    Agent tokens:   {total_agent_input + total_agent_output:,} (input: {total_agent_input:,}, output: {total_agent_output:,})", "detail"))
                print(self._colorize(f"    Session cost:   ${total_agent_cost:.4f}", "detail"))
                
                # 按 agent 明细
                for agent_name, stats in sorted(agent_stats.items(), key=lambda x: x[1].get("cost", 0), reverse=True):
                    agent_in = stats.get("input", 0)
                    agent_out = stats.get("output", 0)
                    agent_cost = stats.get("cost", 0.0)
                    if agent_in + agent_out > 0:
                        print(self._colorize(f"      {agent_name:<18} in={agent_in:>8,}  out={agent_out:>8,}  ${agent_cost:.4f}", "detail"))
            
            print(self._colorize(f"  {divider}", "divider"))
    
    def conversation_metrics(self, total_time: float, total_input_tokens: int,
                             total_output_tokens: int, total_cost_usd: float):
        """输出 conversation 级性能汇总（线程安全）"""
        with self._output_lock:
            # 格式化时间
            minutes = int(total_time // 60)
            seconds = total_time % 60
            if minutes > 0:
                time_str = f"{total_time:.1f}s ({minutes}m {seconds:.0f}s)"
            else:
                time_str = f"{total_time:.1f}s"
            
            # 分开计算输入/输出花费（gemini-3-flash: input $0.5/1M, output $3.0/1M）
            input_cost = (total_input_tokens / 1_000_000) * 0.5
            output_cost = (total_output_tokens / 1_000_000) * 3.0
            
            divider = "═" * 50
            print(self._colorize(f"\n{divider}", "divider"))
            print(self._colorize(f"  Performance Summary", "session"))
            print(self._colorize(divider, "divider"))
            print(self._colorize(f"  Total time:     {time_str}", "detail"))
            print(self._colorize(f"  Input tokens:   {total_input_tokens:,}", "detail"))
            print(self._colorize(f"  Output tokens:  {total_output_tokens:,}", "detail"))
            print(self._colorize(f"  Total cost:     ${total_cost_usd:.4f} (input: ${input_cost:.4f}, output: ${output_cost:.4f})", "detail"))
            print(self._colorize(divider, "divider"))
    
    def scoring_summary(self, report):
        """输出正式评分报告摘要（线程安全）"""
        with self._output_lock:
            divider = "═" * 60
            print(self._colorize(f"\n{divider}", "divider"))
            print(self._colorize("  MileTalk Scoring Report", "session"))
            print(self._colorize(divider, "divider"))

            print(self._colorize(f"  Total cases: {report.total_cases}", "detail"))

            # C1-C7 能力分数
            cap_scores = report.capability_scores or {}
            from miletalk.evaluation.scoring import ALL_CAPABILITIES, CAPABILITY_NAMES
            for cap in ALL_CAPABILITIES:
                cr = cap_scores.get(cap)
                name = CAPABILITY_NAMES.get(cap, "")
                if cr:
                    bar = "█" * int(cr.score * 20) + "░" * (20 - int(cr.score * 20))
                    print(self._colorize(
                        f"  {cap} {name:<10} {bar} {cr.score:.2f}  ({cr.case_count} cases)",
                        "assistant" if cr.score >= 0.7 else ("warning" if cr.score >= 0.4 else "error"),
                    ))
                else:
                    print(self._colorize(f"  {cap} {name:<10} {'·' * 20} N/A   (0 cases)", "detail"))

            # Overall Score
            print(self._colorize(f"\n  {'─' * 40}", "divider"))
            if report.coverage_complete and report.overall_score is not None:
                print(self._colorize(
                    f"  Overall Score: {report.overall_score:.4f}",
                    "assistant" if report.overall_score >= 0.7 else "error",
                ))
            else:
                missing = ", ".join(report.missing_capabilities) if report.missing_capabilities else "none"
                print(self._colorize(f"  Overall Score: N/A (missing: {missing})", "warning"))

            # 维度分解
            if report.dimension_breakdown:
                print(self._colorize(f"\n  Dimension Breakdown:", "turn"))
                for dim, val in report.dimension_breakdown.items():
                    val_str = f"{val:.4f}" if val is not None else "N/A"
                    print(self._colorize(f"    {dim}: {val_str}", "detail"))

            print(self._colorize(divider, "divider"))

    def finalize(self):
        """完成所有输出 - 控制台不需要额外操作"""
        pass

