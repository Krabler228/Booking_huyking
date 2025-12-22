Booking HuyKing 🏨
REST API для управления бронированиями отелей на Django REST Framework, развёрнутое в Docker с PostgreSQL и документацией через drf-spectacular.
​

📋 Требования
Docker Desktop (v20.10+) с поддержкой WSL2 на Windows
​

Docker Compose (v2.0+)

Git

Интернет (для скачивания образов при первом запуске)

🚀 Быстрый старт
1. Клонирование репозитория

bash
git clone https://github.com/Krabler228/Booking_huyking.git
cd Booking_huyking
2. Создание .env
bash
cp env.example .env
Основные переменные для Docker:

text
DATABASE_ENGINE=django.db.backends.postgresql
DATABASE_NAME=booking_db
DATABASE_USER=booking_user
DATABASE_PASSWORD=booking_password
DATABASE_HOST=db
DATABASE_PORT=5432

DEBUG=True
DJANGO_SECRET_KEY=dev-only-insecure-key
ALLOWED_HOSTS=127.0.0.1,localhost,0.0.0.0
Для продакшена обязательно поменяй:

text
DEBUG=False
DJANGO_SECRET_KEY=<сильный-секретный-ключ>
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
DATABASE_PASSWORD=<сильный-пароль>
3. Запуск приложения
bash
docker-compose up --build
При первом запуске:

создаётся кластер PostgreSQL и база booking_db;
​

применяются все миграции Django;
​

стартует uvicorn‑сервер на порту 8000.
​

После успешного старта:

Компонент	URL
Swagger UI (API docs)	http://localhost:8000/api/schema/swagger-ui/
OpenAPI схема	http://localhost:8000/api/schema/
Django Admin	http://localhost:8000/admin/
API (префикс)	http://localhost:8000/api/
4. Создание суперпользователя
bash
docker-compose exec web python src/manage.py createsuperuser
Залогинься по адресу http://localhost:8000/admin/.

📁 Структура проекта
text
Booking_huyking/
├── src/
│   ├── manage.py
│   ├── config/
│   │   ├── settings.py       ← настройки Django (читают .env)
│   │   ├── urls.py
│   │   ├── asgi.py
│   │   └── wsgi.py
│   ├── hotel/
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   └── urls.py
│   └── tests/
├── Dockerfile                ← образ web-сервиса (Django + uvicorn)
├── docker-compose.yml        ← оркестрация контейнеров (web + db)
├── pyproject.toml            ← зависимости Python (Poetry)
├── env.example               ← шаблон .env
├── .env                      ← локальные переменные (не коммитить)
└── README.md
📦 Контейнеры
booking_web (Django + Uvicorn)
Образ: python:3.12-slim + зависимости из pyproject.toml.
​

Порт: 8000:8000.

Команда запуска:

text
sh -c "python src/manage.py migrate &&
       PYTHONPATH=/app/src python -m uvicorn config.asgi:application \
         --host 0.0.0.0 --port 8000 --workers 5"
Том: .:/app (код из хоста в контейнер, удобно для разработки).

booking_postgres (PostgreSQL)
Образ: postgres:16.

Порт: 5432:5432.

Том: postgres_data (сохранение данных между перезапусками).
​

Использует POSTGRES_DB, POSTGRES_USER, POSTGRES_PASSWORD из .env (через DATABASE_*).

🛠️ Полезные команды
Управление контейнерами
bash
# Запуск
docker-compose up

# Запуск в фоне
docker-compose up -d

# Остановка (с сохранением данных БД)
docker-compose down

# Полная очистка (с удалением тома postgres_data)
docker-compose down -v

# Пересборка образа после изменений Dockerfile/зависимостей
docker-compose up --build
Django внутри контейнера
bash
# Суперпользователь
docker-compose exec web python src/manage.py createsuperuser

# Миграции
docker-compose exec web python src/manage.py migrate
docker-compose exec web python src/manage.py makemigrations

# Тесты
docker-compose exec web pytest

# Django shell
docker-compose exec web python src/manage.py shell
Логи
bash
# Все сервисы
docker-compose logs

# Один сервис
docker-compose logs web
docker-compose logs db

# Стрим логов
docker-compose logs -f web
Доступ к PostgreSQL
bash
docker-compose exec db psql -U booking_user -d booking_db
# \dt          — список таблиц
# \q           — выход
🔧 Переменные окружения
Переменная	Назначение
DEBUG	Режим отладки Django
DJANGO_SECRET_KEY	Секретный ключ Django
ALLOWED_HOSTS	Разрешённые хосты
DATABASE_ENGINE	Бэкенд БД (django.db.backends.postgresql)
DATABASE_NAME	Имя БД (booking_db)
DATABASE_USER	Пользователь БД (booking_user)
DATABASE_PASSWORD	Пароль БД
DATABASE_HOST	Хост БД (db)
DATABASE_PORT	Порт БД (5432)
(Если у тебя есть дополнительные переменные вроде DJANGO_DB, можно добавить отдельный блок про переключение на SQLite.)

🐛 Частые проблемы
FATAL: password authentication failed for user "booking_user"
Причина: пароль в БД и .env не совпадают. Решение: поправить DATABASE_PASSWORD и выполнить docker-compose down -v && docker-compose up --build.
​

ModuleNotFoundError: No module named 'config'
Причина: uvicorn не видит пакет Django‑проекта. Решение: добавить PYTHONPATH=/app/src перед python -m uvicorn config.asgi:application (уже учтено в текущем docker-compose.yml).
​

API отвечает 404 на /
Это нормально: корневой URL не определён, используй /api/... или Swagger /api/schema/swagger-ui/.
​
