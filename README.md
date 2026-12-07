# PeriphStore — магазин компьютерной периферии
## Быстрый старт без Docker 

```bash
cp .env.example .env
pip install -r requirements.txt
python seed.py                      # создаёт таблицы, админа и 10 товаров
uvicorn app.main:app --reload       # http://localhost:8000  (фронт), /docs (swagger)
pytest -q
```

Встроенный админ: `admin@periph.local` / `admin1234` (создаётся при старте).


## Через Docker (нужен только Docker Desktop)

```bash
docker compose up --build
# фронт: http://localhost:8000, swagger: http://localhost:8000/docs
```

## Главная цепочка для защиты

1. `POST /api/auth/register` → `POST /api/auth/login` (JWT, лимит 5/мин).
2. Админ: `POST /api/catalog/categories`, `POST /api/catalog/products` (без токена админа — 403).
3. Пользователь: `GET /api/catalog/products`, `POST /api/orders` → Celery пишет подтверждение в `data/notifications.log` (смотреть через `GET /api/notifications/tail`).
4. `POST /api/catalog/products/{id}/reviews` — отзыв.

## Деплой на Railway 

1. Залить проект в GitHub (CI сам прогонит `pytest`).
2. Railway → New Project → Deploy from GitHub; добавить плагины PostgreSQL и Redis.
3. Переменные: `DATABASE_URL` (postgres от Railway), `REDIS_URL`, `CELERY_EAGER=false`, `SECRET_KEY`, `CORS_ORIGINS=https://<ваш-домен>`.
4. Отдельный сервис worker: та же сборка, команда `celery -A app.worker.celery_app.celery worker --loglevel=info`.

## Структура

```
app/main.py                 точка входа, CORS, лимитер, статика
app/core/                   настройки, JWT, роли, rate limit
app/db/                     engine/session, Base
app/modules/auth|каталог... 4 модуля: модели, схемы, роутеры
app/worker/                 celery app + задача уведомления
app/static/                 тёмный фронт (index + css + js)
alembic/                    миграции
tests/test_api.py           сквозной тест: регистрация → RBAC → заказ → отзыв
```
