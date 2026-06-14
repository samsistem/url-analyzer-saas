import time
import uuid
from fastapi import Request
from app.utils.logger import get_logger

logger = get_logger(__name__)


async def logging_middleware(request: Request, call_next):
    request.state.request_id = str(uuid.uuid4())
    request_id = request.state.request_id

    start_time = time.time()
    client_ip = request.client.host

    logger.info(
        f"Incoming request: {request.method} {request.url.path}",
        extra={"request_id": request_id}
    )

    try:
        response = await call_next(request)
        process_time = time.time() - start_time

        logger.info(
            f"Request completed: {request.method} {request.url.path} - "
            f"Status: {response.status_code} - Time: {process_time:.3f}s",
            extra={"request_id": request_id}
        )

        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time"] = str(process_time)

        return response

    except Exception as e:
        process_time = time.time() - start_time
        logger.error(
            f"Request error: {request.method} {request.url.path} - {str(e)}",
            extra={"request_id": request_id}
        )
        raise
