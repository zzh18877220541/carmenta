from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from tests.kvcache.test_kvcache import get_output_file_path


def test_kvcache_result_file_is_written_to_runtime_artifacts_dir():
    output_file = get_output_file_path()

    assert output_file.name == "kvcache_test_result.json"
    assert "output" in output_file.parts
    assert "tests" not in output_file.parts[-3:]
