from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from backend.database import Base, engine
from backend.api import users, access

REQUEST_COUNT = Counter(
    "trustme_http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint"],
)
REQUEST_LATENCY = Histogram(
    "trustme_http_request_latency_seconds",
    "HTTP request latency",
    ["endpoint"],
)

app = FastAPI(title="TrustMe Zero-Trust Infra")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_headers=["*"],
    allow_methods=["*"],
)


@app.middleware("http")
async def metrics_middleware(request, call_next):
    endpoint = request.url.path
    method = request.method
    with REQUEST_LATENCY.labels(endpoint=endpoint).time():
        response = await call_next(request)
    REQUEST_COUNT.labels(method=method, endpoint=endpoint).inc()
    return response


@app.on_event("startup")
async def startup():
    Base.metadata.create_all(bind=engine)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/metrics")
async def metrics():
    return PlainTextResponse(generate_latest(), media_type=CONTENT_TYPE_LATEST)


app.include_router(users.router)
app.include_router(access.router)

