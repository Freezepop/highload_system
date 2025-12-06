from app.store import store
from app.models import UserCreate, UserUpdate, User
import asyncio
from app.utils import logger as audit

async def create_user(u: UserCreate) -> User:
    user = await store.create_user(u)
    # асинхронные фоновые задачи: логирование и нотификация
    asyncio.create_task(audit.enqueue_audit("CREATE", user.id, {"name": user.name}))
    asyncio.create_task(audit.enqueue_notify(user.id, "Welcome!"))
    return user

async def list_users():
    return await store.list_users()

async def get_user(user_id: int):
    return await store.get_user(user_id)

async def update_user(user_id: int, u: UserUpdate):
    updated = await store.update_user(user_id, u)
    if updated:
        asyncio.create_task(audit.enqueue_audit("UPDATE", user_id, u.dict(exclude_unset=True)))
    return updated

async def delete_user(user_id: int):
    ok = await store.delete_user(user_id)
    if ok:
        asyncio.create_task(audit.enqueue_audit("DELETE", user_id))
    return ok
