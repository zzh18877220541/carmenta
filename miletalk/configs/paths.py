"""
路径配置

所有项目路径和目录相关的配置。
"""
from pathlib import Path
from dotenv import load_dotenv


# ============================================================
# 项目路径
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
ENV_FILE = PROJECT_ROOT / ".env"
PROMPTS_DIR = PROJECT_ROOT / "prompts"
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "output"

# 加载环境变量（全局只加载一次）
load_dotenv(dotenv_path=ENV_FILE, override=False)


def get_prompts_dir(agent_name: str) -> Path:
    """Return the prompts directory for the given agent (always English)."""
    return PROMPTS_DIR / "en" / agent_name


# ============================================================
# 运行时数据路径
# ============================================================

RUNTIME_DIR = DATA_DIR / "runtime"
MEMORY_FILE = str(RUNTIME_DIR / "memories.json")
NAVIGATION_FILE = str(RUNTIME_DIR / "navigation.json")
ANSWER_STORE_DIR = str(RUNTIME_DIR / "answers")
