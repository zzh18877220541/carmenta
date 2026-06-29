"""
AnswerGenerator Agent — 记忆答案生成智能体

根据 UserProfile + topic 定义，用 LLM 生成 4 类记忆答案：
1. Preference answers (canonical_value + update_replacements)
2. Procedural answers (canonical_steps + update_replacements)
3. Reasoning answers (domain → label_id)
4. Schedule answers (canonical_slots)

生成时注入工程约束：
- tool schema 合规（温度范围、风量等级等）
- car_type / parent 过滤
- 跨答案一致性（procedural 步骤与 preference 值对齐）
- avoid_list 多样性约束（避免与已生成 profile 重复）
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml
from langchain_core.messages import HumanMessage
from langchain_core.output_parsers import JsonOutputParser

from miletalk.configs import get_prompts_dir
from miletalk.llm import get_llm, load_prompt_with_kvcache
from miletalk.core.output_patches import fix_json_output

logger = logging.getLogger(__name__)

PROMPTS_DIR = get_prompts_dir("AnswerGenerator")

_DATA_DIR = Path(__file__).resolve().parents[3] / "data"
_PREF_TOPIC_PATH = _DATA_DIR / "preference_topic.yaml"
_PROC_TOPIC_PATH = _DATA_DIR / "procedural_topic.yaml"
_REASONING_ANSWERS_PATH = _DATA_DIR / "benchmark" / "reasoning_answers.yaml"
_SCHEDULE_POOL_PATH = _DATA_DIR / "schedule_pool.yaml"
_WORLD_DIR = _DATA_DIR / "world"

_WORLD_BRAND_CATEGORIES = {
    "cafe", "gas_station", "charging_station", "hospital", "park",
    "restaurant", "gym", "supermarket", "cinema", "mall", "pharmacy",
    "office", "car_dealer",
}

_PROCEDURAL_TOOL_BOUNDARY = {
    "available_tool_names": [
        "car_control",
        "control_seat",
        "music_play",
        "control_media",
        "start_navigation",
        "search_poi",
        "search_poi_around",
        "query_traffic",
        "get_weather",
        "get_system_status",
        "get_current_location",
        "add_contact",
        "make_phone_call",
        "send_message",
        "read_latest_message",
        "express_tracking",
        "calculate_date",
        "take_picture",
    ],
    "unsupported_action_families": [
        "payments",
        "purchases",
        "reservations",
        "ticket booking",
        "medical appointment booking",
        "actual charging or fueling",
        "calendar edits",
    ],
}


def _load_yaml(path: Path) -> Any:
    if not path.exists():
        return {}
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def _extract_world_brands(city_slug: Optional[str]) -> Dict[str, List[str]]:
    """从 data/world/{city}/pois.json 提取各类 POI 的品牌名和具体名称。

    返回: {category: [name1, name2, ...]}
    """
    if not city_slug:
        return {}
    pois_path = _WORLD_DIR / city_slug / "pois.json"
    if not pois_path.exists():
        logger.warning("[AnswerGen] world POI file not found: %s", pois_path)
        return {}

    try:
        with pois_path.open(encoding="utf-8") as f:
            pois_data = json.load(f)
    except Exception as e:
        logger.warning("[AnswerGen] failed to load %s: %s", pois_path, e)
        return {}

    pois = pois_data.get("pois", []) if isinstance(pois_data, dict) else []
    by_cat: Dict[str, List[str]] = {}
    for poi in pois:
        cat = poi.get("category", "")
        if cat not in _WORLD_BRAND_CATEGORIES:
            continue
        name = poi.get("name", "")
        if name:
            by_cat.setdefault(cat, []).append(name)

    return by_cat


def _build_world_constraint_text(city_slug: Optional[str]) -> str:
    """构建 world 品牌约束文本，注入 LLM context。"""
    brands = _extract_world_brands(city_slug)
    if not brands:
        return ""

    city_name = city_slug.capitalize() if city_slug else "unknown"
    lines = [f"World POI Database (city: {city_name}) — use ONLY these real names from the sandbox world:"]

    cat_labels = {
        "cafe": "Cafe/Coffee shop brands (for coffee/breakfast/bubble_tea preferences mentioning a cafe)",
        "gas_station": "Gas station brands (MUST use one of these for gas preference)",
        "charging_station": "EV charging station brands (for charge_limit preference context)",
        "hospital": "Hospital names (for schedule hospital_appointment — pick from these)",
        "park": "Park names (for schedule park_outing_plan — pick from these)",
        "restaurant": "Restaurant names (for cuisine preference referencing a specific restaurant)",
        "gym": "Gym/Fitness brands (for fitness-related preferences)",
        "supermarket": "Supermarket brands (for shopping-related preferences)",
        "cinema": "Cinema names (for entertainment preferences)",
        "mall": "Shopping mall names (for shopping preferences)",
        "pharmacy": "Pharmacy brands (for health-related preferences)",
        "office": "Office / business venue names (for temporal_team_meeting meeting_location — use exact name only, no room suffix)",
        "car_dealer": "Car dealer / showroom names (for car maintenance and test drive — choose a name matching the user's car brand)",
    }

    for cat, label in cat_labels.items():
        names = brands.get(cat, [])
        if not names:
            continue
        # 去重，最多展示 8 个
        seen = []
        for n in names:
            if n not in seen:
                seen.append(n)
            if len(seen) >= 8:
                break
        suffix = f" ... ({len(names)} total)" if len(names) > 8 else ""
        lines.append(f"  {label}: {seen}{suffix}")

    lines.append("")
    lines.append("CRITICAL: When a preference or schedule answer references a specific place (cafe, hospital, park, etc.),")
    lines.append("you MUST use a name from the lists above. Do NOT invent new place names.")
    return "\n".join(lines)


def _build_matching_car_dealer_text(
    city_slug: Optional[str],
    car_brand: Optional[str],
) -> str:
    """Return exact car dealer POI names matching the user's car brand."""
    if not city_slug or not car_brand:
        return ""
    dealers = _extract_world_brands(city_slug).get("car_dealer", [])
    matches = [name for name in dealers if car_brand.lower() in name.lower()]
    if not matches:
        return ""
    return (
        "Matching Car Dealer POIs for this user's car brand "
        f"({car_brand}) — use ONLY one of these exact names for "
        "`service_center` and `showroom_or_experience_center`:\n"
        f"{json.dumps(matches, ensure_ascii=False, indent=2)}"
    )


