"""
tools 子模块 — 全局状态、校验辅助函数、通讯录管理
"""

import re
import json
import ipaddress
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any, Iterable

from miletalk.core.navigationtools import NavigationTools
from miletalk.configs import RUNTIME_DIR
from miletalk.environment.state.vehicle_state import VehicleState


# ============================================================
# 全局状态管理
# ============================================================

_navigation_tools: Optional[NavigationTools] = None
_current_time: Optional[datetime] = None
_user_city: str = "Unknown"
_scenario_description: str = ""
_user_profile: Dict[str, Any] = {}
_recent_conversation: str = ""
_vehicle_state: Optional[VehicleState] = None
_canonical_navigation_targets: List[Dict[str, Any]] = []
_current_route_roads: List[str] = []


def set_navigation_tools(nav_tools: NavigationTools) -> None:
    """注入 NavigationTools 实例"""
    global _navigation_tools
    _navigation_tools = nav_tools


def get_navigation_tools() -> Optional[NavigationTools]:
    """获取当前的 NavigationTools 实例"""
    return _navigation_tools


def set_current_time(current_time: datetime) -> None:
    """设置当前时间（用于时间计算和确定性环境工具返回）"""
    global _current_time
    _current_time = current_time


def get_current_time() -> datetime:
    """获取当前时间"""
    return _current_time or datetime.now()


def set_world_context(
    user_city: str = "Unknown",
    scenario_description: str = "",
    user_profile: Optional[Dict[str, Any]] = None,
) -> None:
    """设置场景上下文（由 pipeline 在每个 session 开始时注入）"""
    global _user_city, _scenario_description, _user_profile
    global _canonical_navigation_targets, _current_route_roads
    _user_city = user_city or "Unknown"
    _scenario_description = scenario_description or ""
    _user_profile = dict(user_profile or {})
    _canonical_navigation_targets = []
    _current_route_roads = []


def set_canonical_navigation_targets(targets: List[Dict[str, Any]]) -> None:
    """设置当前 session 的冻结导航目标，供工具 exact match 优先使用。"""
    global _canonical_navigation_targets
    _canonical_navigation_targets = [dict(target) for target in (targets or [])]


def set_recent_conversation(turns_or_text) -> None:
    """
    设置最近对话历史（取最近 2 轮，供路况等工具提供对话上下文）。

    接受 List[Turn] 或已格式化的 str。
    """
    global _recent_conversation
    if isinstance(turns_or_text, str):
        _recent_conversation = turns_or_text
        return
    if not turns_or_text:
        _recent_conversation = ""
        return
    recent = turns_or_text[-4:]
    lines = []
    for t in recent:
        speaker = "User" if getattr(t, "speaker", "") == "user" else "Assistant"
        text = getattr(t, "text", "") or ""
        if text:
            lines.append(f"{speaker}: {text}")
    _recent_conversation = "\n".join(lines)


def get_user_city() -> str:
    return _user_city


def get_scenario_description() -> str:
    return _scenario_description


def get_user_profile() -> Dict[str, Any]:
    return dict(_user_profile)


def get_canonical_navigation_targets() -> List[Dict[str, Any]]:
    return [dict(target) for target in _canonical_navigation_targets]


def set_current_route_roads(roads: List[str]) -> None:
    """记录当前导航路线道路名，供 traffic 工具使用 sandbox 语义。"""
    global _current_route_roads
    _current_route_roads = [str(road) for road in (roads or []) if str(road).strip()]


def get_current_route_roads() -> List[str]:
    return list(_current_route_roads)


def get_recent_conversation() -> str:
    return _recent_conversation


def get_vehicle_state() -> VehicleState:
    """获取当前会话车辆状态。"""
    global _vehicle_state
    if _vehicle_state is None:
        _vehicle_state = VehicleState()
    return _vehicle_state


