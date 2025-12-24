# src/workflows/scheduler.py
import random
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from queue import Queue
from miletalk.core.models import (
    ScriptSchedule, Topic, Scenario, MemoryTopic,
    ScheduleUnion, StandardSchedule, MemorySchedule, PreSchedule
)
from miletalk.resgistry import SCENARIOS

class ScriptScheduleFactory:
    """
    负责根据场景库和话题库，创建有序的脚本执行计划。
    """
    def __init__(self, scenarios: List[Scenario]):
        self.schedule_queue = Queue()
        self.registry: Dict[str, ScheduleUnion] = {}

        # 预先将场景分类
        self.memory_scenarios:List[Scenario] = []
        self.standard_scenarios:List[Scenario] = []
        for s in scenarios:
            if s.pre_memories:
                self.memory_scenarios.append(s)
            else:
                self.standard_scenarios.append(s)
    
    def random_extract_scenario(self, use_memory: bool) -> Scenario:
        """随机抽取一个场景"""
        if use_memory:
            scenario = random.choice(self.memory_scenarios)
            self.memory_scenarios.remove(scenario)
            return scenario
        else:
            return random.choice(self.standard_scenarios)
    
    def create_schedule(self):
        use_memory = random.choice([True])  # 增加标准脚本比例
        if use_memory == True:
            # TODO: 检查是否还有可用的memory_scenarios，但是以后不会这么写
            if not self.memory_scenarios:
                standard_schedule = self.create_standard_schedule()
                self.schedule_queue.put(standard_schedule)
                self.registry[standard_schedule.id] = standard_schedule
            else:
                self.create_memory_schedule_group()
        else:
            standard_schedule = self.create_standard_schedule()
            self.schedule_queue.put(standard_schedule)
            self.registry[standard_schedule.id] = standard_schedule

    def create_standard_schedule(self, insert_number: Optional[int]=None) -> StandardSchedule:
        """
        标准脚本创建流程，创建不入队和注册
        """
        scenario = self.random_extract_scenario(use_memory=False)
        schedule = StandardSchedule(
            scenario=scenario,
            insert_number=insert_number,
            start_time=None,
            end_time=None
        )
        return schedule

    def create_memory_schedule(self) -> MemorySchedule:
        """
        记忆脚本创建流程，创建不入队和注册
        """
        scenario = self.random_extract_scenario(use_memory=True)
        schedule = MemorySchedule(
            scenario=scenario,
            related_pre_schedule_id="",
            start_time=None,
            end_time=None
        )
        return schedule

    def create_pre_schedule(self, pre_memories: List[MemoryTopic], related_memory_schedule_id: str, insert_number: int) -> PreSchedule:
        """
        创建pre_schedule，创建后不入队和注册
        """
        scenario = self.random_extract_scenario(use_memory=False)
        schedule = PreSchedule(
            scenario=scenario,
            pre_memories=pre_memories,
            related_memory_schedule_id=related_memory_schedule_id,
            insert_number=insert_number,
            start_time=None,
            end_time=None
        )
        return schedule

    def create_memory_schedule_group(self):
        """
        记忆脚本创建流程，创建memory_schedule、insert_schedules、pre_schedule，并按照顺序入队和注册
        """
        # 创建memory_schedule
        memory_schedule = self.create_memory_schedule()
        scenario = memory_schedule.scenario

        # 随机决定插入的标准脚本数量
        insert_number = random.randint(0, 5)

        # 创建pre_schedule
        if scenario.pre_memories:
            pre_schedule = self.create_pre_schedule(scenario.pre_memories, memory_schedule.id, insert_number)
        else:
            raise ValueError("抽取的scenario已经把user_memory设置为True，不可能没有pre_memories")
        
        # 回填related_pre_schedule_id
        memory_schedule.related_pre_schedule_id = pre_schedule.id

        # 填入pre_schedule到队列和注册表
        self.schedule_queue.put(pre_schedule)
        self.registry[pre_schedule.id] = pre_schedule

        # 创建insert_schedules        
        for i in range(insert_number):
            new_insert_number = insert_number - i - 1
            insert_schedule = self.create_standard_schedule(insert_number=new_insert_number)
            # 填入insert_schedule到队列和注册表
            self.schedule_queue.put(insert_schedule)
            self.registry[insert_schedule.id] = insert_schedule

        
        # 最后再放入memory_schedule，确保执行顺序
        self.schedule_queue.put(memory_schedule)
        self.registry[memory_schedule.id] = memory_schedule

# 全局实例
script_schedule_factory = ScriptScheduleFactory(
    scenarios=SCENARIOS
)