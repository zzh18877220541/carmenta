# src/core/strorage.py
import json
from pathlib import Path
from typing import Dict, Any
from .models import Conversation
from datetime import datetime

class DatasetStorage:
    def __init__(self, root: Path):
        self.root = root
    
    # def _version_dir(self, version: str) -> Path:
    #     return self.root / dataset_name / version

    def save_conversation(self, conversation: Conversation) -> None:
        convo_dir = self.root / conversation.id
        convo_dir.mkdir(parents=True, exist_ok=True)
        convo_file = convo_dir / "conversation.json"
        with convo_file.open("w", encoding="utf-8") as f:
            f.write(conversation.model_dump_json(indent=2))

    # def update_metadata(self, version: str, extra: Dict[str, Any]) -> Path:
    #     version_dir = self._version_dir(version)
    #     meta_path = version_dir / "metadata.json"
    #     metadata = {"version": version, "exported_at": datetime.utcnow().isoformat()}
    #     if meta_path.exists():
    #         metadata.update(json.loads(meta_path.read_text(encoding="utf-8")))
    #     metadata.update(extra)
    #     meta_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    #     return meta_path