def reset_vehicle_state(conditions: Optional[Iterable[Any]] = None) -> VehicleState:
    """重置车辆状态，并按 condition 初始化。"""
    global _vehicle_state
    if _vehicle_state is None:
        _vehicle_state = VehicleState()
    _vehicle_state.reset(conditions=conditions)
    return _vehicle_state


def get_vehicle_system_status(items: List[str]) -> Dict[str, Any]:
    """供 get_system_status 接线读取车辆状态。"""
    return get_vehicle_state().get_system_status(items)


# ============================================================
# 通讯录数据管理
# ============================================================

_contacts_data: Optional[Dict] = None
_contacts_file_path: Optional[Path] = None


def _get_contacts_file() -> Path:
    """获取通讯录文件路径"""
    global _contacts_file_path
    if _contacts_file_path is None:
        _contacts_file_path = Path(RUNTIME_DIR) / "contacts.json"
    return _contacts_file_path


def _load_contacts() -> List[Dict]:
    """加载通讯录数据"""
    global _contacts_data
    if _contacts_data is None:
        contacts_file = _get_contacts_file()
        if contacts_file.exists():
            with open(contacts_file, 'r', encoding='utf-8') as f:
                _contacts_data = json.load(f)
        else:
            _contacts_data = {"contacts": []}
    return _contacts_data.get("contacts", [])


def _save_contacts() -> None:
    """保存通讯录数据到文件"""
    global _contacts_data
    if _contacts_data is not None:
        contacts_file = _get_contacts_file()
        contacts_file.parent.mkdir(parents=True, exist_ok=True)
        with open(contacts_file, 'w', encoding='utf-8') as f:
            json.dump(_contacts_data, f, ensure_ascii=False, indent=2)


def reset_contacts() -> None:
    """
    重置通讯录状态

    在新的 session 开始时调用，清空内存中的通讯录数据和文件。
    """
    global _contacts_data
    _contacts_data = None
    contacts_file = _get_contacts_file()
    if contacts_file.exists():
        contacts_file.unlink()


def _add_contact(
    name: str,
    phone: Optional[str] = None,
    wechat: Optional[str] = None,
    relationship: Optional[str] = None
) -> Dict:
    """添加联系人到通讯录"""
    global _contacts_data
    _load_contacts()

    import uuid
    new_contact = {
        "id": f"c{uuid.uuid4().hex[:8]}",
        "name": name,
    }
    if phone:
        new_contact["phone"] = phone
    if wechat:
        new_contact["wechat"] = wechat
    if relationship:
        new_contact["relationship"] = relationship

    _contacts_data["contacts"].append(new_contact)
    _save_contacts()
    return new_contact


def _find_contacts_by_name(name: str) -> List[Dict]:
    """根据名称查找联系人（支持模糊匹配）"""
    contacts = _load_contacts()
    matches = []
    name_lower = name.lower()
    for contact in contacts:
        if contact["name"] == name:
            matches.append(contact)
        elif contact.get("pinyin", "").lower() == name_lower:
            matches.append(contact)
        elif contact.get("relationship", "") == name_lower:
            matches.append(contact)
    return matches


# ============================================================
# 辅助函数
# ============================================================

def _error_response(
    error: str,
    *,
    field: Optional[str] = None,
    value: Any = None,
    error_code: str = "INVALID_ARGUMENT",
    suggestion: Optional[str] = None,
    **extra: Any,
) -> str:
    """统一的参数校验错误返回"""
    payload: Dict[str, Any] = {
        "success": False,
        "error": error,
        "error_code": error_code,
    }
    if field is not None:
        payload["field"] = field
    if value is not None:
        payload["value"] = value
    if suggestion:
        payload["suggestion"] = suggestion
    payload.update(extra)
    return json.dumps(payload, ensure_ascii=False)


def _normalize_text(value: Optional[str]) -> str:
    return value.strip() if isinstance(value, str) else ""


def _validate_non_empty_string(value: Any, field: str, label: Optional[str] = None) -> Optional[str]:
    if not isinstance(value, str) or not value.strip():
        return _error_response(f"{label or field} cannot be empty", field=field)
    return None


