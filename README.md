# Python Users Microservice

Запуск локально:
1. Собрать и запустить через docker-compose:
   docker-compose up --build

2. Ручной запуск без Docker:
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   uvicorn app.main:app --host 0.0.0.0 --port 8080 --workers 8

API:
- GET  /api/users
- GET  /api/users/{id}
- POST /api/users
- PUT  /api/users/{id}
- DELETE /api/users/{id}
- GET  /metrics
- GET  /health

Примеры load-testing (wrk):
wrk -t12 -c500 -d60s http://localhost:8080/api/users

Rate limit: глобально 1000 requests/sec, burst 5000.
Метрики Prometheus: http://localhost:8080/metrics
Audit log: ./audit.log
