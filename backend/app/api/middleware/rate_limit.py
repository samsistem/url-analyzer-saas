from fastapi import Request, HTTPException, status
from app.services.redis_cache import redis_cache
from app.config import get_settings

settings = get_settings()


async def rate_limit_middleware(request: Request, call_next):
    if not settings.rate_limit_enabled:
        return await call_next(request)

    # Get client IP
    client_ip = request.client.host
    limit_key = f"rate_limit:{client_ip}"

    try:
        # Get current count
        current = await redis_cache.incr(limit_key)

        # Set expiration on first request
        if current == 1:
            await redis_cache.expire(limit_key, 60 * settings.rate_limit_minutes)

        # Check limit
        if current > settings.rate_limit_requests:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded"
            )

        response = await call_next(request)
        response.headers["X-RateLimit-Limit"] = str(settings.rate_limit_requests)
        response.headers["X-RateLimit-Remaining"] = str(
            max(0, settings.rate_limit_requests - current)
        )
        return response

    except HTTPException:
        raise
    except Exception as e:
        # Log error but don't block request
        print(f"Rate limit error: {str(e)}")
        return await call_next(request)
