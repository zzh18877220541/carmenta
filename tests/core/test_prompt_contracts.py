from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.evaluation.stage_prefixes import (
    CONTRACT_STAGE_PREFIXES,
    SCHEDULE_RECALL_PREFIX,
    PREFERENCE_SETUP_PREFIX,
    PREFERENCE_RECALL_PREFIX,
    PREFERENCE_UPDATE_PREFIX,
    SCHEDULE_SETUP_PREFIX,
    PROCEDURAL_SETUP_PREFIX,
    PROCEDURAL_RECALL_EXPLICIT_PREFIX,
    PROCEDURAL_RECALL_IMPLICIT_PREFIX,
    PROCEDURAL_UPDATE_PREFIX,
    REASONING_RECALL_PREFIX,
    AVOIDANCE_PREFIX,
)


def _read(relative_path: str) -> str:
    return (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")


def test_prompt_routing_documents_all_contract_stage_prefixes():
    content = _read("docs/PROMPT_ROUTING.md")

    for prefix in CONTRACT_STAGE_PREFIXES:
        assert f"`{prefix}`" in content


def test_screenwriter_prompts_in_both_languages_document_all_stage_prefixes():
    expected_prefixes_by_file = {
        "prompts/zh/Screenwriter/screenwriter_standard.md": {
            PREFERENCE_SETUP_PREFIX,
            PREFERENCE_RECALL_PREFIX,
            PREFERENCE_UPDATE_PREFIX,
            PROCEDURAL_SETUP_PREFIX,
            PROCEDURAL_RECALL_EXPLICIT_PREFIX,
            PROCEDURAL_RECALL_IMPLICIT_PREFIX,
            PROCEDURAL_UPDATE_PREFIX,
            REASONING_RECALL_PREFIX,
            AVOIDANCE_PREFIX,
        },
        "prompts/zh/Screenwriter/screenwriter_memory.md": {
            SCHEDULE_RECALL_PREFIX,
            PREFERENCE_SETUP_PREFIX,
            PREFERENCE_RECALL_PREFIX,
            PREFERENCE_UPDATE_PREFIX,
            PROCEDURAL_SETUP_PREFIX,
            PROCEDURAL_RECALL_EXPLICIT_PREFIX,
            PROCEDURAL_RECALL_IMPLICIT_PREFIX,
            PROCEDURAL_UPDATE_PREFIX,
            REASONING_RECALL_PREFIX,
            AVOIDANCE_PREFIX,
        },
        "prompts/zh/Screenwriter/screenwriter_pre.md": {
            SCHEDULE_SETUP_PREFIX,
            PREFERENCE_SETUP_PREFIX,
            PREFERENCE_RECALL_PREFIX,
            PREFERENCE_UPDATE_PREFIX,
            PROCEDURAL_SETUP_PREFIX,
            PROCEDURAL_RECALL_EXPLICIT_PREFIX,
            PROCEDURAL_RECALL_IMPLICIT_PREFIX,
            PROCEDURAL_UPDATE_PREFIX,
            REASONING_RECALL_PREFIX,
            AVOIDANCE_PREFIX,
        },
        "prompts/en/Screenwriter/screenwriter_standard.md": {
            PREFERENCE_SETUP_PREFIX,
            PREFERENCE_RECALL_PREFIX,
            PREFERENCE_UPDATE_PREFIX,
            PROCEDURAL_SETUP_PREFIX,
            PROCEDURAL_RECALL_EXPLICIT_PREFIX,
            PROCEDURAL_RECALL_IMPLICIT_PREFIX,
            PROCEDURAL_UPDATE_PREFIX,
            REASONING_RECALL_PREFIX,
            AVOIDANCE_PREFIX,
        },
        "prompts/en/Screenwriter/screenwriter_memory.md": {
            SCHEDULE_RECALL_PREFIX,
            PREFERENCE_SETUP_PREFIX,
            PREFERENCE_RECALL_PREFIX,
            PREFERENCE_UPDATE_PREFIX,
            PROCEDURAL_SETUP_PREFIX,
            PROCEDURAL_RECALL_EXPLICIT_PREFIX,
            PROCEDURAL_RECALL_IMPLICIT_PREFIX,
            PROCEDURAL_UPDATE_PREFIX,
            REASONING_RECALL_PREFIX,
            AVOIDANCE_PREFIX,
        },
        "prompts/en/Screenwriter/screenwriter_pre.md": {
            SCHEDULE_SETUP_PREFIX,
            PREFERENCE_SETUP_PREFIX,
            PREFERENCE_RECALL_PREFIX,
            PREFERENCE_UPDATE_PREFIX,
            PROCEDURAL_SETUP_PREFIX,
            PROCEDURAL_RECALL_EXPLICIT_PREFIX,
            PROCEDURAL_RECALL_IMPLICIT_PREFIX,
            PROCEDURAL_UPDATE_PREFIX,
            REASONING_RECALL_PREFIX,
            AVOIDANCE_PREFIX,
        },
    }

    for path, expected_prefixes in expected_prefixes_by_file.items():
        content = _read(path)
        for prefix in expected_prefixes:
            assert prefix in content or f"`{prefix}`" in content


def test_screenwriter_prompts_remove_legacy_prefix_names_and_temporal_no_prefix_rule():
    legacy_prefixes = {
        "preference:",
        "procedural:",
        "procedural_implicit:",
        "memory_update:",
        "memory_update_verify:",
    }
    for path in (
        "prompts/en/Screenwriter/screenwriter_standard.md",
        "prompts/en/Screenwriter/screenwriter_pre.md",
        "prompts/en/Screenwriter/screenwriter_memory.md",
    ):
        content = _read(path)
        for prefix in legacy_prefixes:
            assert prefix not in content

    zh_memory = _read("prompts/zh/Screenwriter/screenwriter_memory.md")
    en_memory = _read("prompts/en/Screenwriter/screenwriter_memory.md")
    routing = _read("docs/PROMPT_ROUTING.md")

    assert "第一阶段**不要**写 `schedule_recall:`" not in zh_memory
    assert "**Do not** use `schedule_recall:` prefix as the starting stage" not in en_memory
    assert "时间冲突场景除外" not in routing