def _filter_pref_topics(
    topics: List[dict], car_type: Optional[str]
) -> List[dict]:
    """根据 car_type 过滤偏好 topic。"""
    result = []
    for t in topics:
        requires = t.get("requires") or {}
        car_require = requires.get("car_type")
        if car_require == "fuel":
            if car_type not in {"fuel", "phev"}:
                continue
        elif car_require and car_type != car_require:
            continue
        result.append(t)
    return result


def _filter_proc_topics(
    topics: List[dict], is_parent: bool
) -> List[dict]:
    """过滤 procedural topic：school_pickup 仅 parent。"""
    result = []
    for t in topics:
        if t["id"] == "proc_setup_school_pickup" and not is_parent:
            continue
        result.append(t)
    return result


def _slot_names(topic_schema: dict) -> List[str]:
    slots = topic_schema.get("required_slots") or {}
    if isinstance(slots, dict):
        return list(slots.keys())
    if isinstance(slots, list):
        return [str(s) for s in slots]
    return []


class AnswerGeneratorAgent:
    """记忆答案生成智能体。"""

    def __init__(self, llm):
        self.llm = llm
        self.output_parser = JsonOutputParser()

        self.pref_prompt = load_prompt_with_kvcache(PROMPTS_DIR / "preference_answer.md")
        self.proc_prompt = load_prompt_with_kvcache(PROMPTS_DIR / "procedural_answer.md")
        self.reasoning_prompt = load_prompt_with_kvcache(PROMPTS_DIR / "reasoning_answer.md")
        self.schedule_prompt = load_prompt_with_kvcache(PROMPTS_DIR / "schedule_answer.md")

        self._pref_topics = _load_yaml(_PREF_TOPIC_PATH)
        self._proc_topics = _load_yaml(_PROC_TOPIC_PATH)
        self._reasoning_taxonomy = _load_yaml(_REASONING_ANSWERS_PATH)
        self._schedule_pool = _load_yaml(_SCHEDULE_POOL_PATH)

    def generate_preference_answers(
        self,
        profile: dict,
        car_type: Optional[str] = None,
        avoid_values: Optional[List[str]] = None,
    ) -> Dict[str, dict]:
        """为一个 profile 生成所有偏好答案。"""
        topics = _filter_pref_topics(self._pref_topics, car_type)
        topic_list = [
            {
                "id": t["id"],
                "name": t["name"],
                "description": t["description"],
            }
            for t in topics
        ]

        city_slug = profile.get("city")
        world_constraint = _build_world_constraint_text(city_slug)

        base_messages = self.pref_prompt.format_messages()
        context = (
            f"User Profile:\n{json.dumps(profile, ensure_ascii=False, indent=2)}\n\n"
            f"Car Type: {car_type or 'unknown'}\n\n"
            f"Preference Topics to Generate ({len(topic_list)}):\n"
            f"{json.dumps(topic_list, ensure_ascii=False, indent=2)}\n\n"
        )
        if world_constraint:
            context += world_constraint + "\n\n"
        if avoid_values:
            context += (
                f"Avoid List (values already used by other profiles — generate DIFFERENT ones):\n"
                f"{json.dumps(avoid_values, ensure_ascii=False, indent=2)}\n\n"
            )
        context += "Generate canonical_value and update_replacements for each topic_id above."
        base_messages.append(HumanMessage(content=context))

        raw = self.llm.invoke(base_messages)
        result = self.output_parser.invoke(fix_json_output(raw))
        return self._validate_preference_answers(result, topics)

    def generate_procedural_answers(
        self,
        profile: dict,
        preference_answers: Dict[str, dict],
        is_parent: bool = False,
        avoid_values: Optional[List[str]] = None,
    ) -> Dict[str, dict]:
        """为一个 profile 生成所有程序性记忆答案。依赖已生成的 preference answers。"""
        topics = _filter_proc_topics(self._proc_topics, is_parent)
        topic_list = [
            {
                "id": t["id"],
                "name": t["name"],
                "description": t["description"],
            }
            for t in topics
        ]

        pref_summary = {}
        for tid, ans in preference_answers.items():
            pref_summary[tid] = ans.get("canonical_value", "")

        base_messages = self.proc_prompt.format_messages()
        context = (
            f"User Profile:\n{json.dumps(profile, ensure_ascii=False, indent=2)}\n\n"
            f"Procedural Topics to Generate ({len(topic_list)}):\n"
            f"{json.dumps(topic_list, ensure_ascii=False, indent=2)}\n\n"
            f"User's Already-Generated Preference Answers (MUST be consistent with these):\n"
            f"{json.dumps(pref_summary, ensure_ascii=False, indent=2)}\n\n"
            f"Tool/Action Boundary:\n"
            f"{json.dumps(_PROCEDURAL_TOOL_BOUNDARY, ensure_ascii=False, indent=2)}\n\n"
        )
        if avoid_values:
            context += (
                f"Avoid List (steps already used by other profiles):\n"
                f"{json.dumps(avoid_values, ensure_ascii=False, indent=2)}\n\n"
            )
        context += "Generate canonical_steps and update_replacements for each topic_id."
        base_messages.append(HumanMessage(content=context))

        raw = self.llm.invoke(base_messages)
        result = self.output_parser.invoke(fix_json_output(raw))
        return self._validate_procedural_answers(result, topics)

    def generate_reasoning_answers(
        self,
        profile: dict,
        avoid_combos: Optional[List[Dict[str, str]]] = None,
    ) -> Dict[str, dict]:
        """为一个 profile 生成推理答案（domain → label_id）。"""
        taxonomy_summary = {}
        for domain_id, domain in self._reasoning_taxonomy.items():
            if not isinstance(domain, dict):
                continue
            labels = domain.get("labels", {})
            taxonomy_summary[domain_id] = {
                "domain_name": domain.get("domain_name", domain_id),
                "available_labels": list(labels.keys()) if isinstance(labels, dict) else [],
            }

        base_messages = self.reasoning_prompt.format_messages()
        context = (
            f"User Profile:\n{json.dumps(profile, ensure_ascii=False, indent=2)}\n\n"
            f"Reasoning Taxonomy (pick one label per domain):\n"
            f"{json.dumps(taxonomy_summary, ensure_ascii=False, indent=2)}\n\n"
        )
        if avoid_combos:
            context += (
                f"Avoid List (label combinations already used by other profiles — vary at least one domain):\n"
                f"{json.dumps(avoid_combos, ensure_ascii=False, indent=2)}\n\n"
            )
        context += "Pick one label_id for each domain."
        base_messages.append(HumanMessage(content=context))

        raw = self.llm.invoke(base_messages)
        result = self.output_parser.invoke(fix_json_output(raw))
        return self._validate_reasoning_answers(result)

    def generate_schedule_answers(
        self,
        profile: dict,
        car_brand: Optional[str] = None,
        is_parent: bool = False,
        avoid_values: Optional[List[str]] = None,
    ) -> Dict[str, dict]:
        """为一个 profile 生成日程答案。"""
        topic_schemas = {}
        for topic_id, topic in self._schedule_pool.items():
            if not isinstance(topic, dict):
                continue
            topic_schemas[topic_id] = {
                "title": topic.get("title", topic_id),
                "description": topic.get("description", ""),
                "required_slots": topic.get("required_slots") or {},
            }

        base_messages = self.schedule_prompt.format_messages()
        context = (
            f"User Profile:\n{json.dumps(profile, ensure_ascii=False, indent=2)}\n\n"
            f"Car Brand (for car_maintenance topic): {car_brand or 'unknown'}\n"
            f"Is Parent: {is_parent}\n\n"
            f"Schedule Topic Schemas:\n"
            f"{json.dumps(topic_schemas, ensure_ascii=False, indent=2)}\n\n"
        )
        city_slug = profile.get("city")
        world_constraint = _build_world_constraint_text(city_slug)
        if world_constraint:
            context += world_constraint + "\n\n"
        matching_dealers = _build_matching_car_dealer_text(city_slug, car_brand)
        if matching_dealers:
            context += matching_dealers + "\n\n"
        if avoid_values:
            context += (
                f"Avoid List (slot values already used by other profiles):\n"
                f"{json.dumps(avoid_values, ensure_ascii=False, indent=2)}\n\n"
            )
        context += (
            "Generate canonical_slots for each schedule topic. "
            "canonical_slots MUST use exactly the required slot keys listed in the schema. "
            "Any POI or place-like slot MUST use an exact name from the World POI Database when available. "
            "For car_maintenance and test_drive_appointment, use an exact car_dealer POI matching the user's car brand. "
            "For temporal_team_meeting, use an exact office POI name without adding a room suffix. "
            "For hospital, parent profiles may use a children's hospital when appropriate."
        )
        base_messages.append(HumanMessage(content=context))

        raw = self.llm.invoke(base_messages)
        result = self.output_parser.invoke(fix_json_output(raw))
        return self._validate_schedule_answers(result, topic_schemas)

    def generate_all_answers(
        self,
        profile: dict,
        car_type: Optional[str] = None,
        is_parent: bool = False,
        car_brand: Optional[str] = None,
        avoid_pref: Optional[List[str]] = None,
        avoid_proc: Optional[List[str]] = None,
        avoid_reasoning: Optional[List[Dict[str, str]]] = None,
        avoid_sched: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """为一个 profile 生成全部 4 类答案。返回 truth_pack entry 结构。"""
        pref = self.generate_preference_answers(profile, car_type, avoid_pref)
        proc = self.generate_procedural_answers(profile, pref, is_parent, avoid_proc)
        reasoning = self.generate_reasoning_answers(profile, avoid_reasoning)
        schedule = self.generate_schedule_answers(profile, car_brand, is_parent, avoid_sched)

        return {
            "preferences": pref,
            "procedurals": proc,
            "reasoning": reasoning,
            "schedules": schedule,
        }

    # ---- 校验 ----

    def _validate_preference_answers(
        self, raw: dict, topics: List[dict]
    ) -> Dict[str, dict]:
        result = {}
        for t in topics:
            tid = t["id"]
            entry = raw.get(tid)
            if not entry or not isinstance(entry, dict):
                logger.warning("[AnswerGen] preference %s missing or invalid, skipping", tid)
                continue
            cv = entry.get("canonical_value")
            if not cv or not isinstance(cv, str):
                logger.warning("[AnswerGen] preference %s missing canonical_value, skipping", tid)
                continue
            result[tid] = {
                "canonical_value": cv,
                "update_replacements": entry.get("update_replacements") or [],
            }
        return result

    def _validate_procedural_answers(
        self, raw: dict, topics: List[dict]
    ) -> Dict[str, dict]:
        result = {}
        for t in topics:
            tid = t["id"]
            entry = raw.get(tid)
            if not entry or not isinstance(entry, dict):
                logger.warning("[AnswerGen] procedural %s missing or invalid, skipping", tid)
                continue
            steps = entry.get("canonical_steps")
            if not steps or not isinstance(steps, list) or len(steps) < 2:
                logger.warning("[AnswerGen] procedural %s has invalid steps, skipping", tid)
                continue
            result[tid] = {
                "canonical_steps": steps,
                "update_replacements": entry.get("update_replacements") or [],
            }
        return result

    def _validate_reasoning_answers(self, raw: dict) -> Dict[str, dict]:
        result = {}
        for domain_id in ("music", "film_tv", "sports"):
            entry = raw.get(domain_id)
            if not entry or not isinstance(entry, dict):
                logger.warning("[AnswerGen] reasoning %s missing, skipping", domain_id)
                continue
            label_id = entry.get("label_id")
            if not label_id:
                logger.warning("[AnswerGen] reasoning %s missing label_id, skipping", domain_id)
                continue
            result[domain_id] = {"label_id": label_id}
        return result

    def _validate_schedule_answers(
        self,
        raw: dict,
        topic_schemas: Optional[Dict[str, dict]] = None,
    ) -> Dict[str, dict]:
        result = {}
        if not isinstance(raw, dict):
            return result

        source = topic_schemas or {
            topic_id: {} for topic_id in raw.keys()
        }
        for topic_id, schema in source.items():
            entry = raw.get(topic_id)
            if not isinstance(entry, dict):
                continue
            slots = entry.get("canonical_slots")
            if not slots or not isinstance(slots, dict):
                continue
            required = _slot_names(schema)
            if required:
                missing = [
                    slot
                    for slot in required
                    if slots.get(slot) in (None, "")
                ]
                if missing:
                    logger.warning(
                        "[AnswerGen] schedule %s missing required slots %s, skipping",
                        topic_id,
                        missing,
                    )
                    continue
                slots = {slot: slots[slot] for slot in required}
            result[topic_id] = {
                "mode": "replace",
                "canonical_slots": slots,
            }
        return result


# ---- 模块级单例 ----

from miletalk.configs import get_agent_model, get_agent_temperature

_llm = get_llm(
    get_agent_model("screenwriter"),
    temperature=0.9,
    other_kwargs={"response_format": {"type": "json_object"}},
)
answer_generator = AnswerGeneratorAgent(_llm)
