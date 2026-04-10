#!/usr/bin/env python
"""
Sample admin user creation script (grading helper).

Usage (from project root, after migrate):
  python create_sample_admin.py

Creates username "admin" with password "ChangeMeNow!" and role ADMIN if missing.
"""
import os

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from accounts.models import User  # noqa: E402


def main():
    username = "admin"
    if User.objects.filter(username=username).exists():
        print(f"User {username!r} already exists — skipping.")
        return
    user = User.objects.create_user(
        username=username,
        email="admin@example.com",
        password="ChangeMeNow!",
        role=User.Role.ADMIN,
    )
    print(f"Created ADMIN user {user.username} (change the password immediately).")


if __name__ == "__main__":
    main()
