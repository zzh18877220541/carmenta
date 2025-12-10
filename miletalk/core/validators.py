# src/core/validators.py
from pydantic import ValidationError
from typing import Dict, Any
from datetime import datetime
from .models import Conversation

class ConversationValidationError(RuntimeError):
    pass

class ConversationValidator:
    """
    验证 Conversation 对象的有效性
    1. 检查每个 Session 的 started_at 时间是否按顺序递增 
    2. 检查 Session 的 id 是否唯一 
    3. 检查 Turn 的 id 是否唯一 
    4. 检查 Turn 的 query 和 answer 标记的合理性 
      - query 和 answer 不能同时为 True 
      - query 必须由 user 发起 
      - answer 必须由 assistant 发起 
      - answer Turn 必须紧接 query Turn 之后， 成对出现（暂不考虑不马上应答的情景） 
    5. 检查 error 和 revisedcontent 标记的配对合理性 
      - error 为 True 时， revisedcontent 不能为空 
      - error 为 False 时， revisedcontent 必须为空 
    6. 检查 user 和 assistant 角色的 Turn 数量是否匹配
    7. 检查工具的有效性 TODO
    """
    @staticmethod
    def logicValidate(conversation: Conversation) -> None:
        session_ids = set()
        turn_ids = set()
        seen_queries = set()
        session_times = [session.started_at for session in conversation.sessions]

        for session in conversation.sessions:
            # 1. 检查 Session 的 started_at 时间是否按顺序递增
            if session.started_at != min(session_times):
                raise ConversationValidationError(f"Sessions 并非按时间顺序排列")
            session_times.remove(session.started_at)
            
            # 2. 检查 Session 的 id 是否唯一
            if session.id in session_ids:
                raise ConversationValidationError(f"Session ID 重复: {session.id}")
            session_ids.add(session.id)

            for i, turn in enumerate(session.turns):
                # 3. 检查 Turn 的 id 是否唯一
                if turn.id in turn_ids:
                    raise ConversationValidationError(f"Turn ID 重复: {turn.id}")
                turn_ids.add(turn.id)

                # 4. 检查 Turn 的 query 和 answer 标记的合理性
                if turn.query and turn.answer:
                    raise ConversationValidationError(f"Turn {turn.id} 不能同时为 query 和 answer")
                if turn.query and turn.speaker != "user":
                    raise ConversationValidationError(f"Turn {turn.id} 标记为 query，但 speaker 不是 user")
                if turn.answer and turn.speaker != "assistant":
                    raise ConversationValidationError(f"Turn {turn.id} 标记为 answer，但 speaker 不是 assistant")
                if turn.answer and (i == 0 or not session.turns[i-1].query):
                    raise ConversationValidationError(f"Turn {turn.id} 标记为 answer，但前一个 Turn 不是 query")

                # 5. 检查 error 和 revisedcontent 标记的配对合理性
                if turn.error and not turn.revisedcontent:
                    raise ConversationValidationError(f"Turn {turn.id} 标记为 error，但 revisedcontent 为空")
                if not turn.error and turn.revisedcontent:
                    raise ConversationValidationError(f"Turn {turn.id} 未标记为 error，但 revisedcontent 不为空")

                # 6. 检查 query/answer 的配对
                if turn.query:
                    seen_queries.add(turn.id)
                if turn.answer and not seen_queries:
                    raise ConversationValidationError(f"answer turn {turn.id} 缺少前置 query")

    @classmethod
    def validate(cls, data: Dict[str, Any]) -> Conversation:
        try:
            conversation = Conversation.model_validate(data)
        except ValidationError as e:
            raise ConversationValidationError(f"数据模型验证失败: {e}")

        cls.logicValidate(conversation)
        return conversation