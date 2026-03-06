from starlette.middleware.base import BaseHTTPMiddleware
from app.core.logging import logger

class LoggingMiddleware(BaseHTTPMiddleware):

    async def dispatch(self, request, call_next):
        logger.info("Request received", path=request.url.path)
        response = await call_next(request)
        return response
