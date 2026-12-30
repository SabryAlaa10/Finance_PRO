"""Login credentials come from Streamlit secrets or environment variables, never from code."""
import hmac
import os

import streamlit as st


def _get(name, env_name):
    try:
        value = st.secrets.get("auth", {}).get(name)
    except Exception:  # no secrets.toml present
        value = None
    return value or os.environ.get(env_name)


def credentials_configured():
    return bool(_get("username", "APP_USERNAME") and _get("password", "APP_PASSWORD"))


def check_login(username, password):
    """Constant-time check. Always fails when no credentials are configured."""
    expected_user = _get("username", "APP_USERNAME")
    expected_password = _get("password", "APP_PASSWORD")
    if not expected_user or not expected_password:
        return False
    user_ok = hmac.compare_digest(username.encode(), str(expected_user).encode())
    password_ok = hmac.compare_digest(password.encode(), str(expected_password).encode())
    return user_ok and password_ok
