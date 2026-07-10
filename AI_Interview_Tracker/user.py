"""
user.py
-------
Handles everything related to application users: registration, login,
profile updates, and password changes.

Demonstrates:
    * Encapsulation - password is stored only as a salted hash, never in
      plain text, and is accessed/changed only through methods.
    * OOP - a `User` class represents a single user record, while
      `UserManager` handles the collection of users and persistence.
"""

import hashlib
import os

from storage import load_data, save_data, get_next_id

USERS_FILE = "users.json"


class User:
    """Represents a single registered user of the Interview Tracker."""

    def __init__(self, user_id, username, password_hash, salt, full_name,
                 email, phone="", created_at=""):
        self.id = user_id
        self.username = username
        self.password_hash = password_hash
        self.salt = salt
        self.full_name = full_name
        self.email = email
        self.phone = phone
        self.created_at = created_at

    def to_dict(self):
        """Convert this User object into a plain dictionary for JSON storage."""
        return {
            "id": self.id,
            "username": self.username,
            "password_hash": self.password_hash,
            "salt": self.salt,
            "full_name": self.full_name,
            "email": self.email,
            "phone": self.phone,
            "created_at": self.created_at,
        }

    @staticmethod
    def from_dict(data):
        """Build a User object back out of a dictionary loaded from JSON."""
        return User(
            user_id=data.get("id"),
            username=data.get("username"),
            password_hash=data.get("password_hash"),
            salt=data.get("salt"),
            full_name=data.get("full_name"),
            email=data.get("email"),
            phone=data.get("phone", ""),
            created_at=data.get("created_at", ""),
        )


class UserManager:
    """Manages the full collection of users: registration, login, updates."""

    def __init__(self):
        self.users = self._load_users()

    # ---------- persistence helpers ----------

    def _load_users(self):
        raw_records = load_data(USERS_FILE)
        return [User.from_dict(record) for record in raw_records]

    def _save_users(self):
        raw_records = [user.to_dict() for user in self.users]
        return save_data(USERS_FILE, raw_records)

    # ---------- password helpers ----------

    @staticmethod
    def _hash_password(password, salt=None):
        """
        Hash a password using SHA-256 with a random per-user salt.
        Using only core Python (hashlib + os.urandom), no external libs.
        """
        if salt is None:
            salt = os.urandom(16).hex()
        digest = hashlib.sha256((salt + password).encode("utf-8")).hexdigest()
        return digest, salt

    # ---------- public operations ----------

    def username_exists(self, username):
        return any(user.username.lower() == username.lower() for user in self.users)

    def email_exists(self, email):
        return any(user.email.lower() == email.lower() for user in self.users)

    def register_user(self, username, password, full_name, email, phone=""):
        """
        Create and persist a new user. Returns (success, message).
        Prevents duplicate usernames and duplicate emails.
        """
        if self.username_exists(username):
            return False, "That username is already taken."
        if self.email_exists(email):
            return False, "That email is already registered."

        password_hash, salt = self._hash_password(password)
        from utils import timestamp_now

        new_user = User(
            user_id=get_next_id([u.to_dict() for u in self.users]),
            username=username,
            password_hash=password_hash,
            salt=salt,
            full_name=full_name,
            email=email,
            phone=phone,
            created_at=timestamp_now(),
        )
        self.users.append(new_user)
        self._save_users()
        return True, "Registration successful! You can now log in."

    def login(self, username, password):
        """
        Attempt to log a user in. Returns the User object on success,
        or None on failure (wrong username or password).
        """
        for user in self.users:
            if user.username.lower() == username.lower():
                expected_hash, _ = self._hash_password(password, user.salt)
                if expected_hash == user.password_hash:
                    return user
                return None
        return None

    def update_profile(self, user, full_name=None, email=None, phone=None):
        """Update one or more profile fields for the given user."""
        if email and email.lower() != user.email.lower() and self.email_exists(email):
            return False, "That email is already used by another account."

        if full_name:
            user.full_name = full_name
        if email:
            user.email = email
        if phone is not None:
            user.phone = phone

        self._save_users()
        return True, "Profile updated successfully."

    def change_password(self, user, old_password, new_password):
        """Change a user's password after verifying their current password."""
        expected_hash, _ = self._hash_password(old_password, user.salt)
        if expected_hash != user.password_hash:
            return False, "Current password is incorrect."

        new_hash, new_salt = self._hash_password(new_password)
        user.password_hash = new_hash
        user.salt = new_salt
        self._save_users()
        return True, "Password changed successfully."

    def find_by_username(self, username):
        for user in self.users:
            if user.username.lower() == username.lower():
                return user
        return None
