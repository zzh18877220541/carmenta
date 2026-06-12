"""
Memory Management Tools
处理记忆的存储、检索、更新和删除操作
"""

import json
import re
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime

from miletalk.core.models import Memory
from miletalk.core.time_utils import normalize_memory_time


class MemoryTools:
    """记忆管理工具类"""
    
    def __init__(self, memory_file_path: Optional[str] = None):
        """
        初始化记忆工具
        
        参数:
            memory_file_path: 记忆文件路径，默认为 data/runtime/memories.json
        """
        if memory_file_path is None:
            from miletalk.configs import MEMORY_FILE
            self.memory_file = Path(MEMORY_FILE)
        else:
            self.memory_file = Path(memory_file_path)
        
        # 确保目录存在
        self.memory_file.parent.mkdir(parents=True, exist_ok=True)
        
        # 内存缓存
        self._memories: Dict[str, Memory] = {}
        self._loaded = False
        
        # 加载现有记忆
        self.load_memories()
    
    def load_memories(self) -> Dict[str, Memory]:
        """从JSON文件加载记忆"""
        try:
            if self.memory_file.exists():
                with open(self.memory_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self._memories = {}
                    for mem_data in data.get('memories', []):
                        # 转换时间字段
                        if 'created_at' in mem_data:
                            mem_data['created_at'] = datetime.fromisoformat(mem_data['created_at'])
                        if 'updated_at' in mem_data:
                            mem_data['updated_at'] = datetime.fromisoformat(mem_data['updated_at'])
                        if 'invalid_at' in mem_data and mem_data['invalid_at']:
                            mem_data['invalid_at'] = datetime.fromisoformat(mem_data['invalid_at'])
                        
                        memory = Memory(**mem_data)
                        self._memories[memory.id] = memory
            else:
                # 创建空文件
                self.save_memories()
            
            self._loaded = True
            return self._memories
            
        except Exception as e:
            self._memories = {}
            self._loaded = True
            return self._memories
    
    def save_memories(self) -> None:
        """保存记忆到JSON文件"""
        try:
            memories_list = []
            for memory in self._memories.values():
                mem_dict = memory.model_dump()
                # 转换时间为ISO格式字符串（处理 None 的情况）
                if mem_dict.get('created_at'):
                    mem_dict['created_at'] = mem_dict['created_at'].isoformat()
                else:
                    mem_dict['created_at'] = datetime.now().isoformat()
                    
                if mem_dict.get('updated_at'):
                    mem_dict['updated_at'] = mem_dict['updated_at'].isoformat()
                else:
                    mem_dict['updated_at'] = datetime.now().isoformat()
                    
                if mem_dict.get('invalid_at'):
                    mem_dict['invalid_at'] = mem_dict['invalid_at'].isoformat()
                memories_list.append(mem_dict)
            
            data = {'memories': memories_list}
            
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
        except Exception as e:
            print(f"⚠️  [记忆管理] 保存记忆失败: {e}")
            raise
    
    def add_memory(
        self, 
        content: str, 
        retention_type: str, 
        reason: str = "",
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
        invalid_at: Optional[datetime] = None,
        reference_date: Optional[datetime] = None
    ) -> Memory:
        """
        添加新记忆
        
        参数:
            content: 记忆内容
            retention_type: 记忆类型 (episodic/semantic)
            reason: 添加原因（可选）
            created_at: 创建时间（可选）
            updated_at: 更新时间（可选）
            invalid_at: 失效时间（可选，主要用于episodic记忆）
            reference_date: 参考日期，用于规范化相对时间表达（可选，默认使用 created_at 或当前时间）
        
        返回:
            新创建的Memory对象
        """
        if not self._loaded:
            self.load_memories()
        
        # 规范化记忆内容中的相对时间表达
        ref_date = reference_date or created_at or datetime.now()
        normalized_content, modified, replacements = normalize_memory_time(content, ref_date)
        
        if modified:
            print(f"🕐 [time normalization] detected relative-time expressions, converted:")
            for r in replacements:
                print(f"    [{r['original']}] → [{r['replaced']}]")

        memory = Memory(
            content=normalized_content,
            retention_type=retention_type,  # type: ignore
            created_at=created_at,
            updated_at=updated_at,
            invalid_at=invalid_at,
            metadata={'reason': reason, 'time_normalized': modified} if reason else {'time_normalized': modified}
        )
        
        self._memories[memory.id] = memory
        self.save_memories()
        
        return memory
    
    def update_memory(
        self, 
        memory_id: str, 
        content: str, 
        retention_type: str, 
        reason: str = "",
        updated_at: Optional[datetime] = None,
        reference_date: Optional[datetime] = None
    ) -> Optional[Memory]:
        """
        更新现有记忆
        
        参数:
            memory_id: 记忆ID
            content: 新的记忆内容
            retention_type: 记忆类型
            reason: 更新原因（可选）
            updated_at: 更新时间（可选）
            reference_date: 参考日期，用于规范化相对时间表达（可选，默认使用 updated_at 或当前时间）
        
        返回:
            更新后的Memory对象，如果记忆不存在则返回None
        """
        if not self._loaded:
            self.load_memories()
        
        if memory_id not in self._memories:
            return None
        
        # 规范化记忆内容中的相对时间表达
        ref_date = reference_date or updated_at or datetime.now()
        normalized_content, modified, replacements = normalize_memory_time(content, ref_date)
        
        if modified:
            print(f"🕐 [time normalization] detected relative-time expressions, converted:")
            for r in replacements:
                print(f"    [{r['original']}] → [{r['replaced']}]")

        memory = self._memories[memory_id]
        memory.content = normalized_content
        memory.retention_type = retention_type  # type: ignore
        memory.updated_at = updated_at
        if reason:
            memory.metadata['reason'] = reason
        memory.metadata['time_normalized'] = modified
        
        self.save_memories()
        
        return memory
    
    def delete_memory(self, memory_id: str, reason: str = "") -> bool:
        """
        删除记忆
        
        参数:
            memory_id: 记忆ID
            reason: 删除原因（可选）
        
        返回:
            是否成功删除
        """
        if not self._loaded:
            self.load_memories()
        
        if memory_id in self._memories:
            del self._memories[memory_id]
            self.save_memories()
            return True
        else:
            return False
    
    def clear_all_memories(self) -> int:
        """
        清空所有记忆
        
        返回:
            删除的记忆数量
        """
        if not self._loaded:
            self.load_memories()
        
        count = len(self._memories)
        self._memories.clear()
        self.save_memories()
        return count
    
    def clear_expired_memories(self, current_time: datetime) -> Tuple[int, List[Dict[str, Any]]]:
        """
        清除在当天过期的记忆
        
        根据 invalid_at 字段判断记忆是否过期：
        - 如果 invalid_at 的日期 <= current_time 的日期，则视为过期
        
        参数:
            current_time: 当前时间（通常是 session 结束时的时间）
        
        返回:
            (删除的记忆数量, 删除的记忆详情列表)
        """
        if not self._loaded:
            self.load_memories()
        
        # 只比较日期部分
        current_date = current_time.date()
        
        expired_memories = []
        memories_to_delete = []
        
        for memory_id, memory in self._memories.items():
            if memory.invalid_at is not None and memory.invalid_at.date() <= current_date:
                memories_to_delete.append(memory_id)
                expired_memories.append({
                    'memory_id': memory_id,
                    'content': memory.content,
                    'invalid_at': memory.invalid_at.date().isoformat() if memory.invalid_at else None,
                    'retention_type': memory.retention_type
                })
        
        # 删除过期记忆
        for memory_id in memories_to_delete:
            del self._memories[memory_id]
        
        # 保存更新
        if memories_to_delete:
            self.save_memories()
        
        return len(memories_to_delete), expired_memories
    
    def get_memories_str(self) -> str:
        """
        获取记忆的字符串表示，供ManagerAgent使用
        
        返回:
            格式化的记忆字符串
        """
        if not self._loaded:
            self.load_memories()
        
        memories = list(self._memories.values())
        
        if not memories:
            return "[]"
        
        memory_strs = []
        for mem in memories:
            memory_str = (
                f'memory_id="{mem.id}", '
                f'content="{mem.content}", '
                f'retention_type="{mem.retention_type}"'
            )
            memory_strs.append(memory_str)
        
        return '\n'.join(memory_strs)
    
    def _parse_date_field(self, value: Any) -> Optional[datetime]:
        """
        解析日期字段，将字符串转换为 datetime 对象
        
        参数:
            value: 日期值，可能是 str, datetime, 或 None
        
        返回:
            datetime 对象或 None
        """
        if value is None or value == 'null' or value == 'None':
            return None
        if isinstance(value, datetime):
            return value
        if isinstance(value, str):
            try:
                # 尝试多种日期格式
                for fmt in ['%Y-%m-%d', '%Y-%m-%d %H:%M:%S', '%Y/%m/%d']:
                    try:
                        return datetime.strptime(value, fmt)
                    except ValueError:
                        continue
                # 尝试 ISO 格式
                return datetime.fromisoformat(value)
            except (ValueError, TypeError):
                return None
        return None
    
    def execute_operations(self, operations: str, reference_date: Optional[datetime] = None) -> Tuple[int, int, List[Dict[str, Any]]]:
        """
        批量执行记忆操作
        
        参数:
            operations: ManagerAgent的输出字符串或解析后的操作列表
            reference_date: 参考日期，用于规范化相对时间表达（可选，默认使用当前时间）
        
        返回:
            (成功数量, 失败数量, 操作详情列表)
        """
        if isinstance(operations, str):
            ops_list = self.parse_manager_output(operations)
        else:
            ops_list = operations
        
        ref_date = reference_date or datetime.now()
        
        success_count = 0
        failure_count = 0
        operation_details = []
        
        for op in ops_list:
            try:
                if op['type'] == 'add':
                    memory = self.add_memory(
                        content=op['content'],
                        retention_type=op['retention_type'],
                        reason=op.get('reason', ''),
                        created_at=self._parse_date_field(op.get('created_at')),
                        updated_at=self._parse_date_field(op.get('updated_at')),
                        invalid_at=self._parse_date_field(op.get('invalid_at')),
                        reference_date=ref_date
                    )
                    success_count += 1
                    operation_details.append({
                        'action': 'add',
                        'memory_id': memory.id,
                        'content': memory.content,  # 使用规范化后的内容
                        'retention_type': op['retention_type'],
                        'reason': op.get('reason', ''),
                        'success': True
                    })
                
                elif op['type'] == 'update':
                    result = self.update_memory(
                        memory_id=op['memory_id'],
                        content=op['content'],
                        retention_type=op['retention_type'],
                        reason=op.get('reason', ''),
                        updated_at=self._parse_date_field(op.get('updated_at')),
                        reference_date=ref_date
                    )
                    if result:
                        success_count += 1
                        operation_details.append({
                            'action': 'update',
                            'memory_id': op['memory_id'],
                            'content': op['content'],
                            'reason': op.get('reason', ''),
                            'success': True
                        })
                    else:
                        failure_count += 1
                        operation_details.append({
                            'action': 'update',
                            'memory_id': op['memory_id'],
                            'reason': '记忆不存在',
                            'success': False
                        })
                
                elif op['type'] == 'delete':
                    result = self.delete_memory(
                        memory_id=op['memory_id'],
                        reason=op.get('reason', '')
                    )
                    if result:
                        success_count += 1
                        operation_details.append({
                            'action': 'delete',
                            'memory_id': op['memory_id'],
                            'reason': op.get('reason', ''),
                            'success': True
                        })
                    else:
                        failure_count += 1
                        operation_details.append({
                            'action': 'delete',
                            'memory_id': op['memory_id'],
                            'reason': '记忆不存在',
                            'success': False
                        })
                
                elif op['type'] == 'noop':
                    operation_details.append({
                        'action': 'noop',
                        'reason': op.get('reason', ''),
                        'success': True
                    })
                
            except Exception as e:
                failure_count += 1
                operation_details.append({
                    'action': op.get('type', 'unknown'),
                    'error': str(e),
                    'success': False
                })
        
        return success_count, failure_count, operation_details

    
    def _parse_datetime(self, date_str: Optional[str]) -> Optional[datetime]:
        """
        解析日期时间字符串
        
        参数:
            date_str: 日期字符串，格式为 "YYYY-MM-DD" 或 "YYYY-MM-DD HH:MM" 或 None
        
        返回:
            datetime对象或None
        """
        if not date_str or date_str == "None":
            return None
        
        try:
            # 尝试解析 "YYYY-MM-DD HH:MM" 格式
            if ' ' in date_str:
                return datetime.strptime(date_str, "%Y-%m-%d %H:%M")
            # 尝试解析 "YYYY-MM-DD" 格式
            else:
                return datetime.strptime(date_str, "%Y-%m-%d")
        except Exception as e:
            return None
    
    def _escape_inner_quotes(self, output: str) -> str:
        """
        预处理：将字段值内部的双引号替换为单引号
        
        例如：reason="用户提到"我在家""  →  reason="用户提到'我在家'"
        
        原理：找到 =" 开头的字段值，把其中的内嵌双引号替换成单引号
        """
        result = []
        i = 0
        while i < len(output):
            # 检查是否是字段开始模式：字段名="
            if i + 1 < len(output) and output[i] == '=' and output[i + 1] == '"':
                result.append('="')
                i += 2
                # 现在在字段值内部，收集直到找到真正的结束引号
                # 结束引号的标志：" 后面紧跟 , 或 ) 或空白+, 或空白+)
                field_content = []
                while i < len(output):
                    if output[i] == '"':
                        # 检查这是否是真正的结束引号
                        rest = output[i+1:].lstrip()
                        if rest.startswith(',') or rest.startswith(')') or not rest:
                            # 是结束引号
                            break
                        else:
                            # 是内嵌引号，替换成单引号
                            field_content.append("'")
                            i += 1
                    else:
                        field_content.append(output[i])
                        i += 1
                result.append(''.join(field_content))
                if i < len(output):
                    result.append(output[i])  # 添加结束引号
                    i += 1
            else:
                result.append(output[i])
                i += 1
        return ''.join(result)
    
    def parse_manager_output(self, output: str) -> List[Dict[str, Any]]:
        """
        解析ManagerAgent的输出指令
        
        参数:
            output: ManagerAgent的输出字符串
        
        返回:
            操作列表，每个操作是一个字典
        """
        operations = []
        
        # 先将整个输出合并为单行（处理跨行的情况）
        # 移除多余的空白和换行
        normalized_output = ' '.join(output.strip().split())
        
        # 预处理：将字段值内部的双引号替换为单引号
        normalized_output = self._escape_inner_quotes(normalized_output)
        
        # 使用更灵活的正则表达式来提取操作
        # 支持跨行和各种格式变体
        
        # 1. 解析 AddMemory
        # 支持 create_at 和 created_at 两种格式
        add_pattern = r'AddMemory\s*\(\s*content\s*=\s*"([^"]*)"\s*,\s*retention_type\s*=\s*"([^"]*)"\s*,\s*reason\s*=\s*"([^"]*)"(?:\s*,\s*(?:create_at|created_at)\s*=\s*"?([^",\)]*)"?)?(?:\s*,\s*update_at\s*=\s*"?([^",\)]*)"?)?(?:\s*,\s*invalid_at\s*=\s*"?([^",\)]*)"?)?\s*\)'
        
        for match in re.finditer(add_pattern, normalized_output, re.IGNORECASE):
            try:
                operations.append({
                    'type': 'add',
                    'content': match.group(1),
                    'retention_type': match.group(2),
                    'reason': match.group(3),
                    'created_at': self._parse_datetime(match.group(4)) if match.group(4) and match.group(4) != 'None' else None,
                    'updated_at': self._parse_datetime(match.group(5)) if match.group(5) and match.group(5) != 'None' else None,
                    'invalid_at': self._parse_datetime(match.group(6)) if match.group(6) and match.group(6) != 'None' else None
                })
            except Exception as e:
                print(f"⚠️  [记忆解析] AddMemory 解析失败: {e}")
        
        # 2. 解析 UpdateMemory
        update_pattern = r'UpdateMemory\s*\(\s*memory_id\s*=\s*"([^"]*)"\s*,\s*content\s*=\s*"([^"]*)"\s*,\s*retention_type\s*=\s*"([^"]*)"\s*,\s*reason\s*=\s*"([^"]*)"(?:\s*,\s*update_at\s*=\s*"?([^",\)]*)"?)?\s*\)'
        
        for match in re.finditer(update_pattern, normalized_output, re.IGNORECASE):
            try:
                operations.append({
                    'type': 'update',
                    'memory_id': match.group(1),
                    'content': match.group(2),
                    'retention_type': match.group(3),
                    'reason': match.group(4),
                    'updated_at': self._parse_datetime(match.group(5)) if match.group(5) and match.group(5) != 'None' else None
                })
            except Exception as e:
                print(f"⚠️  [记忆解析] UpdateMemory 解析失败: {e}")
        
        # 3. 解析 DeleteMemory
        delete_pattern = r'DeleteMemory\s*\(\s*memory_id\s*=\s*"([^"]*)"\s*,\s*reason\s*=\s*"([^"]*)"\s*\)'
        
        for match in re.finditer(delete_pattern, normalized_output, re.IGNORECASE):
            try:
                operations.append({
                    'type': 'delete',
                    'memory_id': match.group(1),
                    'reason': match.group(2)
                })
            except Exception as e:
                print(f"⚠️  [记忆解析] DeleteMemory 解析失败: {e}")
        
        # 4. 解析 NoOp
        noop_pattern = r'NoOp\s*\(\s*reason\s*=\s*"([^"]*)"\s*\)'
        
        for match in re.finditer(noop_pattern, normalized_output, re.IGNORECASE):
            try:
                operations.append({
                    'type': 'noop',
                    'reason': match.group(1)
                })
            except Exception as e:
                print(f"⚠️  [记忆解析] NoOp 解析失败: {e}")
        
        # 如果没有解析到任何操作，输出调试信息
        if not operations:
            print(f"⚠️  [记忆解析] 未能解析任何操作，原始输出前200字符: {output[:200]}...")
        
        return operations
