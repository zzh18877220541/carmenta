import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.core import output_patches
from miletalk.core.output_patches import fix_json_output


class MessageLike:
    def __init__(self, content: str):
        self.content = content


def test_fix_json_output_unwraps_markdown_and_message_content():
    fixed = fix_json_output(MessageLike('```json\n{"answer": true}\n```'))

    assert json.loads(fixed) == {"answer": True}


def test_fix_json_output_extracts_json_from_mixed_text():
    fixed = fix_json_output('Reasoning first.\n{"text": "ok", "answer": false}\nDone.')

    assert json.loads(fixed) == {"text": "ok", "answer": False}


def test_fix_json_output_repairs_missing_comma_between_fields():
    fixed = fix_json_output('{\n  "text": "ok"\n  "answer": false\n}')

    assert json.loads(fixed) == {"text": "ok", "answer": False}


def test_legacy_compatibility_apis_are_not_exported():
    removed_names = {
        "fix_quotes_in_json_values",
        "fix_chinese_quotes_in_json",
        "fix_invalid_escape_sequences",
        "fix_unescaped_quotes_in_json",
        "validate_and_fix_json",
    }

    assert removed_names.isdisjoint(output_patches.__all__)
    for name in removed_names:
        assert not hasattr(output_patches, name)
