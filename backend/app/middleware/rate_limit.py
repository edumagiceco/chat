"""
Rate limiting middleware for FastAPI
T066: Rate limiting (60 requests/minute per IP)
"""
from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from collections import defaultdict
from datetime import datetime, timedelta
import asyncio


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Simple in-memory rate limiter

    Limits: 60 requests per minute per IP address

    Note: For production with multiple workers/servers, use Redis-based rate limiting
    """

    def __init__(self, app, calls: int = 60, period: int = 60):
        super().__init__(app)
        self.calls = calls  # Max calls allowed
        self.period = period  # Time period in seconds
        self.clients = defaultdict(list)  # IP -> list of request timestamps
        self.lock = asyncio.Lock()

    async def dispatch(self, request: Request, call_next):
        # Get client IP
        client_ip = request.client.host

        # Skip rate limiting for health check endpoint
        if request.url.path == "/health":
            return await call_next(request)

        async with self.lock:
            now = datetime.now()

            # Clean up old timestamps (older than period)
            cutoff = now - timedelta(seconds=self.period)
            self.clients[client_ip] = [
                ts for ts in self.clients[client_ip]
                if ts > cutoff
            ]

            # Check if rate limit exceeded
            if len(self.clients[client_ip]) >= self.calls:
                raise HTTPException(
                    status_code=429,
                    detail={
                        "code": "RATE_LIMIT_EXCEEDED",
                        "message": f"Rate limit exceeded. Max {self.calls} requests per {self.period} seconds.",
                        "retryable": True,
                        "retry_after": self.period
                    }
                )

            # Add current timestamp
            self.clients[client_ip].append(now)

        # Process request
        response = await call_next(request)

        # Add rate limit headers
        async with self.lock:
            remaining = self.calls - len(self.clients[client_ip])
            response.headers["X-RateLimit-Limit"] = str(self.calls)
            response.headers["X-RateLimit-Remaining"] = str(max(0, remaining))
            response.headers["X-RateLimit-Reset"] = str(int((now + timedelta(seconds=self.period)).timestamp()))

        return response


def cleanup_old_entries(clients: dict, period: int):
    """
    Periodic cleanup of old entries to prevent memory leak
    Should be called in a background task
    """
    now = datetime.now()
    cutoff = now - timedelta(seconds=period * 2)  # Keep 2x period for safety

    for ip in list(clients.keys()):
        clients[ip] = [ts for ts in clients[ip] if ts > cutoff]
        if not clients[ip]:
            del clients[ip]
