from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from starlette.requests import Request
from starlette.responses import Response
import time

# метрики
HTTP_REQUESTS = Counter(
    "http_requests_total", "Total number of HTTP requests", ["method", "endpoint"]
)
HTTP_DURATION = Histogram(
    "http_request_duration_seconds", "Request duration in seconds", ["method", "endpoint"]
)
HTTP_EXCEPTIONS = Counter(
    "http_exceptions_total", "Number of exceptions", ["method", "endpoint"]
)

async def metrics_middleware(request: Request, call_next):
    start = time.monotonic()
    path = request.url.path
    method = request.method
    try:
        resp = await call_next(request)
        return resp
    except Exception:
        HTTP_EXCEPTIONS.labels(method=method, endpoint=path).inc()
        raise
    finally:
        duration = time.monotonic() - start
        HTTP_REQUESTS.labels(method=method, endpoint=path).inc()
        HTTP_DURATION.labels(method=method, endpoint=path).observe(duration)

def metrics_endpoint():
    data = generate_latest()
    return Response(content=data, media_type=CONTENT_TYPE_LATEST)
