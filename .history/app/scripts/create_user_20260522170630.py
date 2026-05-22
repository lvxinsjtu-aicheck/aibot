"""Create user helper for multi-user setup.

Usage:
  python app/scripts/create_user.py username email

This will create a user profile and per-user directories under app/data/users/{user_id}/
"""
import sys
from app.src.users.user_manager import UserManager


def main(argv):
    if len(argv) < 3:
        print("Usage: create_user.py username email")
        return
    username = argv[1]
    email = argv[2]
    um = UserManager()
    user = um.create_user(username, email)
    print("Created user:", user)


if __name__ == "__main__":
    main(sys.argv)
