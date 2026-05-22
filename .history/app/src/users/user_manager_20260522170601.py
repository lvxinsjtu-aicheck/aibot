import os
import json
import uuid
from typing import Dict, Any

BASE_DATA = os.path.join(os.getcwd(), "app", "data", "users")
os.makedirs(BASE_DATA, exist_ok=True)

USER_INDEX = os.path.join(BASE_DATA, "users.json")

class UserManager:
    """Simple file-backed user manager.

    - Creates per-user directories under `app/data/users/{user_id}/`:
      - raw/, simulation/, processed/, models/, backups/, logs/
    - Stores a users index at `app/data/users/users.json` with basic profiles.
    - This is a skeleton for multi-user support; plug into auth later.
    """

    def __init__(self):
        self._load_index()

    def _load_index(self):
        try:
            with open(USER_INDEX, "r", encoding="utf-8") as f:
                self.users = json.load(f)
        except FileNotFoundError:
            self.users = {}

    def _save_index(self):
        os.makedirs(os.path.dirname(USER_INDEX), exist_ok=True)
        with open(USER_INDEX, "w", encoding="utf-8") as f:
            json.dump(self.users, f, ensure_ascii=False, indent=2)

    def create_user(self, username: str, email: str, quota_gb: int = 5) -> Dict[str, Any]:
        user_id = str(uuid.uuid4())
        profile = {
            "id": user_id,
            "username": username,
            "email": email,
            "quota_gb": quota_gb,
            "created_at": None,
        }
        # create user dirs
        user_base = os.path.join(BASE_DATA, user_id)
        for d in ["raw", "simulation", "processed", "models", "backups", "logs"]:
            os.makedirs(os.path.join(user_base, d), exist_ok=True)
        self.users[user_id] = profile
        self._save_index()
        return profile

    def list_users(self):
        return list(self.users.values())

    def get_user(self, user_id: str) -> Dict[str, Any]:
        return self.users.get(user_id)

    def delete_user(self, user_id: str):
        profile = self.users.pop(user_id, None)
        self._save_index()
        # do not automatically delete data; require manual cleanup
        return profile
