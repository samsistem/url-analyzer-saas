import httpx
import time
from typing import Optional, List, Tuple
from urllib.parse import urlparse
from app.config import get_settings
from app.utils.logger import get_logger
from app.utils.validators import is_ssrf_risk, extract_domain
from app.services.redis_cache import redis_cache

settings = get_settings()
logger = get_logger(__name__)


class RedirectStep:
    def __init__(self, status_code: int, url: str, order: int):
        self.status_code = status_code
        self.url = url
        self.order = order

    def to_dict(self):
        return {
            "status_code": self.status_code,
            "url": self.url,
            "order": self.order
        }


class URLAnalyzer:
    def __init__(self):
        self.timeout = settings.request_timeout
        self.max_depth = settings.max_redirect_depth
        self.user_agent = settings.user_agent

    async def analyze(self, url: str) -> dict:
        cache_key = f"url_analysis:{url}"

        # Try cache first
        cached = await redis_cache.get(cache_key)
        if cached:
            logger.info(f"Cache hit for URL: {url}")
            return cached

        # Check SSRF risk
        is_risk, risk_msg = is_ssrf_risk(url)
        if is_risk:
            result = {
                "original_url": url,
                "final_url": None,
                "status_code": None,
                "redirect_chain": [],
                "redirect_count": 0,
                "domain": extract_domain(url),
                "response_time_ms": 0,
                "is_suspicious": True,
                "error_message": f"SSRF Protection: {risk_msg}",
                "title": None
            }
            await redis_cache.set(cache_key, result, ttl=300)
            return result

        # Perform analysis
        result = await self._follow_redirects(url)

        # Cache result
        await redis_cache.set(cache_key, result)

        return result

    async def _follow_redirects(self, url: str) -> dict:
        start_time = time.time()
        redirect_chain: List[RedirectStep] = []
        current_url = url
        status_code = None
        error_message = None
        title = None

        try:
            async with httpx.AsyncClient(
                follow_redirects=False,
                timeout=self.timeout,
                headers={"User-Agent": self.user_agent}
            ) as client:
                for depth in range(self.max_depth):
                    try:
                        response = await client.get(current_url, follow_redirects=False)
                        status_code = response.status_code

                        redirect_step = RedirectStep(
                            status_code=status_code,
                            url=current_url,
                            order=depth
                        )
                        redirect_chain.append(redirect_step)

                        # Extract title if HTML
                        if depth == 0 and "text/html" in response.headers.get("content-type", ""):
                            title = self._extract_title(response.text)

                        # Check for redirects
                        if status_code in (301, 302, 303, 307, 308):
                            location = response.headers.get("location")
                            if not location:
                                break

                            # Resolve relative URLs
                            current_url = self._resolve_url(current_url, location)

                            # SSRF check on redirect target
                            is_risk, _ = is_ssrf_risk(current_url)
                            if is_risk:
                                error_message = "SSRF Protection: Blocked redirect to private IP"
                                break
                        else:
                            break

                    except httpx.TimeoutException:
                        error_message = f"Request timeout after {self.timeout}s"
                        break
                    except httpx.RequestError as e:
                        error_message = f"Request error: {str(e)}"
                        break

        except Exception as e:
            logger.error(f"URL analysis error for {url}: {str(e)}")
            error_message = f"Analysis error: {str(e)}"

        elapsed_ms = (time.time() - start_time) * 1000

        return {
            "original_url": url,
            "final_url": current_url,
            "status_code": status_code,
            "redirect_chain": [step.to_dict() for step in redirect_chain],
            "redirect_count": len(redirect_chain) - 1,
            "domain": extract_domain(current_url),
            "response_time_ms": round(elapsed_ms, 2),
            "is_suspicious": self._check_suspicious(redirect_chain),
            "error_message": error_message,
            "title": title
        }

    def _resolve_url(self, base_url: str, location: str) -> str:
        if location.startswith(("http://", "https://")):
            return location

        base_parsed = urlparse(base_url)
        if location.startswith("/"):
            return f"{base_parsed.scheme}://{base_parsed.netloc}{location}"

        return f"{base_parsed.scheme}://{base_parsed.netloc}/{location}"

    def _extract_title(self, html: str) -> Optional[str]:
        import re
        match = re.search(r"<title[^>]*>([^<]+)</title>", html, re.IGNORECASE)
        return match.group(1) if match else None

    def _check_suspicious(self, chain: List[RedirectStep]) -> bool:
        # Too many redirects
        if len(chain) > 5:
            return True

        domains = set()
        for step in chain:
            domain = extract_domain(step.url)
            domains.add(domain)

        # Multiple different domains
        if len(domains) > 3:
            return True

        return False


analyzer = URLAnalyzer()
