"""Tests for config validator."""

from pathlib import Path
from snowconf_check.validator import validate_config, _validate_profile


def test_valid_oauth_profile():
    result = _validate_profile("test", {
        "account": "myorg-myaccount",
        "user": "testuser",
        "authenticator": "oauth_authorization_code",
    })
    assert result["valid"] is True
    assert len(result["issues"]) == 0


def test_missing_required_fields():
    result = _validate_profile("test", {
        "authenticator": "snowflake",
    })
    assert result["valid"] is False
    assert any("account" in i for i in result["issues"])
    assert any("user" in i for i in result["issues"])


def test_legacy_locator_format():
    result = _validate_profile("test", {
        "account": "xy12345.us-east-1.aws",
        "user": "testuser",
    })
    assert result["valid"] is True


def test_password_required_for_snowflake_auth():
    result = _validate_profile("test", {
        "account": "myorg-myaccount",
        "user": "testuser",
        "authenticator": "snowflake",
    })
    assert result["valid"] is False
    assert any("password" in i for i in result["issues"])
