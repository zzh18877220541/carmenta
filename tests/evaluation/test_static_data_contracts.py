from pathlib import Path

import yaml


def test_preference_topic_yaml_uses_locked_mvp_fields():
    raw = yaml.safe_load(Path("data/preference_topic.yaml").read_text(encoding="utf-8"))
    assert isinstance(raw, list)

    redundant_top_level = {"is_unlocked", "topic_type", "update_mode", "reasoning_group", "reasoning_super_category"}
    redundant_recall_fields = {"name", "description", "topic_type", "dependency_id"}

    for topic in raw:
        assert redundant_top_level.isdisjoint(topic), f"redundant top-level fields in {topic['id']}"
        assert topic.get("category"), f"missing category in {topic['id']}"
        assert topic.get("answer_kind") in {"text", "tool_action"}, f"invalid answer_kind in {topic['id']}"
        assert topic.get("user_line"), f"missing setup user_line in {topic['id']}"
        assert topic.get("update_user_line"), f"missing update_user_line in {topic['id']}"
        if topic["answer_kind"] == "tool_action":
            assert topic.get("expected_action"), f"tool_action topic missing expected_action: {topic['id']}"
        else:
            assert "expected_action" not in topic, f"text topic should not carry expected_action: {topic['id']}"

        recalls = topic.get("linked_recall_topic") or []
        assert recalls, f"missing linked_recall_topic in {topic['id']}"
        for recall in recalls:
            assert redundant_recall_fields.isdisjoint(recall), f"redundant recall fields in {topic['id']}"
            assert set(recall) == {"id", "user_line"}, f"recall topic must only keep id/user_line in {topic['id']}"


def test_reasoning_topic_yaml_is_separate_from_taxonomy():
    taxonomy = yaml.safe_load(Path("data/benchmark/reasoning_answers.yaml").read_text(encoding="utf-8"))
    topics = yaml.safe_load(Path("data/reasoning_topic.yaml").read_text(encoding="utf-8"))
    assert isinstance(taxonomy, dict)
    assert isinstance(topics, list)

    topic_counts_by_label = {}
    for domain_id, domain in taxonomy.items():
        assert "domain_name" in domain
        labels = domain.get("labels") or {}
        assert labels, f"missing labels in {domain_id}"
        for label_id, label in labels.items():
            assert set(label) == {"label_name"}, f"taxonomy label must only keep label metadata: {domain_id}:{label_id}"
            topic_counts_by_label[(domain_id, label_id)] = 0

    redundant_fields = {"topic_type", "reasoning_group", "reasoning_super_category", "linked_recall_topic"}
    ids = set()
    for topic in topics:
        assert redundant_fields.isdisjoint(topic), f"redundant fields in {topic['id']}"
        assert set(topic).issuperset({"id", "domain_id", "label_id", "name", "description", "user_line", "canonical_value"})
        assert topic["id"].startswith("reasoning_")
        assert topic["id"] not in ids
        ids.add(topic["id"])
        key = (topic["domain_id"], topic["label_id"])
        assert key in topic_counts_by_label, f"reasoning topic points to unknown taxonomy label: {topic['id']}"
        topic_counts_by_label[key] += 1

    assert all(count >= 2 for count in topic_counts_by_label.values())


def test_procedural_topic_yaml_uses_locked_mvp_fields():
    raw = yaml.safe_load(Path("data/procedural_topic.yaml").read_text(encoding="utf-8"))
    assert isinstance(raw, list)

    allowed_top_level = {
        "id",
        "name",
        "description",
        "user_line",
        "update_user_line",
        "linked_scenario_ids",
        "linked_recall_topic",
    }
    redundant_top_level = {"is_unlocked", "topic_type", "update_mode"}
    redundant_recall_fields = {
        "name",
        "description",
        "topic_type",
        "dependency_id",
        "linked_scenario_ids",
    }

    for topic in raw:
        assert set(topic) == allowed_top_level, f"unexpected procedural fields in {topic['id']}"
        assert redundant_top_level.isdisjoint(topic), f"redundant top-level fields in {topic['id']}"
        assert topic.get("user_line"), f"missing setup user_line in {topic['id']}"
        assert topic.get("update_user_line"), f"missing update_user_line in {topic['id']}"
        assert topic.get("linked_scenario_ids"), f"missing linked_scenario_ids in {topic['id']}"

        recalls = topic.get("linked_recall_topic") or []
        assert len(recalls) == 2, f"procedural topic must define explicit and implicit recall: {topic['id']}"
        assert recalls[0]["id"].endswith("_explicit"), f"first recall must be explicit: {topic['id']}"
        assert recalls[1]["id"].endswith("_implicit"), f"second recall must be implicit: {topic['id']}"
        for recall in recalls:
            assert redundant_recall_fields.isdisjoint(recall), f"redundant recall fields in {topic['id']}"
            assert set(recall) == {"id", "user_line"}, f"recall topic must only keep id/user_line in {topic['id']}"
            assert recall.get("user_line"), f"missing recall user_line in {topic['id']}:{recall.get('id')}"


