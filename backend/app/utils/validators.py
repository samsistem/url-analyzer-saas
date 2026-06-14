import re
from urllib.parse import urlparse
from ipaddress import ip_address, IPv4Network
from typing import Tuple
from app.config import get_settings


def validate_url(url: str) -> Tuple[bool, str]:
    if not url:
        return False, "URL cannot be empty"

    url_pattern = re.compile(
        r'^https?://'
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'
        r'localhost|'
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'
        r'(?::\d+)?'
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)

    if not url_pattern.match(url):
        return False, "Invalid URL format"

    if len(url) > 2048:
        return False, "URL too long (max 2048 chars)"

    return True, ""


def is_ssrf_risk(url: str) -> Tuple[bool, str]:
    settings = get_settings()

    if not settings.ssrf_check_enabled:
        return False, ""

    try:
        parsed = urlparse(url)
        hostname = parsed.hostname

        if not hostname:
            return True, "Could not parse hostname"

        # Check for localhost
        if hostname in ("localhost", "127.0.0.1", "[::1]"):
            return True, "Localhost access not allowed"

        # Check for private IP ranges
        blocked_ranges = settings.blocked_ranges
        try:
            ip = ip_address(hostname)
            for blocked in blocked_ranges:
                if blocked.startswith('/'):
                    continue
                try:
                    network = IPv4Network(blocked, strict=False)
                    if ip in network:
                        return True, f"Private IP range blocked: {blocked}"
                except:
                    pass
        except ValueError:
            pass

        return False, ""

    except Exception as e:
        return True, f"URL validation error: {str(e)}"


def extract_domain(url: str) -> str:
    try:
        parsed = urlparse(url)
        domain = parsed.netloc
        # Remove port if present
        if ':' in domain:
            domain = domain.split(':')[0]
        return domain
    except:
        return ""


def is_valid_email(email: str) -> bool:
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None
