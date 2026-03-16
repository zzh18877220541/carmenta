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