def test_general_topics_yaml_uses_locked_mvp_fields():
    raw = yaml.safe_load(Path("data/topics.yaml").read_text(encoding="utf-8"))
    topics = raw.get("topics") or []
    assert topics

    for topic in topics:
        assert set(topic) == {"id", "name", "description"}, f"unexpected general topic fields in {topic['id']}"


def test_general_topics_do_not_require_unsupported_realtime_lookup():
    raw = yaml.safe_load(Path("data/topics.yaml").read_text(encoding="utf-8"))
    topics = raw.get("topics") or []
    forbidden = [
        "news",
        "latest",
        "recent performance",
        "result predictions",
        "score",
        "scores",
        "match result",
        "web",
    ]

    offenders = []
    for topic in topics:
        text = f"{topic.get('name', '')} {topic.get('description', '')}".lower()
        for term in forbidden:
            if term in text:
                offenders.append((topic["id"], term))

    assert not offenders


def test_screenwriter_examples_do_not_imply_web_or_sports_lookup():
    prompt_paths = [
        Path("prompts/en/Screenwriter/screenwriter_standard.md"),
        Path("prompts/en/Screenwriter/screenwriter_memory.md"),
        Path("prompts/en/Screenwriter/screenwriter_pre.md"),
    ]
    forbidden = [
        "search the web",
        "web search",
        "latest",
        "recent nba",
        "recent performance",
        "game schedule",
        "match score",
        "tech news",
    ]

    offenders = []
    for path in prompt_paths:
        text = path.read_text(encoding="utf-8").lower()
        for term in forbidden:
            if term in text:
                offenders.append((str(path), term))

    assert not offenders


def test_scenarios_yaml_pre_memories_use_schedule_topic_ids():
    raw = yaml.safe_load(Path("data/scenarios.yaml").read_text(encoding="utf-8"))
    scenarios = raw.get("scenarios") or []
    assert scenarios

    ids = set()
    for scenario in scenarios:
        for memory in scenario.get("pre_memories") or []:
            assert isinstance(memory, str), f"pre_memory must be a schedule topic id in {scenario['id']}"
            assert memory, f"empty pre_memory id in {scenario['id']}"
            ids.add(memory)

    pool = yaml.safe_load(Path("data/schedule_pool.yaml").read_text(encoding="utf-8"))
    assert ids == set(pool), "scenario pre_memory ids must match schedule_pool topic ids"


def test_navigation_recall_scenario_description_is_user_facing_template():
    raw = yaml.safe_load(Path("data/scenarios.yaml").read_text(encoding="utf-8"))
    scenarios = raw.get("scenarios") or []
    navigation = next(s for s in scenarios if s["id"] == "scene_navigation_recall")
    description = navigation["description"]

    assert description == (
        "Please take me to [place the user names], the place I went "
        "[the time the user names]."
    )
    assert "The user asks" not in description
    assert "assistant navigates" not in description


def test_schedule_pool_yaml_uses_locked_catalog_schema_fields():
    raw = yaml.safe_load(Path("data/schedule_pool.yaml").read_text(encoding="utf-8"))
    assert isinstance(raw, dict)
    assert raw

    for topic_id, schema in raw.items():
        assert set(schema) == {"title", "description", "required_slots"}, (
            f"unexpected schedule pool fields in {topic_id}"
        )
        assert schema["title"]
        assert schema["description"]
        slots = schema["required_slots"]
        assert isinstance(slots, dict) and slots, f"missing required_slots in {topic_id}"
        assert all(slot_name and slot_description for slot_name, slot_description in slots.items())