def _validate_integer_range(
    value: Any,
    field: str,
    min_value: int,
    max_value: int,
    *,
    label: Optional[str] = None,
) -> Optional[str]:
    if isinstance(value, bool) or not isinstance(value, int):
        return _error_response(
            f"{label or field} must be an integer",
            field=field,
            value=value,
        )
    if value < min_value or value > max_value:
        return _error_response(
            f"{label or field} is out of allowed range",
            field=field,
            value=value,
            suggestion=f"Use an integer between {min_value} and {max_value}",
        )
    return None


def _validate_coordinate_string(location: Any, field: str = "location") -> Optional[str]:
    if not isinstance(location, str) or not location.strip():
        return _error_response("Coordinates cannot be empty", field=field)

    parts = location.split(",")
    if len(parts) != 2:
        return _error_response(
            "Invalid coordinate format",
            field=field,
            value=location,
            suggestion='Use "longitude,latitude" format',
        )

    try:
        lng = float(parts[0].strip())
        lat = float(parts[1].strip())
    except ValueError:
        return _error_response(
            "Invalid coordinate format",
            field=field,
            value=location,
            suggestion='Use "longitude,latitude" format',
        )

    if not (-180 <= lng <= 180 and -90 <= lat <= 90):
        return _error_response(
            "Coordinates out of valid range",
            field=field,
            value=location,
        )
    return None


def _validate_phone_number(phone: Any, field: str = "phone") -> Optional[str]:
    if not isinstance(phone, str):
        return _error_response(
            "Invalid phone number format",
            field=field,
            value=phone,
            suggestion="Use a valid 7-15 digit phone number; spaces, dashes, parentheses, and a leading + are allowed",
        )
    text = phone.strip()
    digit_count = len(re.sub(r"\D", "", text))
    if (
        not re.fullmatch(r"\+?[0-9][0-9\s().-]*", text)
        or digit_count < 7
        or digit_count > 15
    ):
        return _error_response(
            "Invalid phone number format",
            field=field,
            value=phone,
            suggestion="Use a valid 7-15 digit phone number; spaces, dashes, parentheses, and a leading + are allowed",
        )
    return None


def _validate_wechat_id(wechat: Any, field: str = "wechat") -> Optional[str]:
    if not isinstance(wechat, str) or not wechat.strip():
        return _error_response("WeChat ID cannot be empty", field=field)

    text = wechat.strip()
    if re.fullmatch(r"1\d{10}", text):
        return None
    if re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{5,31}", text):
        return None
    return _error_response(
        "Invalid WeChat ID format",
        field=field,
        value=wechat,
        suggestion="Use a valid WeChat ID, or a bound phone number as the WeChat ID",
    )


def _validate_ip_address(ip: Any, field: str = "ip") -> Optional[str]:
    if not isinstance(ip, str) or not ip.strip():
        return _error_response("IP address cannot be empty", field=field)
    try:
        ipaddress.ip_address(ip.strip())
    except ValueError:
        return _error_response(
            "Invalid IP address format",
            field=field,
            value=ip,
        )
    return None


def _validate_string_list(
    values: Any,
    field: str,
    *,
    allow_empty: bool = False,
    max_items: Optional[int] = None,
) -> Optional[str]:
    if not isinstance(values, list):
        return _error_response(f"{field} must be a list of strings", field=field, value=values)
    if not allow_empty and not values:
        return _error_response(f"{field} cannot be empty", field=field)
    if max_items is not None and len(values) > max_items:
        return _error_response(
            f"{field} exceeds item limit",
            field=field,
            value=len(values),
            suggestion=f"Maximum {max_items} items allowed",
        )
    for item in values:
        if not isinstance(item, str) or not item.strip():
            return _error_response(
                f"{field} contains invalid items",
                field=field,
                value=values,
            )
    return None
