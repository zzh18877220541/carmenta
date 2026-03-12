"""
tools 子模块 — 通讯与社交类工具
"""

import json
from typing import Optional, List, Dict, Any, Literal
from langchain_core.tools import tool

from miletalk.core.tools_runtime import (
    _normalize_text,
    _error_response,
    _validate_non_empty_string,
    _validate_integer_range,
    _validate_phone_number,
    _validate_wechat_id,
    _load_contacts,
    _add_contact,
    _find_contacts_by_name,
    get_current_time,
    get_user_city,
    get_scenario_description,
    _get_world_knowledge_agent,
)


@tool
def add_contact(
    name: str,
    phone: Optional[str] = None,
    wechat: Optional[str] = None,
    relationship: Optional[str] = None
) -> str:
    """
    添加联系人到通讯录。

    当用户提供了新联系人信息时，使用此工具保存到通讯录。
    至少需要提供电话号码或微信号之一。

    Args:
        name: 联系人姓名，如"张伟"、"老婆"
        phone: 电话号码（用于打电话和发短信）
        wechat: 微信号（用于发微信，如果不填则用电话号码作为微信号）
        relationship: 关系描述（可选），如"同事"、"朋友"

    Returns:
        添加结果
    """
    name = _normalize_text(name)
    relationship = _normalize_text(relationship) or None

    err = _validate_non_empty_string(name, "name", "联系人姓名")
    if err:
        return err

    if not phone and not wechat:
        return json.dumps({
            "success": False,
            "message": "请至少提供电话号码或微信号"
        }, ensure_ascii=False)

    if phone:
        err = _validate_phone_number(phone, "phone")
        if err:
            return err
        phone = phone.strip()
    if wechat:
        err = _validate_wechat_id(wechat, "wechat")
        if err:
            return err
        wechat = wechat.strip()

    existing = _find_contacts_by_name(name)
    for c in existing:
        if phone and c.get("phone") == phone:
            return json.dumps({
                "success": False,
                "message": f'通讯录中已存在"{name}"（电话：{phone}）'
            }, ensure_ascii=False)
        if wechat and c.get("wechat") == wechat:
            return json.dumps({
                "success": False,
                "message": f'通讯录中已存在"{name}"（微信：{wechat}）'
            }, ensure_ascii=False)

    new_contact = _add_contact(name, phone, wechat, relationship)

    info_parts = []
    if phone:
        info_parts.append(f"电话：{phone}")
    if wechat:
        info_parts.append(f"微信：{wechat}")
    info_str = "，".join(info_parts)

    return json.dumps({
        "success": True,
        "message": f'已将"{name}"添加到通讯录（{info_str}）',
        "contact": new_contact
    }, ensure_ascii=False)


@tool
def make_phone_call(
    contact_name: str,
    phone_number: Optional[str] = None,
    contact_id: Optional[str] = None,
    save_to_contacts: bool = True
) -> str:
    """
    拨打电话。

    驾驶时的安全通话功能。
    - 如果通讯录中有该联系人，直接拨打
    - 如果有重名，需要用户确认
    - 如果通讯录中没有，需要用户提供电话号码

    Args:
        contact_name: 联系人姓名，如"老婆"、"张伟"、"爸爸"
        phone_number: 电话号码（当通讯录中没有该联系人时，由用户提供）
        contact_id: 联系人ID（当有重名时，用户确认后传入此参数）
        save_to_contacts: 是否将新号码保存到通讯录，默认 True

    Returns:
        拨打结果或需要用户提供信息的提示
    """
    contact_name = _normalize_text(contact_name)
    contact_id = _normalize_text(contact_id) or None

    err = _validate_non_empty_string(contact_name, "contact_name", "联系人姓名")
    if err:
        return err
    if phone_number:
        err = _validate_phone_number(phone_number, "phone_number")
        if err:
            return err
        phone_number = phone_number.strip()

    if phone_number:
        if save_to_contacts:
            existing = _find_contacts_by_name(contact_name)
            if not any(c.get("phone") == phone_number for c in existing):
                _add_contact(contact_name, phone=phone_number, wechat=phone_number)

        return json.dumps({
            "success": True,
            "action": "calling",
            "contact": {
                "name": contact_name,
                "phone": phone_number,
            },
            "message": f"正在拨打 {contact_name}（{phone_number}）..."
        }, ensure_ascii=False)

    if contact_id:
        contacts = _load_contacts()
        contact = next((c for c in contacts if c["id"] == contact_id), None)
        if contact:
            return json.dumps({
                "success": True,
                "action": "calling",
                "contact": {
                    "name": contact["name"],
                    "phone": contact["phone"],
                    "relationship": contact.get("relationship", ""),
                },
                "message": f"正在拨打 {contact['name']} 的电话..."
            }, ensure_ascii=False)
        else:
            return _error_response(
                "未找到对应联系人",
                field="contact_id",
                value=contact_id,
                error_code="NOT_FOUND",
            )

    matches = _find_contacts_by_name(contact_name)

    if not matches:
        return json.dumps({
            "needs_phone_number": True,
            "contact_name": contact_name,
            "message": f'通讯录中没有"{contact_name}"的号码',
            "hint": "请询问用户电话号码，获取后再次调用时传入 phone_number 参数"
        }, ensure_ascii=False)

    if len(matches) == 1:
        contact = matches[0]
        return json.dumps({
            "success": True,
            "action": "calling",
            "contact": {
                "name": contact["name"],
                "phone": contact["phone"],
                "relationship": contact.get("relationship", ""),
            },
            "message": f'正在拨打 {contact["name"]} 的电话...'
        }, ensure_ascii=False)

    options = []
    for c in matches:
        option = {
            "id": c["id"],
            "name": c["name"],
            "phone": c["phone"][-4:],
            "relationship": c.get("relationship", ""),
        }
        if c.get("note"):
            option["note"] = c["note"]
        options.append(option)

    return json.dumps({
        "needs_confirmation": True,
        "message": f'找到 {len(matches)} 个"{contact_name}"，请确认要拨打哪一个：',
        "options": options,
        "hint": "请告诉用户有多个重名联系人，让用户选择后再次调用时传入 contact_id"
    }, ensure_ascii=False)


