"""
Long-term (cross-session) persistent memory stored as JSON files.
"""
import json
import os
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)


class LongTermMemory:
    def __init__(self, user_id: str, storage_path: str = "data/memory"):
        self.user_id = user_id
        self.storage_path = storage_path
        self.db_path = os.path.join(storage_path, f"{user_id}.json")
        Path(storage_path).mkdir(parents=True, exist_ok=True)
        self.data = self._load()

    def _load(self) -> Dict[str, Any]:
        if os.path.exists(self.db_path):
            try:
                with open(self.db_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                return self._migrate(data)
            except Exception as e:
                logger.error("Failed to load long-term memory: %s", e)
        return self._init_data()

    def _init_data(self) -> Dict[str, Any]:
        return {
            "user_id": self.user_id,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "preferences": [],
            "chat_history": [],
            "trip_history": [],
            "statistics": {
                "total_trips": 0,
                "total_messages": 0,
                "frequent_destinations": {},
            },
        }

    def _migrate(self, data: Dict) -> Dict:
        for key in ("chat_history", "trip_history", "statistics", "preferences"):
            data.setdefault(key, [] if key != "statistics" else {})
        data["statistics"].setdefault("total_messages", 0)
        data["statistics"].setdefault("total_trips", 0)
        data["statistics"].setdefault("frequent_destinations", {})
        if isinstance(data.get("preferences"), dict):
            old = data["preferences"]
            data["preferences"] = [{"type": k, "value": v} for k, v in old.items() if v is not None]
        self._save_data(data)
        return data

    def _save(self):
        self._save_data(self.data)

    def _save_data(self, data: Dict):
        data["updated_at"] = datetime.now().isoformat()
        try:
            with open(self.db_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error("Failed to save long-term memory: %s", e)

    # ---- Preferences ----
    def save_preference(self, pref_type: str, value: Any):
        for p in self.data["preferences"]:
            if p.get("type") == pref_type:
                p["value"] = value
                self._save()
                return
        self.data["preferences"].append({"type": pref_type, "value": value})
        self._save()

    def get_preference(self, pref_type: str = None) -> Any:
        if pref_type is None:
            return {p["type"]: p["value"] for p in self.data["preferences"]}
        for p in self.data["preferences"]:
            if p["type"] == pref_type:
                return p["value"]
        return None

    # ---- Chat History ----
    def add_chat_message(self, role: str, content: str, session_id: str = None):
        self.data["chat_history"].append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(),
            "session_id": session_id,
        })
        self.data["statistics"]["total_messages"] += 1
        self._save()

    def get_chat_history(self, limit: int = None, session_id: str = None) -> List[Dict]:
        msgs = self.data["chat_history"]
        if session_id:
            msgs = [m for m in msgs if m.get("session_id") == session_id]
        return msgs[-limit:] if limit else msgs

    # ---- Trip History ----
    def save_trip(self, trip_info: Dict[str, Any]):
        record = {
            "trip_id": f"trip_{len(self.data['trip_history']) + 1}",
            "timestamp": datetime.now().isoformat(),
            **trip_info,
        }
        self.data["trip_history"].append(record)
        self.data["statistics"]["total_trips"] += 1
        dest = trip_info.get("destination")
        if dest:
            freq = self.data["statistics"]["frequent_destinations"]
            freq[dest] = freq.get(dest, 0) + 1
        self._save()

    def get_trip_history(self, limit: int = 10) -> List[Dict]:
        return self.data["trip_history"][-limit:] if limit else self.data["trip_history"]

    def get_frequent_destinations(self, top_n: int = 5) -> List[tuple]:
        freq = self.data["statistics"]["frequent_destinations"]
        return sorted(freq.items(), key=lambda x: x[1], reverse=True)[:top_n]

    def get_statistics(self) -> Dict[str, Any]:
        return dict(self.data["statistics"])
