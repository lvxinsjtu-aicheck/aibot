"""Secret manager: generate key, encrypt/decrypt config files using Fernet symmetric encryption.

Usage:
  # generate a key file (keep this outside repo, set APP_SECRET_KEY_FILE env)
  python app/scripts/secret_manager.py genkey /path/to/keyfile

  # encrypt settings.json -> settings.json.enc
  python app/scripts/secret_manager.py encrypt app/config/settings.json app/config/settings.json.enc

  # decrypt settings.json.enc -> stdout
  python app/scripts/secret_manager.py decrypt app/config/settings.json.enc

Security notes: keep the key file secret and do NOT commit it to git. Prefer setting
`APP_SECRET_KEY` (base64 key) or `APP_SECRET_KEY_FILE` (path) in the environment on the host.
"""
import sys
import os
from cryptography.fernet import Fernet


def gen_key(path: str):
    key = Fernet.generate_key()
    with open(path, "wb") as f:
        f.write(key)
    print("Wrote key to", path)


def load_key_from_env_or_file() -> bytes:
    env_key = os.getenv("APP_SECRET_KEY")
    if env_key:
        return env_key.encode()
    key_file = os.getenv("APP_SECRET_KEY_FILE")
    if key_file and os.path.exists(key_file):
        with open(key_file, "rb") as f:
            return f.read()
    raise RuntimeError("No APP_SECRET_KEY or APP_SECRET_KEY_FILE configured")


def encrypt(in_path: str, out_path: str):
    key = load_key_from_env_or_file()
    f = Fernet(key)
    with open(in_path, "rb") as fin:
        data = fin.read()
    token = f.encrypt(data)
    with open(out_path, "wb") as fout:
        fout.write(token)
    print("Encrypted", in_path, "->", out_path)


def decrypt(in_path: str) -> bytes:
    key = load_key_from_env_or_file()
    f = Fernet(key)
    with open(in_path, "rb") as fin:
        token = fin.read()
    return f.decrypt(token)


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return
    cmd = argv[1]
    if cmd == "genkey":
        if len(argv) < 3:
            print("genkey <path>")
            return
        gen_key(argv[2])
    elif cmd == "encrypt":
        if len(argv) < 4:
            print("encrypt <in> <out>")
            return
        encrypt(argv[2], argv[3])
    elif cmd == "decrypt":
        if len(argv) < 3:
            print("decrypt <in>")
            return
        data = decrypt(argv[2])
        sys.stdout.buffer.write(data)
    else:
        print("unknown command", cmd)


if __name__ == "__main__":
    main(sys.argv)