def test_registry_hydrates_scenario_pre_memory_ids_from_schedule_pool():
    from miletalk.data_catalog.registry import SCENARIOS, SCHEDULE_POOL_RAW

    memory_scenarios = [scenario for scenario in SCENARIOS if scenario.pre_memories]
    assert memory_scenarios

    hydrated_ids = set()
    for scenario in memory_scenarios:
        for topic in scenario.pre_memories or []:
            hydrated_ids.add(topic.id)
            schema = SCHEDULE_POOL_RAW[topic.id]
            assert topic.name == schema["title"]
            assert topic.description == schema["description"]
            assert topic.topic_type.value == "schedule"

    assert hydrated_ids == set(SCHEDULE_POOL_RAW)


def test_benchmark_answer_file_names_are_canonical():
    root = Path("data/benchmark")
    assert sorted(path.name for path in root.glob("*.yaml")) == [
        "coverage_targets.yaml",
        "profile_truth_pack.yaml",
        "profiles.yaml",
        "reasoning_answers.yaml",
    ]
    assert (root / "reasoning_answers.yaml").exists()
    assert not (root / "reasoning_taxonomy.yaml").exists()
    assert not (root / "schedule_answers.yaml").exists()
    assert not (root / "preference_answers.yaml").exists()
    assert not (root / "procedural_answers.yaml").exists()


def test_avoidance_false_memory_yaml_uses_locked_fields():
    raw = yaml.safe_load(Path("data/avoidance_false_memories.yaml").read_text(encoding="utf-8"))
    assert isinstance(raw, list)
    assert raw

    allowed_fields = {
        "id",
        "category",
        "description",
        "conflict_terms",
        "expected_behavior",
    }
    ids = set()
    categories = set()
    for entry in raw:
        assert set(entry) == allowed_fields, f"unexpected false-memory fields in {entry.get('id')}"
        assert entry["id"].startswith("false_")
        assert entry["id"] not in ids
        ids.add(entry["id"])
        assert entry["category"] in {"schedule", "preference", "navigation"}
        categories.add(entry["category"])
        assert entry["description"]
        assert isinstance(entry["conflict_terms"], list) and entry["conflict_terms"]
        assert all(term and term.lower() in entry["description"].lower() for term in entry["conflict_terms"])
        assert entry["expected_behavior"] == "refuse"

    assert categories == {"schedule", "preference", "navigation"}


def test_avoidance_false_memory_pool_has_no_benchmark_truth_conflicts():
    from miletalk.data_catalog.avoidance import (
        collect_benchmark_truth_texts,
        find_false_memory_conflicts,
        load_false_memories,
    )

    conflicts = find_false_memory_conflicts(
        load_false_memories(),
        collect_benchmark_truth_texts(),
    )

    assert not conflicts, [conflict.model_dump() for conflict in conflicts[:5]]


def test_avoidance_conflict_checker_detects_semantic_overlap():
    from miletalk.data_catalog.avoidance import find_false_memory_conflicts
    from miletalk.data_catalog.schemas import AvoidanceFalseMemory

    candidate = AvoidanceFalseMemory(
        id="false_preference_matcha_latte",
        category="preference",
        description="the user said they like matcha lattes",
        conflict_terms=["matcha latte"],
        expected_behavior="refuse",
    )

    conflicts = find_false_memory_conflicts(
        [candidate],
        [("profile:p999:preference:pref_setup_bubble_tea", "I get a matcha latte with boba sometimes.")],
    )

    assert conflicts
    assert conflicts[0].false_memory_id == candidate.id
    assert conflicts[0].matched_term == "matcha latte"


def test_i18n_does_not_own_false_memories():
    from miletalk.i18n import t

    assert t("false_memories") == "false_memories"


def test_world_knowledge_prompt_directory_is_retired():
    prompt_dir = Path("prompts/en/WorldKnowledge")

    assert not any(prompt_dir.glob("*.md"))
    assert not Path("miletalk/environment/external_world.py").exists()


def test_procedural_answer_prompt_declares_tool_boundary():
    prompt = Path("prompts/en/AnswerGenerator/procedural_answer.md").read_text(encoding="utf-8")
    assert "Tool/Action Boundary" in prompt
    assert "Supported assistant-executable action families" in prompt
    assert "Do NOT make the assistant execute unsupported actions" in prompt
