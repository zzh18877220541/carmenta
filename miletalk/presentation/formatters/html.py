"""
HTML Output Formatter - HTML文件输出格式化器

生成美观的HTML文件，方便保存和查看对话记录
"""

from datetime import datetime
from pathlib import Path
from .base import OutputFormatter
from miletalk.core.models import Turn, UserProfile


class HTMLOutputFormatter(OutputFormatter):
    """HTML文件输出格式化器
    
    特性：
    - 生成美观的响应式HTML页面
    - 使用渐变色和现代UI设计
    - 特别高亮"我的思考"部分
    - JSON代码块语法高亮
    - 自动保存到指定目录
    """
    
    def __init__(self, output_dir: Path):
        """初始化HTML输出格式化器
        
        Args:
            output_dir: HTML文件输出目录
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # 生成带时间戳的文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.html_file = self.output_dir / f"conversation_{timestamp}.html"
        
        # HTML内容缓冲区
        self.html_content = []
        
        # 初始化HTML文档
        self._init_html()
    
    def _init_html(self):
        """初始化HTML文档头部和样式"""
        self.html_content.append("""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>车机对话记录</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Microsoft YaHei', 'PingFang SC', 'Helvetica Neue', Arial, sans-serif;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f7fa;
            line-height: 1.6;
            color: #333;
        }
        
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 12px;
            margin-bottom: 30px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        }
        
        .header h1 {
            margin: 0 0 10px 0;
            font-size: 32px;
            font-weight: 600;
        }
        
        .header p {
            margin: 0;
            opacity: 0.9;
            font-size: 14px;
        }
        
        .session {
            background: white;
            border-radius: 12px;
            padding: 0;
            margin-bottom: 30px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
            overflow: hidden;
        }
        
        .session-header {
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            color: white;
            padding: 20px 25px;
            font-size: 20px;
            font-weight: 600;
        }
        
        .session-time-info {
            background-color: #f8f9fa;
            padding: 15px 25px;
            border-bottom: 2px solid #e9ecef;
            display: flex;
            gap: 20px;
            flex-wrap: wrap;
        }
        
        .time-item {
            color: #495057;
            font-size: 14px;
            display: flex;
            align-items: center;
            gap: 5px;
        }
        
        .session-body {
            padding: 25px;
        }
        
        .turn {
            margin: 20px 0;
            padding: 20px;
            border-radius: 10px;
            border-left: 4px solid;
            transition: transform 0.2s, box-shadow 0.2s;
        }
        
        .turn:hover {
            transform: translateX(5px);
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        }
        
        .turn.user {
            background-color: #e3f2fd;
            border-left-color: #2196f3;
        }
        
        .turn.assistant {
            background-color: #e8f5e9;
            border-left-color: #4caf50;
        }
        
        .turn-header {
            font-weight: 600;
            margin-bottom: 12px;
            display: flex;
            align-items: center;
            gap: 10px;
            font-size: 16px;
        }
        
        .turn-header .icon {
            font-size: 22px;
        }
        
        .turn-content {
            margin-left: 32px;
            white-space: pre-wrap;
            word-wrap: break-word;
            line-height: 1.8;
        }
        
        /* 思考部分高亮样式 */
        .thinking {
            background: linear-gradient(135deg, #fff3e0 0%, #ffe0b2 100%);
            border-left: 4px solid #ff9800;
            padding: 15px;
            margin: 15px 0;
            border-radius: 8px;
            box-shadow: 0 2px 6px rgba(255, 152, 0, 0.15);
        }
        
        .thinking-title {
            font-weight: 700;
            color: #e65100;
            margin-bottom: 10px;
            font-size: 15px;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        
        .thinking-content {
            color: #5d4037;
            line-height: 1.8;
            padding-left: 10px;
        }
        
        /* 阶段信息样式 */
        .stage-info {
            background-color: #e1f5fe;
            border-left: 3px solid #0288d1;
            padding: 8px 12px;
            margin: 5px 0;
            border-radius: 5px;
            color: #01579b;
        }
        
        /* 理由说明样式 */
        .reason-info {
            background-color: #fff9c4;
            border-left: 3px solid #fbc02d;
            padding: 8px 12px;
            margin: 5px 0;
            border-radius: 5px;
            color: #f57f17;
        }
        
        /* 说话内容样式 */
        .speech-content {
            background-color: #f5f5f5;
            border-left: 3px solid #9e9e9e;
            padding: 12px 15px;
            margin: 10px 0;
            border-radius: 5px;
            color: #212121;
            font-size: 16px;
            font-weight: 500;
        }
        
        .section-title {
            font-weight: 600;
            margin-top: 10px;
            margin-bottom: 5px;
            color: #424242;
        }
        
        /* JSON代码块样式 */
        .json-block {
            background-color: #263238;
            color: #aed581;
            padding: 18px;
            border-radius: 8px;
            overflow-x: auto;
            margin: 15px 0;
            font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
            font-size: 14px;
            line-height: 1.6;
            box-shadow: 0 2px 8px rgba(0,0,0,0.2);
        }
        
        .flags {
            margin-top: 12px;
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
        }
        
        .flag {
            background-color: #fff3cd;
            color: #856404;
            padding: 5px 14px;
            border-radius: 20px;
            font-size: 13px;
            border: 1px solid #ffeaa7;
            font-weight: 500;
        }
        
        .tool-call {
            background-color: #fff9c4;
            color: #f57f17;
            padding: 10px 15px;
            border-radius: 8px;
            margin-top: 12px;
            display: inline-block;
            font-weight: 500;
            border: 1px solid #fff59d;
        }
        
        .session-end {
            text-align: center;
            color: #666;
            font-style: italic;
            margin-top: 25px;
            padding: 15px;
            background-color: #f5f5f5;
            border-radius: 8px;
            font-size: 14px;
        }
        
        .footer {
            text-align: center;
            margin-top: 40px;
            padding: 25px;
            background: white;
            border-radius: 12px;
            color: #666;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        }
        
        .footer h3 {
            color: #4caf50;
            margin-bottom: 10px;
        }
        
        .footer p {
            margin: 5px 0;
        }
        
        /* 记忆管理样式 */
        .memory-section {
            background: linear-gradient(135deg, #f3e5f5 0%, #e1bee7 100%);
            border-left: 4px solid #9c27b0;
            padding: 15px;
            margin: 15px 0;
            border-radius: 8px;
            box-shadow: 0 2px 6px rgba(156, 39, 176, 0.15);
        }
        
        .memory-header {
            font-weight: 700;
            color: #6a1b9a;
            margin-bottom: 10px;
            font-size: 15px;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        
        .memory-detail {
            color: #4a148c;
            font-size: 13px;
            padding: 3px 0;
            padding-left: 10px;
        }
        
        .memory-output {
            background-color: #f5f5f5;
            border-radius: 5px;
            padding: 10px;
            margin: 10px 0;
        }
        
        .memory-output-line {
            font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
            font-size: 12px;
            color: #424242;
            padding: 2px 0;
        }
        
        .memory-result {
            font-weight: 600;
            color: #7b1fa2;
            margin: 10px 0;
        }
        
        .memory-operation {
            padding: 8px 12px;
            margin: 5px 0;
            border-radius: 5px;
            border-left: 3px solid;
        }
        
        .memory-add {
            background-color: #e8f5e9;
            border-left-color: #4caf50;
            color: #2e7d32;
        }
        
        .memory-update {
            background-color: #fff3e0;
            border-left-color: #ff9800;
            color: #e65100;
        }
        
        .memory-delete {
            background-color: #ffebee;
            border-left-color: #f44336;
            color: #c62828;
        }
        
        .memory-noop {
            background-color: #f5f5f5;
            border-left-color: #9e9e9e;
            color: #616161;
        }
        
        .memory-unknown {
            background-color: #fff9c4;
            border-left-color: #fbc02d;
            color: #f57f17;
        }
        
        .memory-empty {
            background-color: #f5f5f5;
            border-left-color: #bdbdbd;
            color: #757575;
            font-style: italic;
        }
        
        .memory-reason {
            font-size: 12px;
            color: #666;
            padding-left: 10px;
            margin-top: 5px;
        }
        
        .memory-error {
            background-color: #ffebee;
            color: #c62828;
            padding: 10px;
            border-radius: 5px;
            border-left: 3px solid #f44336;
            margin: 5px 0;
        }
        
        /* 用户档案样式 */
        .user-profile {
            background: linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%);
            border-radius: 12px;
            padding: 25px;
            margin: 20px 0;
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
            border-left: 5px solid #2196f3;
        }
        
        .user-profile-header {
            font-size: 22px;
            font-weight: 700;
            color: #1565c0;
            margin-bottom: 20px;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .user-profile-section {
            margin: 15px 0;
        }
        
        .user-profile-section-title {
            font-weight: 600;
            color: #1976d2;
            margin-bottom: 8px;
            font-size: 16px;
        }
        
        .user-profile-item {
            padding: 8px 0;
            color: #424242;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        
        .user-profile-item strong {
            color: #1565c0;
            min-width: 100px;
        }
        
        .user-profile-places {
            list-style: none;
            padding-left: 20px;
        }
        
        .user-profile-places li {
            padding: 5px 0;
            color: #546e7a;
        }
        
        /* 响应式设计 */
        @media (max-width: 768px) {
            body {
                padding: 10px;
            }
            
            .header h1 {
                font-size: 24px;
            }
            
            .turn-content {
                margin-left: 0;
            }
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>🎭 车机对话生成记录</h1>
        <p>生成时间: """ + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + """</p>
    </div>
""")
    
    def user_profile_display(self, user_profile: UserProfile):
        """显示用户档案"""
        self.html_content.append("""
    <div class="user-profile">
        <div class="user-profile-header">👤 用户档案</div>
        
        <div class="user-profile-section">""")
        
        # 基本信息
        self.html_content.append(f"""
            <div class="user-profile-item">
                <strong>姓名:</strong> <span>{self._escape_html(user_profile.name)}</span>
            </div>
            <div class="user-profile-item">
                <strong>性别:</strong> <span>{user_profile.gender}</span>
            </div>""")
        
        if user_profile.age:
            self.html_content.append(f"""
            <div class="user-profile-item">
                <strong>年龄:</strong> <span>{user_profile.age}岁</span>
            </div>""")
        
        self.html_content.append("""
        </div>
        
        <div class="user-profile-section">
            <div class="user-profile-section-title">📍 地址信息</div>""")
        
        # 地址信息
        self.html_content.append(f"""
            <div class="user-profile-item">
                <strong>🏠 家庭住址:</strong> <span>{self._escape_html(user_profile.home_address)}</span>
            </div>""")
        
        if user_profile.work_address:
            self.html_content.append(f"""
            <div class="user-profile-item">
                <strong>💼 工作地址:</strong> <span>{self._escape_html(user_profile.work_address)}</span>
            </div>""")
        
        # 常去地点
        if user_profile.frequent_places:
            self.html_content.append("""
            <div class="user-profile-item">
                <strong>📌 常去地点:</strong>
            </div>
            <ul class="user-profile-places">""")
            for place in user_profile.frequent_places:
                name = self._escape_html(place.get('name', '未知'))
                address = self._escape_html(place.get('address', '未知'))
                self.html_content.append(f"""
                <li>{name}: {address}</li>""")
            self.html_content.append("""
            </ul>""")
        
        self.html_content.append("""
        </div>""")
        
        # 偏好信息
        if user_profile.music_preference or user_profile.driving_style:
            self.html_content.append("""
        <div class="user-profile-section">
            <div class="user-profile-section-title">⭐ 偏好信息</div>""")
            
            if user_profile.music_preference:
                self.html_content.append(f"""
            <div class="user-profile-item">
                <strong>🎵 音乐偏好:</strong> <span>{self._escape_html(user_profile.music_preference)}</span>
            </div>""")
            
            if user_profile.driving_style:
                self.html_content.append(f"""
            <div class="user-profile-item">
                <strong>🚗 驾驶风格:</strong> <span>{self._escape_html(user_profile.driving_style)}</span>
            </div>""")
            
            self.html_content.append("""
        </div>""")
        
        # 车辆信息
        if user_profile.car_model or user_profile.plate_number:
            self.html_content.append("""
        <div class="user-profile-section">
            <div class="user-profile-section-title">🚙 车辆信息</div>""")
            
            if user_profile.car_model:
                self.html_content.append(f"""
            <div class="user-profile-item">
                <strong>车型:</strong> <span>{self._escape_html(user_profile.car_model)}</span>
            </div>""")
            
            if user_profile.plate_number:
                self.html_content.append(f"""
            <div class="user-profile-item">
                <strong>车牌号:</strong> <span>{self._escape_html(user_profile.plate_number)}</span>
            </div>""")
            
            self.html_content.append("""
        </div>""")
        
        # 其他信息
        if user_profile.metadata:
            self.html_content.append("""
        <div class="user-profile-section">
            <div class="user-profile-section-title">ℹ️ 其他信息</div>""")
            for key, value in user_profile.metadata.items():
                escaped_key = self._escape_html(str(key))
                escaped_value = self._escape_html(str(value))
                self.html_content.append(f"""
            <div class="user-profile-item">
                <strong>{escaped_key}:</strong> <span>{escaped_value}</span>
            </div>""")
            self.html_content.append("""
        </div>""")
        
        self.html_content.append("""
    </div>
""")
    
    def session_start(self, session_id: int, total_sessions: int, scenario_name: str,
                      start_time=None, end_time=None, memory_topic_time=None):
        """会话开始 - 添加会话头部"""
        self.html_content.append(f"""
    <div class="session">
        <div class="session-header">
            📋 会话 {session_id}/{total_sessions} - {scenario_name}
        </div>""")
        
        # 添加时间信息
        if start_time or end_time or memory_topic_time:
            self.html_content.append("""
        <div class="session-time-info">""")
            
            if start_time:
                time_str = start_time.strftime("%Y-%m-%d %H:%M:%S") if hasattr(start_time, 'strftime') else str(start_time)
                self.html_content.append(f"""
            <div class="time-item">⏰ 开始时间: {time_str}</div>""")
            
            if end_time:
                time_str = end_time.strftime("%Y-%m-%d %H:%M:%S") if hasattr(end_time, 'strftime') else str(end_time)
                self.html_content.append(f"""
            <div class="time-item">⏰ 结束时间: {time_str}</div>""")
            
            if memory_topic_time:
                time_str = memory_topic_time.strftime("%Y-%m-%d %H:%M:%S") if hasattr(memory_topic_time, 'strftime') else str(memory_topic_time)
                self.html_content.append(f"""
            <div class="time-item">🧠 记忆话题时间: {time_str}</div>""")
            
            self.html_content.append("""
        </div>""")
        
        self.html_content.append("""
        <div class="session-body">
""")
    
    def turn_output(self, turn: Turn, turn_id: int):
        """输出单个对话轮次"""
        # 确定说话者信息
        speaker_class = "user" if turn.speaker == "user" else "assistant"
        speaker_icon = "👤" if turn.speaker == "user" else "🤖"
        speaker_label = "用户" if turn.speaker == "user" else "助手"
        
        # 开始轮次div
        self.html_content.append(f"""
            <div class="turn {speaker_class}">
                <div class="turn-header">
                    <span class="icon">{speaker_icon}</span>
                    <span>{speaker_label} - Turn {turn_id}</span>
                </div>
                <div class="turn-content">
""")
        
        # 处理文本内容，识别"我的思考"部分
        if turn.text:
            self._append_text_with_thinking(turn.text)
        
        self.html_content.append("                </div>")
        
        # 添加工具调用和标记
        self._append_flags_and_tools(turn)
        
        # 结束轮次div
        self.html_content.append("            </div>")
    
    def _append_text_with_thinking(self, text: str):
        """处理文本，识别并高亮"我的思考"部分
        
        支持两种格式：
        1. JSON格式（新格式）：包含stage, stage_reason, text等字段
        2. 文本格式（旧格式）：包含"我的思考："标题
        
        Args:
            text: 要处理的文本
        """
        import json
        
        # 尝试解析为JSON（新格式）
        try:
            data = json.loads(text)
            
            if isinstance(data, dict):
                # 显示思考过程
                self.html_content.append("""
                    <div class="thinking">
                        <div class="thinking-title">💭 思考过程</div>
                        <div class="thinking-content">""")
                
                if "stage" in data:
                    self.html_content.append(f"""
                            <div class="stage-info">
                                <strong>当前阶段:</strong> {self._escape_html(str(data['stage']))}
                            </div>""")
                
                if "last_stage" in data:
                    self.html_content.append(f"""
                            <div class="stage-info">
                                <strong>上一阶段:</strong> {self._escape_html(str(data['last_stage']))}
                            </div>""")
                
                if "stage_reason" in data:
                    self.html_content.append(f"""
                            <div class="reason-info">
                                <strong>阶段判断:</strong> {self._escape_html(str(data['stage_reason']))}
                            </div>""")
                
                self.html_content.append("""
                        </div>
                    </div>""")
                
                # 显示说话内容
                if "text" in data:
                    self.html_content.append(f"""
                    <div class="speech-content">
                        <div class="section-title">💬 说话内容</div>
                        {self._escape_html(str(data['text']))}
                    </div>""")
                
                if "text_reason" in data:
                    self.html_content.append(f"""
                    <div class="reason-info">
                        <strong>理由:</strong> {self._escape_html(str(data['text_reason']))}
                    </div>""")
                
                # 显示其他推理
                if "query_reason" in data:
                    self.html_content.append(f"""
                    <div class="reason-info">
                        <strong>🔍 Query判断:</strong> {self._escape_html(str(data['query_reason']))}
                    </div>""")
                
                if "end_reason" in data:
                    self.html_content.append(f"""
                    <div class="reason-info">
                        <strong>✓ End判断:</strong> {self._escape_html(str(data['end_reason']))}
                    </div>""")
                
                return
        except (json.JSONDecodeError, TypeError):
            pass
        
        # 如果不是JSON格式，使用原来的逻辑（兼容旧格式）
        lines = text.split('\n')
        in_thinking = False
        in_json = False
        thinking_buffer = []
        json_buffer = []
        normal_buffer = []
        
        for line in lines:
            stripped = line.strip()
            
            # 检测"我的思考"开始
            if stripped.startswith("我的思考") or stripped.startswith("我的思考："):
                if normal_buffer:
                    self.html_content.append(self._escape_html('\n'.join(normal_buffer)))
                    normal_buffer = []
                
                in_thinking = True
                thinking_buffer = []
                continue
            
            # 检测代码块开始
            if stripped.startswith("```"):
                if in_thinking and thinking_buffer:
                    self.html_content.append("""
                    <div class="thinking">
                        <div class="thinking-title">💭 我的思考</div>
                        <div class="thinking-content">""")
                    self.html_content.append(self._escape_html('\n'.join(thinking_buffer)))
                    self.html_content.append("""</div>
                    </div>""")
                    thinking_buffer = []
                    in_thinking = False
                
                if not in_json and (stripped == "```json" or stripped == "```"):
                    in_json = True
                    json_buffer = []
                elif in_json:
                    if json_buffer:
                        self.html_content.append("""
                    <div class="json-block">""")
                        self.html_content.append(self._escape_html('\n'.join(json_buffer)))
                        self.html_content.append("""</div>""")
                        json_buffer = []
                    in_json = False
                continue
            
            if in_thinking:
                thinking_buffer.append(line)
            elif in_json:
                json_buffer.append(line)
            else:
                normal_buffer.append(line)
        
        # 输出剩余内容
        if thinking_buffer:
            self.html_content.append("""
                    <div class="thinking">
                        <div class="thinking-title">💭 我的思考</div>
                        <div class="thinking-content">""")
            self.html_content.append(self._escape_html('\n'.join(thinking_buffer)))
            self.html_content.append("""</div>
                    </div>""")
        
        if json_buffer:
            self.html_content.append("""
                    <div class="json-block">""")
            self.html_content.append(self._escape_html('\n'.join(json_buffer)))
            self.html_content.append("""</div>""")
        
        if normal_buffer:
            self.html_content.append(self._escape_html('\n'.join(normal_buffer)))
    
    def _escape_html(self, text: str) -> str:
        """转义HTML特殊字符
        
        Args:
            text: 要转义的文本
            
        Returns:
            转义后的文本
        """
        return (text
                .replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
                .replace('"', "&quot;")
                .replace("'", "&#39;"))
    
    def _append_flags_and_tools(self, turn: Turn):
        """添加标记和工具调用信息
        
        Args:
            turn: 对话轮次对象
        """
        # 工具调用
        if turn.tool_call:
            self.html_content.append(f"""
                <div class="tool-call">
                    🔧 工具调用: {self._escape_html(turn.tool_call.name)}
                </div>""")
        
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
        
        # 输出标记
        if flags:
            self.html_content.append("""
                <div class="flags">""")
            for flag in flags:
                self.html_content.append(f"""
                    <span class="flag">{flag}</span>""")
            self.html_content.append("""
                </div>""")
    
    def session_end(self):
        """会话结束"""
        self.html_content.append("""
            <div class="session-end">✓ 会话结束</div>
        </div>
    </div>
""")
    
    def conversation_complete(self, total_sessions: int):
        """对话完成 - 添加页脚"""
        self.html_content.append(f"""
    <div class="footer">
        <h3>✓ 对话生成完成</h3>
        <p>共 {total_sessions} 个会话</p>
    </div>
""")
    
    def memory_operation(self, operation_type: str, details: dict):
        """输出记忆操作到HTML
        
        Args:
            operation_type: 操作类型
            details: 操作详情字典
        """
        if operation_type == 'start':
            # 记忆管理开始
            self.html_content.append("""
                <div class="memory-section">
                    <div class="memory-header">🧠 记忆管理 - 分析对话</div>""")
            if 'user_text' in details:
                user_preview = self._escape_html(details['user_text'][:80])
                if len(details['user_text']) > 80:
                    user_preview += "..."
                self.html_content.append(f"""
                    <div class="memory-detail">用户: {user_preview}</div>""")
            if 'assistant_text' in details:
                assistant_preview = self._escape_html(details['assistant_text'][:80])
                if len(details['assistant_text']) > 80:
                    assistant_preview += "..."
                self.html_content.append(f"""
                    <div class="memory-detail">助手: {assistant_preview}</div>""")
            if 'memory_count' in details:
                self.html_content.append(f"""
                    <div class="memory-detail">当前记忆数: {details['memory_count']}</div>""")
        
        elif operation_type == 'manager_output':
            # 显示管理器输出
            self.html_content.append("""
                    <div class="memory-output">
                        <strong>管理器输出:</strong>""")
            if 'output' in details:
                for line in details['output'].strip().split('\n'):
                    if line.strip():
                        escaped_line = self._escape_html(line.strip())
                        self.html_content.append(f"""
                        <div class="memory-output-line">{escaped_line}</div>""")
            self.html_content.append("""
                    </div>""")
        
        elif operation_type == 'result':
            # 显示执行结果
            success = details.get('success', 0)
            failure = details.get('failure', 0)
            total = details.get('total', 0)
            self.html_content.append(f"""
                    <div class="memory-result">执行结果: {total} 个操作 (成功: {success}, 失败: {failure})</div>""")
        
        elif operation_type == 'add':
            # 添加记忆
            content_preview = self._escape_html(details.get('content', '')[:50])
            if len(details.get('content', '')) > 50:
                content_preview += "..."
            retention_type = details.get('retention_type', '')
            self.html_content.append(f"""
                    <div class="memory-operation memory-add">
                        ✓ 添加记忆: {content_preview} ({retention_type})""")
            if 'reason' in details and details['reason']:
                reason = self._escape_html(details['reason'])
                self.html_content.append(f"""
                        <div class="memory-reason">原因: {reason}</div>""")
            self.html_content.append("""
                    </div>""")
        
        elif operation_type == 'update':
            # 更新记忆
            content_preview = self._escape_html(details.get('content', '')[:50])
            if len(details.get('content', '')) > 50:
                content_preview += "..."
            memory_id = details.get('memory_id', '')
            self.html_content.append(f"""
                    <div class="memory-operation memory-update">
                        ✓ 更新记忆: {memory_id} - {content_preview}""")
            if 'reason' in details and details['reason']:
                reason = self._escape_html(details['reason'])
                self.html_content.append(f"""
                        <div class="memory-reason">原因: {reason}</div>""")
            self.html_content.append("""
                    </div>""")
        
        elif operation_type == 'delete':
            # 删除记忆
            memory_id = details.get('memory_id', '')
            self.html_content.append(f"""
                    <div class="memory-operation memory-delete">
                        ✓ 删除记忆: {memory_id}""")
            if 'reason' in details and details['reason']:
                reason = self._escape_html(details['reason'])
                self.html_content.append(f"""
                        <div class="memory-reason">原因: {reason}</div>""")
            self.html_content.append("""
                    </div>""")
        
        elif operation_type == 'noop':
            # 无操作
            reason = self._escape_html(details.get('reason', ''))
            self.html_content.append(f"""
                    <div class="memory-operation memory-noop">- 无操作: {reason}</div>""")
        
        elif operation_type == 'error':
            # 错误
            error_msg = self._escape_html(details.get('error', ''))
            self.html_content.append(f"""
                    <div class="memory-error">错误: {error_msg}</div>""")
        
        elif operation_type == 'unknown':
            # 未知操作
            action = details.get('action', 'unknown')
            self.html_content.append(f"""
                    <div class="memory-operation memory-unknown">? 未知操作: {action}</div>""")
        
        elif operation_type == 'empty':
            # 没有操作
            self.html_content.append("""
                    <div class="memory-operation memory-empty">- 没有记忆操作</div>""")
        
        elif operation_type == 'end':
            # 记忆部分结束
            self.html_content.append("""
                </div>""")
    
    def _escape_html(self, text: str) -> str:
        """转义HTML特殊字符"""
        return (text.replace('&', '&amp;')
                   .replace('<', '&lt;')
                   .replace('>', '&gt;')
                   .replace('"', '&quot;')
                   .replace("'", '&#39;'))
    
    def finalize(self):
        """完成HTML文档并写入文件"""
        # 添加HTML结束标签
        self.html_content.append("""
</body>
</html>
""")
        
        # 写入文件
        with self.html_file.open('w', encoding='utf-8') as f:
            f.write(''.join(self.html_content))
        
        # 打印保存信息
        print(f"\n📄 HTML输出已保存到: {self.html_file}")

