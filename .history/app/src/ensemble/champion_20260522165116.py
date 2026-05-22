import json
import os
from typing import Dict, Any

STORAGE = os.getenv("APP_DATA", os.path.join(os.getcwd(), "app", "data"))
CHAMPION_FILE = os.path.join(STORAGE, "models", "champion.json")

class ChampionManager:
    """Simple manager tracking champion and challenger performance.

    This placeholder reads/writes a JSON with structure:
    {"champion": {"id": ..., "meta": ...}, "history": [...]}
    Promotion policy: simulation-based; external orchestrator should call `evaluate_and_promote` daily.
    """

    def __init__(self):
        self.champion = None
        self.history = []
        self._load()

    def _load(self):
        try:
            with open(CHAMPION_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.champion = data.get("champion")
                self.history = data.get("history", [])
        except FileNotFoundError:
            self.champion = None
            self.history = []

    def _save(self):
        os.makedirs(os.path.dirname(CHAMPION_FILE), exist_ok=True)
        with open(CHAMPION_FILE, "w", encoding="utf-8") as f:
            json.dump({"champion": self.champion, "history": self.history}, f, ensure_ascii=False, indent=2)

    def set_champion(self, meta: Dict[str, Any]):
        self.champion = meta
        self._save()

    def record_result(self, meta: Dict[str, Any]):
        self.history.append(meta)
        self._save()

    def evaluate_and_promote(self, results: Dict[str, Any]):
        """Decide whether challenger should replace champion based on results.
        `results` example: {"champion_perf": 0.1, "challenger_perf": 0.12}
        Promotion happens if challenger_perf > champion_perf by margin.
        """
        champ = results.get("champion_perf", -999)
        chall = results.get("challenger_perf", -999)
        if chall > champ * 1.02:  # 2% relative improvement threshold
            self.record_result({"promoted_from": champ, "promoted_to": chall})
            # promotion logic placeholder: set champion to challenger meta in results
            self.set_champion({"id": "auto_promoted", "perf": chall})
            return True
        return False
