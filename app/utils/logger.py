import asyncio
import json
import time
from typing import Dict, Any

_audit_queue: "asyncio.Queue[Dict[str, Any]]" = asyncio.Queue()
_notify_queue: "asyncio.Queue[Dict[str, Any]]" = asyncio.Queue()
_worker_started = False

AUDIT_LOG_PATH = "audit.log"

async def _audit_worker():
    # Пишем в файл последовательно (sync I/O внутри run_in_executor)
    loop = asyncio.get_running_loop()
    while True:
        item = await _audit_queue.get()
        line = json.dumps(item, default=str) + "\n"
        await loop.run_in_executor(None, _write_line, AUDIT_LOG_PATH, line)
        _audit_queue.task_done()

def _write_line(path: str, line: str):
    with open(path, "a", encoding="utf-8") as f:
        f.write(line)

async def _notify_worker():
    # Здесь может быть интеграция с SMTP / webhook / kafka — сейчас просто имитация задержки
    while True:
        item = await _notify_queue.get()
        # имитация отправки, без блокировки event loop
        await asyncio.sleep(0.01)
        # можно записать в лог или stdout — для простоты не делаем лишних действий
        _notify_queue.task_done()

def start_workers_if_needed(loop: asyncio.AbstractEventLoop):
    global _worker_started
    if _worker_started:
        return
    _worker_started = True
    loop.create_task(_audit_worker())
    loop.create_task(_notify_worker())

async def enqueue_audit(action: str, user_id: int, extra: dict = None):
    item = {
        "ts": time.time(),
        "action": action,
        "user_id": user_id,
        "extra": extra or {}
    }
    await _audit_queue.put(item)

async def enqueue_notify(user_id: int, message: str):
    item = {"ts": time.time(), "user_id": user_id, "msg": message}
    await _notify_queue.put(item)
