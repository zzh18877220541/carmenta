"""
时间转换工具
处理中文相对时间表达（如"下周五"、"周四"、"下下周五"）到具体日期的转换
"""

import re
from datetime import datetime, timedelta
from typing import Optional, Tuple, List

# 中文星期映射
WEEKDAY_MAP = {
    "一": 0, "1": 0,
    "二": 1, "2": 1,
    "三": 2, "3": 2,
    "四": 3, "4": 3,
    "五": 4, "5": 4,
    "六": 5, "6": 5,
    "日": 6, "天": 6, "7": 6, "0": 6,
}

# 反向映射：数字到中文
WEEKDAY_NAME = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]


def get_weekday_name(date: datetime) -> str:
    """获取日期对应的中文星期名称"""
    return WEEKDAY_NAME[date.weekday()]


def parse_relative_weekday(text: str, reference_date: datetime) -> Optional[Tuple[datetime, str]]:
    """
    解析相对星期表达，返回具体日期
    
    支持的格式：
    - 周X / 星期X / 礼拜X（本周）
    - 这周X / 这个周X / 这个星期X
    - 下周X / 下个周X / 下个星期X
    - 下下周X / 下下个周X
    - 上周X / 上个周X
    - 大后天、后天、明天、今天、昨天、前天、大前天
    
    Args:
        text: 包含相对时间的文本
        reference_date: 参考日期（当前日期）
    
    Returns:
        (具体日期, 匹配到的原始文本) 或 None
    """
    # 特殊日期词
    special_days = {
        "大后天": 3,
        "后天": 2,
        "明天": 1,
        "今天": 0,
        "昨天": -1,
        "前天": -2,
        "大前天": -3,
    }
    
    for word, delta in special_days.items():
        if word in text:
            target_date = reference_date + timedelta(days=delta)
            return target_date, word
    
    # 相对星期模式
    patterns = [
        # 下下周X
        (r"下下(?:个)?(?:周|星期|礼拜)([一二三四五六日天1234567])", 2),
        # 下周X
        (r"下(?:个)?(?:周|星期|礼拜)([一二三四五六日天1234567])", 1),
        # 上周X
        (r"上(?:个)?(?:周|星期|礼拜)([一二三四五六日天1234567])", -1),
        # 这周X / 这个周X
        (r"这(?:个)?(?:周|星期|礼拜)([一二三四五六日天1234567])", 0),
        # 周X / 星期X / 礼拜X（默认本周）
        (r"(?:周|星期|礼拜)([一二三四五六日天1234567])", 0),
    ]
    
    for pattern, week_offset in patterns:
        match = re.search(pattern, text)
        if match:
            weekday_char = match.group(1)
            target_weekday = WEEKDAY_MAP.get(weekday_char)
            
            if target_weekday is not None:
                target_date = calculate_target_date(
                    reference_date, target_weekday, week_offset
                )
                return target_date, match.group(0)
    
    return None


def calculate_target_date(reference_date: datetime, target_weekday: int, week_offset: int) -> datetime:
    """
    计算目标日期
    
    Args:
        reference_date: 参考日期
        target_weekday: 目标星期几（0=周一, 6=周日）
        week_offset: 周偏移量（0=本周, 1=下周, -1=上周, 2=下下周）
    
    Returns:
        目标日期
    """
    current_weekday = reference_date.weekday()
    
    # 计算到目标星期的天数差
    days_diff = target_weekday - current_weekday
    
    # 加上周偏移
    days_diff += week_offset * 7
    
    return reference_date + timedelta(days=days_diff)


def extract_and_replace_relative_dates(text: str, reference_date: datetime) -> Tuple[str, List[dict]]:
    """
    从文本中提取所有相对日期表达，并替换为具体日期
    
    Args:
        text: 原始文本
        reference_date: 参考日期
    
    Returns:
        (替换后的文本, 替换记录列表)
    
    Example:
        >>> text = "下周五下午3点去机场接人"
        >>> reference_date = datetime(2024, 6, 12)  # 假设是周三
        >>> new_text, records = extract_and_replace_relative_dates(text, reference_date)
        >>> print(new_text)
        "2024年6月14日（周五）下午3点去机场接人"
    """
    replacements = []
    result_text = text
    
    # 特殊日期词
    special_days = [
        ("大后天", 3),
        ("后天", 2),
        ("明天", 1),
        ("今天", 0),
        ("昨天", -1),
        ("前天", -2),
        ("大前天", -3),
    ]
    
    for word, delta in special_days:
        if word in result_text:
            target_date = reference_date + timedelta(days=delta)
            formatted = format_date_with_weekday(target_date)
            result_text = result_text.replace(word, formatted, 1)
            replacements.append({
                "original": word,
                "replaced": formatted,
                "date": target_date.strftime("%Y-%m-%d")
            })
    
    # 相对星期模式（按优先级排序，长的先匹配）
    patterns = [
        (r"下下(?:个)?(?:周|星期|礼拜)([一二三四五六日天1234567])", 2),
        (r"下(?:个)?(?:周|星期|礼拜)([一二三四五六日天1234567])", 1),
        (r"上(?:个)?(?:周|星期|礼拜)([一二三四五六日天1234567])", -1),
        (r"这(?:个)?(?:周|星期|礼拜)([一二三四五六日天1234567])", 0),
        (r"(?:周|星期|礼拜)([一二三四五六日天1234567])", 0),
    ]
    
    for pattern, week_offset in patterns:
        while True:
            match = re.search(pattern, result_text)
            if not match:
                break
            
            weekday_char = match.group(1)
            target_weekday = WEEKDAY_MAP.get(weekday_char)
            
            if target_weekday is not None:
                target_date = calculate_target_date(
                    reference_date, target_weekday, week_offset
                )
                formatted = format_date_with_weekday(target_date)
                
                # 替换匹配的文本
                original = match.group(0)
                result_text = result_text[:match.start()] + formatted + result_text[match.end():]
                
                replacements.append({
                    "original": original,
                    "replaced": formatted,
                    "date": target_date.strftime("%Y-%m-%d")
                })
            else:
                break
    
    return result_text, replacements


