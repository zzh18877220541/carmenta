"""
Navigation Tools - 导航记录管理工具
处理导航记录的存储、检索和查询操作
"""

import json
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta

from miletalk.core.models import NavigationRecord


class NavigationTools:
    """导航记录管理工具类"""
    
    def __init__(self, navigation_file_path: Optional[str] = None):
        """
        初始化导航工具
        
        参数:
            navigation_file_path: 导航记录文件路径，默认为 data/runtime/navigation.json
        """
        if navigation_file_path is None:
            from miletalk.configs import NAVIGATION_FILE
            self.navigation_file = Path(NAVIGATION_FILE)
        else:
            self.navigation_file = Path(navigation_file_path)
        
        # 确保目录存在
        self.navigation_file.parent.mkdir(parents=True, exist_ok=True)
        
        # 内存缓存
        self._records: Dict[str, NavigationRecord] = {}
        self._loaded = False
        
        # 加载现有记录
        self.load_records()
    
    def load_records(self) -> Dict[str, NavigationRecord]:
        """从JSON文件加载导航记录"""
        try:
            if self.navigation_file.exists():
                with open(self.navigation_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self._records = {}
                    for record_data in data.get('records', []):
                        # 转换时间字段
                        if 'timestamp' in record_data:
                            record_data['timestamp'] = datetime.fromisoformat(record_data['timestamp'])
                        
                        record = NavigationRecord(**record_data)
                        self._records[record.id] = record
            else:
                # 创建空文件
                self.save_records()
            
            self._loaded = True
            return self._records
            
        except Exception as e:
            print(f"⚠️  [导航记录] 加载失败: {e}")
            self._records = {}
            self._loaded = True
            return self._records
    
    def save_records(self) -> None:
        """保存导航记录到JSON文件"""
        try:
            records_list = []
            for record in self._records.values():
                record_dict = record.model_dump()
                # 转换时间为ISO格式字符串
                if record_dict.get('timestamp'):
                    record_dict['timestamp'] = record_dict['timestamp'].isoformat()
                records_list.append(record_dict)
            
            # 按时间排序
            records_list.sort(key=lambda x: x['timestamp'])
            
            data = {'records': records_list}
            
            with open(self.navigation_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
        except Exception as e:
            print(f"⚠️  [导航记录] 保存失败: {e}")
            raise
    
    def add_record(
        self, 
        destination: str, 
        timestamp: datetime,
        metadata: Optional[Dict[str, Any]] = None
    ) -> NavigationRecord:
        """
        添加新的导航记录
        
        参数:
            destination: 模糊地点描述（如"健身房"、"花店"）
            timestamp: 导航行为发生的时间
            metadata: 额外的元数据（如原始POI名称）
        
        返回:
            新创建的 NavigationRecord 对象
        """
        if not self._loaded:
            self.load_records()
        
        record = NavigationRecord(
            destination=destination,
            timestamp=timestamp,
            metadata=metadata or {}
        )
        
        self._records[record.id] = record
        self.save_records()
        
        print(f"🧭 [导航记录] 新增: {destination} @ {timestamp.strftime('%Y-%m-%d %H:%M')}")
        
        return record
    
    def query_by_date_range(
        self, 
        start_date: datetime, 
        end_date: datetime
    ) -> List[NavigationRecord]:
        """
        根据日期范围查询导航记录
        
        参数:
            start_date: 开始日期
            end_date: 结束日期
        
        返回:
            符合条件的导航记录列表
        """
        if not self._loaded:
            self.load_records()
        
        results = []
        for record in self._records.values():
            if start_date <= record.timestamp <= end_date:
                results.append(record)
        
        # 按时间排序
        results.sort(key=lambda x: x.timestamp)
        
        return results
    
    def query_by_date(self, target_date: datetime) -> List[NavigationRecord]:
        """
        查询指定日期的导航记录
        
        参数:
            target_date: 目标日期
        
        返回:
            该日期的导航记录列表
        """
        start = target_date.replace(hour=0, minute=0, second=0, microsecond=0)
        end = target_date.replace(hour=23, minute=59, second=59, microsecond=999999)
        return self.query_by_date_range(start, end)
    
    def query_around_date(
        self, 
        center_date: datetime, 
        days_before: int = 7, 
        days_after: int = 7
    ) -> List[NavigationRecord]:
        """
        查询某日期前后指定天数的导航记录
        
        参数:
            center_date: 中心日期
            days_before: 向前查询的天数
            days_after: 向后查询的天数
        
        返回:
            符合条件的导航记录列表
        """
        start_date = (center_date - timedelta(days=days_before)).replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        end_date = (center_date + timedelta(days=days_after)).replace(
            hour=23, minute=59, second=59, microsecond=999999
        )
        return self.query_by_date_range(start_date, end_date)
    
    def query_by_destination(self, destination_keyword: str) -> List[NavigationRecord]:
        """
        根据目的地关键字模糊查询导航记录
        
        参数:
            destination_keyword: 目的地关键字（模糊匹配）
        
        返回:
            匹配的导航记录列表（按时间倒序）
        """
        if not self._loaded:
            self.load_records()
        
        results = []
        keyword_lower = destination_keyword.lower()
        
        for record in self._records.values():
            # 模糊匹配：目的地包含关键字
            if keyword_lower in record.destination.lower():
                results.append(record)
        
        # 按时间倒序排序（最近的在前）
        results.sort(key=lambda x: x.timestamp, reverse=True)
        
        return results
    
    def get_records_count(self) -> int:
        """获取记录总数"""
        if not self._loaded:
            self.load_records()
        return len(self._records)
    
    def clear_all_records(self) -> int:
        """
        清空所有导航记录
        
        返回:
            删除的记录数量
        """
        if not self._loaded:
            self.load_records()
        
        count = len(self._records)
        self._records.clear()
        self.save_records()
        return count
    
    def get_records_str(self) -> str:
        """
        获取导航记录的字符串表示，供 Agent 使用
        
        返回:
            格式化的记录字符串
        """
        if not self._loaded:
            self.load_records()
        
        records = list(self._records.values())
        
        if not records:
            return "[]"
        
        # 按时间排序
        records.sort(key=lambda x: x.timestamp)
        
        record_strs = []
        for rec in records:
            record_str = (
                f'timestamp="{rec.timestamp.strftime("%Y-%m-%d %H:%M")}", '
                f'destination="{rec.destination}"'
            )
            record_strs.append(record_str)
        
        return '\n'.join(record_strs)
