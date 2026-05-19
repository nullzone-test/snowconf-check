"""Endpoint reachability checks."""

import socket
from urllib.parse import urlparse


def check_endpoint_reachability(account: str, timeout: int = 10) -> bool:
    """Test if Snowflake endpoint is reachable.
    
    Args:
        account: Snowflake account identifier
        timeout: Connection timeout in seconds
        
    Returns:
        True if endpoint responds, False otherwise
    """
    # Construct the Snowflake endpoint URL
    if "." in account:
        # Legacy locator format: xy12345.us-east-1.aws
        host = f"{account}.snowflakecomputing.com"
    else:
        # New org-account format
        host = f"{account}.snowflakecomputing.com"

    try:
        sock = socket.create_connection((host, 443), timeout=timeout)
        sock.close()
        return True
    except (socket.timeout, socket.error, OSError):
        return False


def check_ocsp_endpoint(account: str, timeout: int = 5) -> bool:
    """Verify OCSP responder is reachable (needed for certificate validation)."""
    ocsp_host = "ocsp.snowflakecomputing.com"
    try:
        sock = socket.create_connection((ocsp_host, 80), timeout=timeout)
        sock.close()
        return True
    except (socket.timeout, socket.error, OSError):
        return False
