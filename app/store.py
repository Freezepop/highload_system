import asyncio
from typing import Dict, Optional, List
from app.models import User, UserCreate, UserUpdate

class UserStore:
    def __init__(self):
        self._lock = asyncio.Lock()
        self._data: Dict[int, User] = {}
        self._next_id = 1

    async def list_users(self) -> List[User]:
        async with self._lock:
            return list(self._data.values())

    async def get_user(self, user_id: int) -> Optional[User]:
        async with self._lock:
            return self._data.get(user_id)

    async def create_user(self, u: UserCreate) -> User:
        async with self._lock:
            uid = self._next_id
            self._next_id += 1
            user = User(id=uid, name=u.name, email=u.email)
            self._data[uid] = user
            return user

    async def update_user(self, user_id: int, u: UserUpdate) -> Optional[User]:
        async with self._lock:
            existing = self._data.get(user_id)
            if existing is None:
                return None
            updated = existing.copy(update=u.dict(exclude_unset=True))
            self._data[user_id] = updated
            return updated

    async def delete_user(self, user_id: int) -> bool:
        async with self._lock:
            return self._data.pop(user_id, None) is not None

# single-store instance for app import
store = UserStore()
