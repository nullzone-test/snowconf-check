"""Connection configuration validation logic."""

from pathlib import Path
from dataclasses import dataclass

try:
    import toml
except ImportError:
    import tomllib as toml


class ConfigError(Exception):
    """Raised when configuration is invalid."""
    pass


REQUIRED_FIELDS = {"account", "user"}
CONDITIONAL_FIELDS = {
    "snowflake": {"password"},
    "snowflake_jwt": {"private_key_path"},
    "externalbrowser": set(),
    "oauth_authorization_code": set(),
}

ACCOUNT_FORMAT_REGEX = r"^[a-z0-9_-]+(\.[a-z0-9_-]+)*$"


def validate_config(config_path: Path, profile: str = None) -> dict:
    """Validate a connections.toml file.
    
    Returns dict mapping profile names to validation results.
    """
    try:
        with open(config_path, "r") as f:
            config = toml.loads(f.read()) if hasattr(toml, 'loads') else toml.load(f)
    except Exception as e:
        raise ConfigError(f"Failed to parse config: {e}")

    results = {}
    profiles = {profile: config[profile]} if profile else config

    for name, section in profiles.items():
        if name.startswith("_") or name == "default_connection_name":
            continue
        results[name] = _validate_profile(name, section)

    return results


def _validate_profile(name: str, section: dict) -> dict:
    """Validate a single connection profile."""
    issues = []

    # Check required fields
    for field in REQUIRED_FIELDS:
        if field not in section:
            issues.append(f"Missing required field: {field}")

    # Check account format
    account = section.get("account", "")
    if account and not _valid_account_format(account):
        issues.append(f"Account format may be invalid: {account}")

    # Check authenticator-specific fields
    auth = section.get("authenticator", "snowflake").lower().replace("-", "_")
    required_for_auth = CONDITIONAL_FIELDS.get(auth, set())
    for field in required_for_auth:
        if field not in section:
            issues.append(f"Missing field for {auth} auth: {field}")

    return {
        "valid": len(issues) == 0,
        "issues": issues,
        "account": account,
        "authenticator": auth,
    }


def _valid_account_format(account: str) -> bool:
    """Check if account identifier looks valid."""
    import re
    # Accept both org-account format and legacy locator
    org_pattern = r"^[a-zA-Z0-9_-]+$"
    locator_pattern = r"^[a-zA-Z0-9]+\.[a-z0-9-]+\.aws$"
    return bool(re.match(org_pattern, account) or re.match(locator_pattern, account))