@tool
def send_message(
    contact_name: str,
    content: str,
    app: Literal["wechat", "sms"] = "wechat",
    confirmed: bool = False,
    contact_id: Optional[str] = None,
    phone_number: Optional[str] = None
) -> str:
    """
    发送消息给联系人。

    驾驶时的安全消息发送功能。发送前需要向用户复述确认消息内容。
    - 如果通讯录中没有该联系人，需要用户提供电话号码
    - 发送前需要复述确认

    Args:
        contact_name: 联系人姓名
        content: 消息内容
        app: 发送渠道，"wechat"（微信）或"sms"（短信）
        confirmed: 是否已经过用户确认（首次调用为 False，复述后用户确认再调用时为 True）
        contact_id: 联系人ID（当有重名时使用）
        phone_number: 电话号码（当通讯录中没有该联系人时使用）

    Returns:
        发送结果或需要确认的提示
    """
    contact_name = _normalize_text(contact_name)
    content = _normalize_text(content)
    contact_id = _normalize_text(contact_id) or None

    err = _validate_non_empty_string(contact_name, "contact_name", "联系人姓名")
    if err:
        return err
    err = _validate_non_empty_string(content, "content", "消息内容")
    if err:
        return err
    if app not in {"wechat", "sms"}:
        return _error_response(
            "消息渠道无效",
            field="app",
            value=app,
            suggestion="请使用 wechat 或 sms",
        )
    if phone_number:
        err = _validate_phone_number(phone_number, "phone_number")
        if err:
            return err
        phone_number = phone_number.strip()

    app_name = "微信" if app == "wechat" else "短信"

    if phone_number:
        if not confirmed:
            return json.dumps({
                "needs_confirmation": True,
                "confirmation_type": "content_confirmation",
                "message": f'您要通过{app_name}发送给 {contact_name}（{phone_number}）："{content}"，确认发送吗？',
                "pending": {
                    "contact_name": contact_name,
                    "phone_number": phone_number,
                    "content": content,
                    "app": app
                },
                "hint": "请向用户复述消息内容，用户确认后再次调用并设置 confirmed=True"
            }, ensure_ascii=False)

        existing = _find_contacts_by_name(contact_name)
        if not any(c.get("phone") == phone_number for c in existing):
            _add_contact(contact_name, phone=phone_number, wechat=phone_number)

        return json.dumps({
            "success": True,
            "action": "message_sent",
            "details": {
                "contact": contact_name,
                "phone": phone_number,
                "app": app_name,
                "content": content,
            },
            "message": f"已通过{app_name}发送给 {contact_name}"
        }, ensure_ascii=False)

    if contact_id:
        contacts = _load_contacts()
        matches = [c for c in contacts if c["id"] == contact_id]
    else:
        matches = _find_contacts_by_name(contact_name)

    if not matches:
        return json.dumps({
            "needs_phone_number": True,
            "contact_name": contact_name,
            "content": content,
            "app": app,
            "message": f'通讯录中没有"{contact_name}"的号码',
            "hint": "请询问用户电话号码，获取后再次调用时传入 phone_number 参数"
        }, ensure_ascii=False)

    if len(matches) > 1 and not contact_id:
        options = []
        for c in matches:
            option = {
                "id": c["id"],
                "name": c["name"],
                "relationship": c.get("relationship", ""),
            }
            if c.get("note"):
                option["note"] = c["note"]
            options.append(option)

        return json.dumps({
            "needs_confirmation": True,
            "confirmation_type": "contact_selection",
            "message": f'找到 {len(matches)} 个"{contact_name}"，请确认要发给哪一个：',
            "options": options
        }, ensure_ascii=False)

    contact = matches[0]
    app_name = "微信" if app == "wechat" else "短信"

    if not confirmed:
        return json.dumps({
            "needs_confirmation": True,
            "confirmation_type": "content_confirmation",
            "message": f'您要通过{app_name}发送给 {contact["name"]}："{content}"，确认发送吗？',
            "pending": {
                "contact_name": contact["name"],
                "contact_id": contact["id"],
                "content": content,
                "app": app
            },
            "hint": "请向用户复述消息内容，用户确认后再次调用并设置 confirmed=True"
        }, ensure_ascii=False)

    return json.dumps({
        "success": True,
        "action": "message_sent",
        "details": {
            "contact": contact["name"],
            "app": app_name,
            "content": content,
        },
        "message": f"已通过{app_name}发送给 {contact['name']}"
    }, ensure_ascii=False)


