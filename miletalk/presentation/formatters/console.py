"""
Console Output Formatter - 控制台输出格式化器

提供彩色的控制台输出，特别高亮显示"我的思考"部分
"""

from .base import OutputFormatter
from miletalk.core.models import Turn, UserProfile


class ConsoleOutputFormatter(OutputFormatter):
    """控制台输出格式化器
    
    特性：
    - 彩色输出，不同角色使用不同颜色
    - 特别高亮"我的思考"部分（洋红色）
    - 清晰的会话和轮次分隔
    - 显示标记和工具调用信息
    """
    
    # ANSI 颜色代码
    RESET = "\033[0m"
    COLORS = {
        "user": "\033[96m",        # 青色 - 用户
        "assistant": "\033[92m",   # 绿色 - 助手
        "session": "\033[95m",     # 紫色 - 会话标题
        "turn": "\033[94m",        # 蓝色 - 轮次标记
        "detail": "\033[90m",      # 灰色 - 详细信息
        "tool": "\033[93m",        # 黄色 - 工具调用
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
        """显示用户档案"""
        divider = "═" * 70
        print(self._colorize(f"\n{divider}", "divider"))
        print(self._colorize("  👤 用户档案", "session"))
        print(self._colorize(divider, "divider"))
        
        # 基本信息
        print(self._colorize(f"  姓名: {user_profile.name} | 性别: {user_profile.gender}", "user"))
        if user_profile.age:
            print(self._colorize(f"  年龄: {user_profile.age}岁", "detail"))
        
        # 地址信息
        print(self._colorize(f"  🏠 家庭住址: {user_profile.home_address}", "user"))
        if user_profile.work_address:
            print(self._colorize(f"  💼 工作地址: {user_profile.work_address}", "detail"))
        
        # 常去地点
        if user_profile.frequent_places:
            print(self._colorize(f"  📍 常去地点:", "detail"))
            for place in user_profile.frequent_places:
                print(self._colorize(f"    • {place.get('name', '未知')}: {place.get('address', '未知')}", "detail"))
        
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
            for key, value in user_profile.metadata.items():
                print(self._colorize(f"  • {key}: {value}", "detail"))
        
        print(self._colorize(divider, "divider"))
    
    def session_start(self, session_id: int, total_sessions: int, scenario_name: str, 
                      start_time=None, end_time=None, memory_topic_time=None):
        """会话开始 - 打印会话头部"""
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
    
    def turn_output(self, turn: Turn, turn_id: int):
        """输出单个对话轮次"""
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
        
        # 打印工具调用
        if turn.tool_call:
            tool_info = f"🔧 工具: {turn.tool_call.name}"
            print(self._colorize(f"    {tool_info}", "tool"))
        
        # 打印标记
        if flags:
            flags_text = f"    [{' | '.join(flags)}]"
            print(self._colorize(flags_text, "flag"))
    
    def session_end(self):
        """会话结束"""
        print(self._colorize("\n  ✓ 会话结束", "detail"))
    
    def conversation_complete(self, total_sessions: int):
        """对话完成 - 打印总结"""
        print(self._colorize("\n" + "═" * 70, "divider"))
        print(self._colorize(f"  ✓ 对话生成完成！共 {total_sessions} 个会话", "session"))
        print(self._colorize("═" * 70 + "\n", "divider"))
    
    def memory_operation(self, operation_type: str, details: dict):
        """输出记忆操作
        
        Args:
            operation_type: 操作类型 ('add', 'update', 'delete', 'noop', 'error')
            details: 操作详情字典
        """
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
    
    def finalize(self):
        """完成所有输出 - 控制台不需要额外操作"""
        pass

