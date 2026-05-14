"""Local demo authentication helpers for the Streamlit frontend.

This module is only intended for local Demo access control. It is not a
production authentication system.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import secrets
import string
from pathlib import Path
from typing import Any, Dict, List, Optional

import streamlit as st


CONFIG_DIR = Path(__file__).resolve().parents[1] / "config"
USERS_PATH = CONFIG_DIR / "users.json"
INITIAL_CREDENTIALS_PATH = CONFIG_DIR / "initial_credentials.txt"
DEFAULT_ITERATIONS = 310000


def hash_password(password: str, salt: str, iterations: int = DEFAULT_ITERATIONS) -> str:
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        iterations,
    ).hex()


def _generate_strong_password(length: int = 20) -> str:
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*()-_=+[]{}:,.?"
    while True:
        password = "".join(secrets.choice(alphabet) for _ in range(length))
        if (
            any(ch.islower() for ch in password)
            and any(ch.isupper() for ch in password)
            and any(ch.isdigit() for ch in password)
            and any(ch in "!@#$%^&*()-_=+[]{}:,.?" for ch in password)
        ):
            return password


def _build_user(username: str, role: str, password: str) -> Dict[str, Any]:
    salt = os.urandom(16).hex()
    return {
        "username": username,
        "role": role,
        "salt": salt,
        "password_hash": hash_password(password, salt, DEFAULT_ITERATIONS),
        "iterations": DEFAULT_ITERATIONS,
    }


def generate_initial_users_if_missing() -> None:
    """Create demo users only when config/users.json does not exist."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    if USERS_PATH.exists():
        return

    admin_password = _generate_strong_password()
    doctor_password = _generate_strong_password()
    users = {
        "users": [
            _build_user("demo_admin", "admin", admin_password),
            _build_user("doctor_demo", "user", doctor_password),
        ]
    }
    USERS_PATH.write_text(json.dumps(users, ensure_ascii=False, indent=2), encoding="utf-8")
    if not INITIAL_CREDENTIALS_PATH.exists():
        INITIAL_CREDENTIALS_PATH.write_text(
            "\n".join(
                [
                    "Initial local Demo credentials",
                    "Current login module is for local Demo only and is not suitable for production authentication.",
                    "Please delete or securely store this file after the first demonstration.",
                    "",
                    f"username: demo_admin",
                    f"password: {admin_password}",
                    f"role: admin",
                    "",
                    f"username: doctor_demo",
                    f"password: {doctor_password}",
                    f"role: user",
                    "",
                ]
            ),
            encoding="utf-8",
        )


def load_users() -> List[Dict[str, Any]]:
    generate_initial_users_if_missing()
    if not USERS_PATH.exists():
        return []
    data = json.loads(USERS_PATH.read_text(encoding="utf-8"))
    return data.get("users", [])


def _find_user(username: str) -> Optional[Dict[str, Any]]:
    for user in load_users():
        if user.get("username") == username:
            return user
    return None


def verify_password(username: str, password: str) -> Optional[Dict[str, Any]]:
    user = _find_user(username)
    if not user:
        return None
    expected_hash = str(user.get("password_hash", ""))
    salt = str(user.get("salt", ""))
    iterations = int(user.get("iterations", DEFAULT_ITERATIONS))
    if not expected_hash or not salt:
        return None
    candidate_hash = hash_password(password, salt, iterations)
    if hmac.compare_digest(candidate_hash, expected_hash):
        return {"username": user.get("username", ""), "role": user.get("role", "user")}
    return None


def logout() -> None:
    for key in ["login_status", "current_user", "current_role"]:
        st.session_state.pop(key, None)


def require_login() -> Dict[str, str]:
    """Render login page and stop execution until the user is authenticated."""
    generate_initial_users_if_missing()
    if st.session_state.get("login_status"):
        return {
            "username": st.session_state.get("current_user", ""),
            "role": st.session_state.get("current_role", "user"),
        }

    st.title("AI 医学 SCI 论文辅助生成系统")
    st.caption("请登录后进入论文生成与质量审查 Demo")
    st.warning("当前登录模块仅用于本地 Demo 演示，不适合作为生产环境认证系统。")
    st.info("首次演示账号保存在 config/initial_credentials.txt。演示后请删除或妥善保存该文件。")

    with st.form("local_demo_login_form"):
        username = st.text_input("用户名")
        password = st.text_input("密码", type="password")
        submitted = st.form_submit_button("登录", use_container_width=True)
    if submitted:
        user = verify_password(username.strip(), password)
        if user:
            st.session_state["login_status"] = True
            st.session_state["current_user"] = user["username"]
            st.session_state["current_role"] = user["role"]
            st.rerun()
        st.error("用户名或密码错误")
    st.stop()
