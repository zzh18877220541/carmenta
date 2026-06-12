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
    Add a contact to the address book.

    Use this tool when the user provides new contact information to save.
    At least one of phone number or WeChat ID must be provided.

    Args:
        name: Contact name, e.g. "Zhang Wei", "Wife"
        phone: Phone number (for calls and SMS)
        wechat: WeChat ID (for WeChat messages; defaults to phone number if omitted)
        relationship: Relationship description (optional), e.g. "colleague", "friend"

    Returns:
        Result of the add operation
    """
    name = _normalize_text(name)
    relationship = _normalize_text(relationship) or None

    err = _validate_non_empty_string(name, "name", "contact name")
    if err:
        return err

    if not phone and not wechat:
        return json.dumps({
            "success": False,
            "message": "Please provide at least a phone number or WeChat ID"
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
                "message": f'"{name}" already exists in contacts (phone: {phone})'
            }, ensure_ascii=False)
        if wechat and c.get("wechat") == wechat:
            return json.dumps({
                "success": False,
                "message": f'"{name}" already exists in contacts (WeChat: {wechat})'
            }, ensure_ascii=False)

    new_contact = _add_contact(name, phone, wechat, relationship)

    info_parts = []
    if phone:
        info_parts.append(f"phone: {phone}")
    if wechat:
        info_parts.append(f"WeChat: {wechat}")
    info_str = ", ".join(info_parts)

    return json.dumps({
        "success": True,
        "message": f'"{name}" has been added to contacts ({info_str})',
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
    Make a phone call.

    Safe calling feature while driving.
    - If the contact is in the address book, dial directly
    - If there are multiple contacts with the same name, ask user to confirm
    - If not in the address book, ask user for the phone number

    Args:
        contact_name: Contact name, e.g. "Wife", "Zhang Wei", "Dad"
        phone_number: Phone number (provided by user when contact is not in address book)
        contact_id: Contact ID (provided after user confirms when there are duplicate names)
        save_to_contacts: Whether to save the new number to contacts, default True

    Returns:
        Call result or prompt for user to provide information
    """
    contact_name = _normalize_text(contact_name)
    contact_id = _normalize_text(contact_id) or None

    err = _validate_non_empty_string(contact_name, "contact_name", "contact name")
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
            "message": f"Calling {contact_name} ({phone_number})..."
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
                "message": f"Calling {contact['name']}..."
            }, ensure_ascii=False)
        else:
            return _error_response(
                "Contact not found",
                field="contact_id",
                value=contact_id,
                error_code="NOT_FOUND",
            )

    matches = _find_contacts_by_name(contact_name)

    if not matches:
        return json.dumps({
            "needs_phone_number": True,
            "contact_name": contact_name,
            "message": f'No phone number for "{contact_name}" in contacts',
            "hint": "Ask the user for their phone number, then call again with the phone_number parameter"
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
            "message": f'Calling {contact["name"]}...'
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
        "message": f'Found {len(matches)} contacts named "{contact_name}", please confirm which one to call:',
        "options": options,
        "hint": "Tell the user there are multiple contacts with the same name, ask them to choose, then call again with contact_id"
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
    Send a message to a contact.

    Safe messaging feature while driving. Must read back the message content for user confirmation before sending.
    - If the contact is not in the address book, ask user for the phone number
    - Requires user confirmation before sending

    Args:
        contact_name: Contact name
        content: Message content
        app: Messaging channel, "wechat" or "sms"
        confirmed: Whether the user has confirmed (False on first call; True after user confirms the readback)
        contact_id: Contact ID (used when there are duplicate names)
        phone_number: Phone number (used when contact is not in address book)

    Returns:
        Send result or confirmation prompt
    """
    contact_name = _normalize_text(contact_name)
    content = _normalize_text(content)
    contact_id = _normalize_text(contact_id) or None

    err = _validate_non_empty_string(contact_name, "contact_name", "contact name")
    if err:
        return err
    err = _validate_non_empty_string(content, "content", "message content")
    if err:
        return err
    if app not in {"wechat", "sms"}:
        return _error_response(
            "Invalid messaging channel",
            field="app",
            value=app,
            suggestion="Use 'wechat' or 'sms'",
        )
    if phone_number:
        err = _validate_phone_number(phone_number, "phone_number")
        if err:
            return err
        phone_number = phone_number.strip()

    app_name = "WeChat" if app == "wechat" else "SMS"

    if phone_number:
        if not confirmed:
            return json.dumps({
                "needs_confirmation": True,
                "confirmation_type": "content_confirmation",
                "message": f'Sending via {app_name} to {contact_name} ({phone_number}): "{content}" — confirm?',
                "pending": {
                    "contact_name": contact_name,
                    "phone_number": phone_number,
                    "content": content,
                    "app": app
                },
                "hint": "Read back the message content to the user; call again with confirmed=True after confirmation"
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
            "message": f"Message sent via {app_name} to {contact_name}"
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
            "message": f'No phone number for "{contact_name}" in contacts',
            "hint": "Ask the user for their phone number, then call again with the phone_number parameter"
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
            "message": f'Found {len(matches)} contacts named "{contact_name}", please confirm which one to send to:',
            "options": options
        }, ensure_ascii=False)

    contact = matches[0]
    app_name = "WeChat" if app == "wechat" else "SMS"

    if not confirmed:
        return json.dumps({
            "needs_confirmation": True,
            "confirmation_type": "content_confirmation",
            "message": f'Sending via {app_name} to {contact["name"]}: "{content}" — confirm?',
            "pending": {
                "contact_name": contact["name"],
                "contact_id": contact["id"],
                "content": content,
                "app": app
            },
            "hint": "Read back the message content to the user; call again with confirmed=True after confirmation"
        }, ensure_ascii=False)

    return json.dumps({
        "success": True,
        "action": "message_sent",
        "details": {
            "contact": contact["name"],
            "app": app_name,
            "content": content,
        },
        "message": f"Message sent via {app_name} to {contact['name']}"
    }, ensure_ascii=False)


@tool
def read_latest_message() -> str:
    """
    Read aloud the latest unread messages.

    Safely retrieves and reads out the latest unread messages while driving.
    No parameters required; automatically reads all unread messages.

    Returns:
        Unread message content including sender, time, and content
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
    remark: Optional[str] = None,
    options: Optional[Dict[str, Any]] = None,
    delivery_address: Optional[str] = None,
    scheduled_time: Optional[str] = None,
    provider: str = "meituan",
) -> str:
    """
    Create a virtual food delivery order.

    Used for beverage/bubble tea preference execution in the workload. Default provider is meituan.
    This tool does not connect to a real platform; it returns a structured virtual order result for evaluating action execution.

    Args:
        item_name: Item name, e.g. "Brown Sugar Pearl Milk Tea"
        quantity: Quantity, default 1
        merchant: Merchant name (optional)
        remark: Order notes, e.g. "no spice", "less ice, 30% sugar", "extra vinegar"
        options: Structured options such as sweetness, ice level, toppings
        delivery_address: Delivery address (optional)
        scheduled_time: Scheduled delivery time (optional)
        provider: Platform provider, currently only meituan is supported

    Returns:
        Virtual order result (JSON format)
    """
    item_name = _normalize_text(item_name)
    merchant = _normalize_text(merchant) or None
    remark = _normalize_text(remark) or None
    delivery_address = _normalize_text(delivery_address) or None
    scheduled_time = _normalize_text(scheduled_time) or None
    provider = _normalize_text(provider) or "meituan"

    err = _validate_non_empty_string(item_name, "item_name", "item name")
    if err:
        return err
    err = _validate_integer_range(quantity, "quantity", 1, 20, label="item quantity")
    if err:
        return err
    if merchant is not None and not merchant:
        return _error_response("Merchant name cannot be empty", field="merchant")
    if delivery_address is not None and not delivery_address:
        return _error_response("Delivery address cannot be empty", field="delivery_address")
    if scheduled_time is not None and not scheduled_time:
        return _error_response("Scheduled time cannot be empty", field="scheduled_time")
    if provider != "meituan":
        return _error_response(
            "Only 'meituan' is currently supported as provider",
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
    if remark:
        order_payload["remark"] = remark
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
        "message": f"Virtual delivery order created: {item_name}",
    }, ensure_ascii=False)


@tool
def take_picture(purpose: str = "general") -> str:
    """
    Take a photo using the vehicle's built-in camera.

    Used to recognize the surrounding environment, such as parking spots, ground locks, road signs, etc.

    Args:
        purpose: Description of what to recognize, e.g. "identify ground lock ahead", "check parking spot", "read road sign"

    Returns:
        Photo result and recognized content
    """
    err = _validate_non_empty_string(purpose, "purpose", "photo purpose")
    if err:
        return err
    purpose = purpose.strip()

    agent = _get_world_knowledge_agent()
    result = agent.generate_result(
        "take_picture", {"purpose": purpose}, get_current_time(),
        user_city=get_user_city(), scenario_description=get_scenario_description(),
    )
    return json.dumps(result, ensure_ascii=False)
