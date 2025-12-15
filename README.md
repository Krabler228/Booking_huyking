# Booking HuyKing 🏨

REST API для управления бронированиями отелей, развёрнутое в Docker с PostgreSQL.

## 📋 Требования

- **Docker Desktop** (v20.10+) с поддержкой WSL2 для Windows
- **Docker Compose** (v2.0+)
- **Git** (для клонирования репозитория)
- Интернет доступ (для первого запуска: скачивание образов)

## 🚀 Быстрый старт

### 1. Клонирование репозитория

```bash
git clone <URL>
cd Booking_huyking
```

### 2. Создание `.env` файла

Скопируй `.env.example` в `.env`:

```bash
cp .env.example .env
```

**Для локальной разработки `.env` по умолчанию содержит:**
- `DEBUG=True` (включён режим отладки)
- `DJANGO_SECRET_KEY=dev-only-key` (для dev только)
- `POSTGRES_HOST=db` (Docker Compose сервис БД)

**Для продакшена отредактируй `.env`:**
```bash
DEBUG=False
DJANGO_SECRET_KEY=<сгенерированный-секретный-ключ>
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
```

### 3. Запуск приложения

```bash
docker compose up --build
```

После успешного запуска приложение будет доступно по адресам:

| Компонент | URL |
|-----------|-----|
| **Swagger UI (API docs)** | `http://localhost:8000/api/schema/swagger-ui/` |
| **Django Admin** | `http://localhost:8000/admin/` |
| **API** | `http://localhost:8000/api/` |

### 4. Создание суперпользователя (для админки)

```bash
docker compose exec web python src/manage.py createsuperuser
```

Затем зайди в `http://localhost:8000/admin/` и залогинься.

## 📁 Структура проекта

```
Booking_huyking/
├── src/
│   ├── manage.py
│   ├── config/
│   │   ├── settings.py       ← Настройки Django (читает .env)
│   │   ├── urls.py
│   │   └── wsgi.py
│   └── hotel/
│       ├── models.py
│       ├── serializers.py
│       ├── views.py
│       └── urls.py
├── Dockerfile               ← Образ для web-сервиса
├── docker-compose.yml       ← Оркестрация контейнеров
├── pyproject.toml          ← Зависимости Python (Poetry)
├── .env.example            ← Шаблон переменных окружения
├── .env                    ← Локальные переменные (не коммитить!)
└── README.md
```

## 📦 Контейнеры

### `booking_web` (Django)
- Образ: `python:3.12-slim` + зависимости из `pyproject.toml`
- Порт: `8000:8000`
- Команда: миграции + `runserver` для разработки
- Том: `.:/app` (live reload при изменении файлов)

### `booking_postgres` (PostgreSQL)
- Образ: `postgres:16`
- Порт: `5432:5432`
- Том: `postgres_data` (сохранение БД между перезапусками)
- Переменные: `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` (из `.env`)

## 🛠️ Полезные команды

### Управление контейнерами

```bash
# Запустить контейнеры
docker compose up

# Запустить в фоне
docker compose up -d

# Остановить контейнеры (данные БД сохраняются в томе)
docker compose down

# Полная очистка (с удалением томов и образов)
docker compose down -v

# Перестроить образ (после изменений в requirements или Dockerfile)
docker compose up --build
```

### Django команды внутри контейнера

```bash
# Создать суперпользователя
docker compose exec web python src/manage.py createsuperuser

# Применить миграции вручную
docker compose exec web python src/manage.py migrate

# Создать новую миграцию
docker compose exec web python src/manage.py makemigrations

# Запустить тесты (если есть)
docker compose exec web python src/manage.py test

# Интерактивная консоль Django
docker compose exec web python src/manage.py shell
```

### Просмотр логов

```bash
# Логи всех контейнеров
docker compose logs

# Логи конкретного сервиса
docker compose logs web
docker compose logs db

# Логи в реальном времени (like tail -f)
docker compose logs -f web
```

### Доступ в БД

```bash
# Интерактивное подключение к PostgreSQL
docker compose exec db psql -U booking_user -d booking_db

# Примеры SQL команд внутри psql:
# \dt                    — список таблиц
# SELECT * FROM hotel_hotel;  — запрос данных
# \q                     — выход
```