@tool
def read_latest_message() -> str:
    """
    播报未读消息。

    驾驶时安全地获取最新未读消息，直接播报给用户。
    无需参数，自动读取所有未读消息。

    Returns:
        未读消息内容，包含发送人、时间和内容
    """
    agent = _get_world_knowledge_agent()
    result = agent.generate_result(
        "read_latest_message", {}, get_current_time(),
        user_city=get_user_city(), scenario_description=get_scenario_description(),
    )
    return json.dumps(result, ensure_ascii=False)


@tool
def order_takeout(
    item_name: str,
    quantity: int = 1,
    merchant: Optional[str] = None,
    options: Optional[Dict[str, Any]] = None,
    delivery_address: Optional[str] = None,
    scheduled_time: Optional[str] = None,
    provider: str = "meituan",
) -> str:
    """
    创建虚拟外卖下单请求。

    当前用于 workload 中的饮品/奶茶偏好执行，默认 provider 为美团。
    该工具不接入真实平台，只返回结构化的虚拟下单结果，便于评估动作执行链路。

    Args:
        item_name: 商品名称，如"黑糖珍珠奶茶"
        quantity: 数量，默认 1
        merchant: 商家名称（可选）
        options: 商品选项，如甜度、冰度、加料等
        delivery_address: 配送地址（可选）
        scheduled_time: 预约送达时间（可选）
        provider: 平台提供方，当前仅支持 meituan

    Returns:
        虚拟下单结果（JSON格式）
    """
    item_name = _normalize_text(item_name)
    merchant = _normalize_text(merchant) or None
    delivery_address = _normalize_text(delivery_address) or None
    scheduled_time = _normalize_text(scheduled_time) or None
    provider = _normalize_text(provider) or "meituan"

    err = _validate_non_empty_string(item_name, "item_name", "商品名称")
    if err:
        return err
    err = _validate_integer_range(quantity, "quantity", 1, 20, label="商品数量")
    if err:
        return err
    if merchant is not None and not merchant:
        return _error_response("商家名称不能为空", field="merchant")
    if delivery_address is not None and not delivery_address:
        return _error_response("配送地址不能为空", field="delivery_address")
    if scheduled_time is not None and not scheduled_time:
        return _error_response("预约时间不能为空", field="scheduled_time")
    if options is not None and not isinstance(options, dict):
        return _error_response(
            "options 必须是对象字典",
            field="options",
            value=options,
        )
    if provider != "meituan":
        return _error_response(
            "当前仅支持 meituan 作为 provider",
            field="provider",
            value=provider,
        )

    order_id = f"virtual_{get_current_time().strftime('%Y%m%d%H%M%S')}"
    order_payload: Dict[str, Any] = {
        "order_id": order_id,
        "provider": provider,
        "item_name": item_name,
        "quantity": quantity,
        "status": "created",
    }
    if merchant:
        order_payload["merchant"] = merchant
    if options:
        order_payload["options"] = options
    if delivery_address:
        order_payload["delivery_address"] = delivery_address
    if scheduled_time:
        order_payload["scheduled_time"] = scheduled_time

    return json.dumps({
        "success": True,
        "action": "order_created",
        "provider": provider,
        "mode": "virtual",
        "order": order_payload,
        "message": f"已创建虚拟外卖订单：{item_name}",
    }, ensure_ascii=False)


@tool
def take_picture(purpose: str = "general") -> str:
    """
    使用车载摄像头拍照。

    用于识别周围环境，如停车位、地锁、路标等。

    Args:
        purpose: 拍照目的，描述要识别什么，如"识别前方地锁"、"查看停车位"、"识别路标"

    Returns:
        拍照结果和识别内容
    """
    err = _validate_non_empty_string(purpose, "purpose", "拍照目的")
    if err:
        return err
    purpose = purpose.strip()

    agent = _get_world_knowledge_agent()
    result = agent.generate_result(
        "take_picture", {"purpose": purpose}, get_current_time(),
        user_city=get_user_city(), scenario_description=get_scenario_description(),
    )
    return json.dumps(result, ensure_ascii=False)
