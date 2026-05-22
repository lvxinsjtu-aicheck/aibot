"""Store sensitive secrets into encrypted settings file.

Usage:
  # set or provide a Fernet key via env or file
  export APP_SECRET_KEY_FILE=/path/to/keyfile

  # provide secrets via env and run
  export DEEPSEEK_API_KEY=your_key_here
  export WECHAT_WEBHOOK=https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=xxxxx
  python app/scripts/store_secrets.py

The script will create `app/config/settings.json` temporarily and encrypt it to
`app/config/settings.json.enc` using `app/scripts/secret_manager.py` utilities.
It will NOT leave the plaintext file if encryption succeeds.
"""
import os
import json
import tempfile
import subprocess
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SETTINGS_PLAIN = PROJECT_ROOT / "app" / "config" / "settings.json"
SETTINGS_ENC = PROJECT_ROOT / "app" / "config" / "settings.json.enc"


def gather_from_env():
    deepseek = os.getenv("DEEPSEEK_API_KEY")
    webhook = os.getenv("WECHAT_WEBHOOK") or os.getenv("WECHAT_WEBHOOK_URL")
    return deepseek, webhook


def main():
    deepseek, webhook = gather_from_env()
    if not deepseek:
        # prompt silently
        try:
            import getpass
            deepseek = getpass.getpass("DeepSeek API key: ")
        except Exception:
            deepseek = input("DeepSeek API key: ")
    if not webhook:
        webhook = input("WeChat webhook URL (or leave empty): ")

    cfg = {
        "deepseek": {"api_key": deepseek, "base_url": "https://api.deepseek.com"},
        "notifications": {"provider": "wechat", "webhook": webhook}
    }

    # write plaintext to a temp file then encrypt
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile("w", delete=False, encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
            tmp_path = f.name
        # call secret_manager.encrypt
        key_file = os.getenv("APP_SECRET_KEY_FILE")
        key_env = os.getenv("APP_SECRET_KEY")
        if not key_file and not key_env:
            print("ERROR: set APP_SECRET_KEY or APP_SECRET_KEY_FILE before running.")
            return 1
        cmd = ["python", str(PROJECT_ROOT / "app" / "scripts" / "secret_manager.py"), "encrypt", tmp_path, str(SETTINGS_ENC)]
        subprocess.check_call(cmd)
        print("Wrote encrypted settings to", SETTINGS_ENC)
        return 0
    except subprocess.CalledProcessError as e:
        print("Encryption failed:", e)
        return 2
    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except Exception:
                pass


if __name__ == "__main__":
    raise SystemExit(main())