## 🔧 Конфигурация

### Переменные окружения (`.env`)

| Переменная | По умолчанию | Описание |
|-----------|-------------|---------|
| `DEBUG` | `True` | Режим отладки Django |
| `DJANGO_SECRET_KEY` | `dev-only-insecure-key` | Секретный ключ (менять на продакшене!) |
| `ALLOWED_HOSTS` | `127.0.0.1,localhost,0.0.0.0` | Разрешённые хосты |
| `DJANGO_DB` | `postgresql` | Тип БД (`postgresql` или `sqlite`) |
| `POSTGRES_NAME` | `booking_db` | Имя БД |
| `POSTGRES_USER` | `booking_user` | Пользователь БД |
| `POSTGRES_PASSWORD` | `booking_password` | Пароль БД |
| `POSTGRES_HOST` | `db` | Хост БД (название сервиса в Docker Compose) |
| `POSTGRES_PORT` | `5432` | Порт БД |

### Смена БД с PostgreSQL на SQLite

Если нужно разработать без Docker:

1. Отредактируй `.env`:
   ```bash
   DJANGO_DB=sqlite
   ```

2. Перезапусти контейнеры:
   ```bash
   docker compose up --build
   ```

БД автоматически переключится на `db.sqlite3`.

## 🚢 Деплой на продакшен

### Предпродакшн чеклист

1. **Отредактируй `.env`:**
   ```bash
   DEBUG=False
   DJANGO_SECRET_KEY=<новый-генерированный-ключ>
   ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
   POSTGRES_PASSWORD=<сильный-пароль>
   ```

2. **Измени команду запуска в `docker-compose.yml`** (опционально, для Gunicorn):
   Раскомментируй строку:
   ```yaml
   # command: gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 4
   ```

3. **Собери и отправь образ в реестр** (Docker Hub, GitHub Container Registry и т.д.):
   ```bash
   docker login
   docker tag booking_huyking-web:latest username/booking_huyking-web:latest
   docker push username/booking_huyking-web:latest
   ```

4. **Развёрнешь на сервере** (например, с помощью `docker-compose` или Kubernetes).

## 🐛 Решение проблем

### Ошибка: `connection refused` при подключении к БД
**Причина:** Контейнер `db` ещё не полностью поднялся.
**Решение:**
```bash
docker compose down
docker compose up --build
```

### Ошибка: `port 5432 already in use`
**Причина:** Другой сервис уже использует порт 5432.
**Решение:** Либо останови его, либо измени порт в `docker-compose.yml`:
```yaml
ports:
  - "5433:5432"  # Host port: container port
```

### Ошибка: `ModuleNotFoundError: No module named 'hotel'`
**Причина:** `hotel` приложение не добавлено в `INSTALLED_APPS` или `PYTHONPATH`.
**Решение:** Убедись, что в `src/` есть папка `hotel/` с `__init__.py`.

### Миграции не применяются
**Причение:** Может быть ошибка в миграции или БД.
**Решение:**
```bash
docker compose exec web python src/manage.py migrate --fake-initial
```
(используй только если уверен!)

## 📝 Примеры API запросов

### Через Swagger UI (рекомендуется)
Открой `http://localhost:8000/api/schema/swagger-ui/` и используй интерактивный интерфейс.

### Через curl

```bash
# GET: Список отелей
curl http://localhost:8000/api/hotels/

# POST: Создание отеля
curl -X POST http://localhost:8000/api/hotels/ \
  -H "Content-Type: application/json" \
  -d '{"name": "My Hotel", "city": "Moscow"}'

# GET: Деталь отеля
curl http://localhost:8000/api/hotels/1/

# PUT: Обновление отеля
curl -X PUT http://localhost:8000/api/hotels/1/ \
  -H "Content-Type: application/json" \
  -d '{"name": "Updated Hotel"}'

# DELETE: Удаление отеля
curl -X DELETE http://localhost:8000/api/hotels/1/
```

## 📚 Документация

- [Django Documentation](https://docs.djangoproject.com/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Docker Documentation](https://docs.docker.com/)

## 👤 Автор

Denis

## 📄 Лицензия

MIT License (или укажи свою)

---

**Последнее обновление:** 15 декабря 2025
**Версия:** 1.0.0
