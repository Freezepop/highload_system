import uvicorn
from fastapi import FastAPI, HTTPException, Request, Response, status
from fastapi.responses import JSONResponse
from typing import List
from app.models import UserCreate, UserUpdate, User
from app.services import create_user, list_users, get_user, update_user, delete_user
from app.utils.logger import start_workers_if_needed
from app.utils.rate_limiter import global_bucket
from app.metrics import metrics_middleware, metrics_endpoint
from fastapi import UploadFile, File
from app.minio_service import upload_avatar, download_avatar, delete_avatar, ensure_bucket

import asyncio
import time

app = FastAPI(title="Users microservice (Python)")

# старт background workers при старте приложения
@app.on_event("startup")
async def startup_event():
    loop = asyncio.get_running_loop()
    start_workers_if_needed(loop)
    await ensure_bucket()

# Rate-limit middleware
@app.middleware("http")
async def rate_limit_mw(request: Request, call_next):
    ok = await global_bucket.consume(1.0)
    if not ok:
        return JSONResponse(status_code=status.HTTP_429_TOO_MANY_REQUESTS, content={"detail": "Too Many Requests"})
    return await call_next(request)

# Metrics middleware
@app.middleware("http")
async def prometheus_mw(request: Request, call_next):
    return await metrics_middleware(request, call_next)

# CRUD endpoints
@app.get("/api/users", response_model=List[User])
async def api_list_users():
    return await list_users()

@app.get("/api/users/{user_id}", response_model=User)
async def api_get_user(user_id: int):
    u = await get_user(user_id)
    if not u:
        raise HTTPException(status_code=404, detail="User not found")
    return u

@app.post("/api/users", response_model=User, status_code=201)
async def api_create_user(payload: UserCreate):
    user = await create_user(payload)
    return user

@app.put("/api/users/{user_id}", response_model=User)
async def api_update_user(user_id: int, payload: UserUpdate):
    u = await update_user(user_id, payload)
    if not u:
        raise HTTPException(status_code=404, detail="User not found")
    return u

@app.delete("/api/users/{user_id}", status_code=204)
async def api_delete_user(user_id: int):
    ok = await delete_user(user_id)
    if not ok:
        raise HTTPException(status_code=404, detail="User not found")
    return Response(status_code=204)

# Prometheus metrics endpoint
@app.get("/metrics")
async def metrics():
    return metrics_endpoint()

# Simple health
@app.get("/health")
async def health():
    return {"status": "ok", "ts": time.time()}


@app.post("/api/users/{user_id}/avatar")
async def api_upload_avatar(user_id: int, file: UploadFile = File(...)):
    data = await file.read()
    await upload_avatar(user_id, data, file.content_type)
    return {"status": "uploaded", "user_id": user_id}


@app.get("/api/users/{user_id}/avatar")
async def api_get_avatar(user_id: int):
    data = await download_avatar(user_id)
    if data is None:
        raise HTTPException(status_code=404, detail="Avatar not found")
    return Response(content=data, media_type="application/octet-stream")


@app.delete("/api/users/{user_id}/avatar")
async def api_delete_avatar(user_id: int):
    await delete_avatar(user_id)
    return {"status": "deleted"}


if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8080, reload=True)