def format_date_with_weekday(date: datetime) -> str:
    """格式化日期，带星期"""
    weekday_name = get_weekday_name(date)
    return f"{date.year}年{date.month}月{date.day}日（{weekday_name}）"


def format_date_short(date: datetime) -> str:
    """格式化日期，简短格式"""
    return f"{date.month}月{date.day}日"


def format_relative_weekday(target_date: datetime, reference_date: datetime) -> str:
    """
    将目标日期格式化为相对于参考日期的周几表达
    
    Args:
        target_date: 目标日期
        reference_date: 参考日期（当前日期）
    
    Returns:
        相对周几表达，如 "周五"、"下周一"、"下下周三"
    
    Example:
        >>> reference = datetime(2024, 6, 12)  # 周三
        >>> target = datetime(2024, 6, 14)     # 周五
        >>> format_relative_weekday(target, reference)
        "周五"
        
        >>> target = datetime(2024, 6, 17)     # 下周一
        >>> format_relative_weekday(target, reference)
        "下周一"
    """
    target_weekday = target_date.weekday()
    reference_weekday = reference_date.weekday()
    weekday_name = WEEKDAY_NAME[target_weekday]
    
    # 计算天数差
    days_diff = (target_date.date() - reference_date.date()).days
    
    # 计算周差
    # 本周的范围：从参考日期到本周日
    days_to_sunday = 6 - reference_weekday  # 到本周日还有几天
    
    if days_diff < 0:
        # 过去的日期
        if days_diff >= -7:
            return f"上{weekday_name}"
        else:
            weeks_ago = (-days_diff - 1) // 7 + 1
            if weeks_ago == 1:
                return f"上{weekday_name}"
            else:
                return f"{weeks_ago}周前的{weekday_name}"
    elif days_diff == 0:
        return "今天"
    elif days_diff == 1:
        return "明天"
    elif days_diff == 2:
        return "后天"
    elif days_diff <= days_to_sunday:
        # 本周
        return weekday_name
    elif days_diff <= days_to_sunday + 7:
        # 下周
        return f"下{weekday_name}"
    elif days_diff <= days_to_sunday + 14:
        # 下下周
        return f"下下{weekday_name}"
    else:
        # 更远的未来
        weeks_later = (days_diff - days_to_sunday - 1) // 7 + 1
        return f"{weeks_later}周后的{weekday_name}"


def format_datetime_with_relative_weekday(target_date: datetime, reference_date: datetime) -> str:
    """
    将目标日期时间格式化为带相对周几的完整格式
    
    Args:
        target_date: 目标日期时间
        reference_date: 参考日期（当前日期）
    
    Returns:
        格式如 "2024-06-14 15:00:00（周五）" 或 "2024-06-17 09:30:00（下周一）"
    """
    relative_weekday = format_relative_weekday(target_date, reference_date)
    return f"{target_date.strftime('%Y-%m-%d %H:%M:%S')}（{relative_weekday}）"


# ============================================================
# 便捷函数
# ============================================================

def normalize_memory_time(content: str, reference_date: datetime) -> Tuple[str, bool, List[dict]]:
    """
    规范化记忆内容中的时间表达
    
    Args:
        content: 记忆内容
        reference_date: 参考日期（当前日期）
    
    Returns:
        (规范化后的内容, 是否有修改, 替换记录)
    
    Example:
        >>> content = "下周五下午3点去萧山机场接妈妈，航班MU5137"
        >>> reference_date = datetime(2024, 6, 12)
        >>> new_content, modified, records = normalize_memory_time(content, reference_date)
        >>> print(new_content)
        "2024年6月14日（周五）下午3点去萧山机场接妈妈，航班MU5137"
    """
    new_content, replacements = extract_and_replace_relative_dates(content, reference_date)
    modified = len(replacements) > 0
    return new_content, modified, replacements


# ============================================================
# 测试代码
# ============================================================

if __name__ == "__main__":
    # 测试
    reference = datetime(2024, 6, 12)  # 假设今天是2024年6月12日（周三）
    print(f"参考日期: {reference.strftime('%Y-%m-%d')} ({get_weekday_name(reference)})")
    print("=" * 60)
    
    test_cases = [
        "下周五下午3点去机场接人",
        "周四帮我预约一下",
        "这周六去看电影",
        "下下周一开会",
        "上周五那个事情怎么样了",
        "明天下午有空吗",
        "后天记得买菜",
        "大后天是我生日",
        "星期天去公园",
        "下个礼拜二见面",
    ]
    
    for text in test_cases:
        new_text, modified, records = normalize_memory_time(text, reference)
        print(f"原文: {text}")
        print(f"转换: {new_text}")
        if records:
            for r in records:
                print(f"  [{r['original']}] -> [{r['replaced']}]")
        print()

