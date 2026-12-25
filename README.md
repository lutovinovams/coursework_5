# Трекер полезных привычек (Atomic Habits Tracker)

Бэкенд-часть SPA веб-приложения для формирования полезных привычек по книге Джеймса Клира «Атомные привычки», реализованная на Django и Django REST Framework с интеграцией рассылки напоминаний через Telegram-бота.

## Стек технологий
* Python 3.14 / Django / Django REST Framework
* SimpleJWT (аутентификация по JWT-токенам)
* Celery + Celery Beat (отложенные и периодические задачи)
* Telegram Bot API (рассылка напоминаний)
* drf-yasg (документация Swagger / Redoc)
* django-cors-headers (настройка CORS)

## Установка и запуск

1. Клонируйте репозиторий и перейдите в директорию проекта:
   ```bash
   git clone https://github.com/lutovinovams/coursework_5
   cd coursework_5
   ```

2. Установите зависимости:
   ```bash
   poetry install
   # или через pip:
   pip install -r requirements.txt
   ```

3. Создайте файл `.env` на основе `.env.template` и заполните переменные окружения (`SECRET_KEY`, `TELEGRAM_BOT_TOKEN`, `CELERY_BROKER_URL`, `CORS_ALLOWED_ORIGINS`).

4. Примените миграции:
   ```bash
   python manage.py migrate
   ```

5. Запустите сервер разработки:
   ```bash
   python manage.py runserver
   ```

6. Запустите Celery Worker и Celery Beat в отдельных терминалах:
   ```bash
   celery -A config worker -l info
   celery -A config beat -l info
   ```

## Документация API и тестирование
* Swagger UI: `http://127.0.0`
* Redoc: `http://127.0.0`
* Запуск тестов и проверка покрытия:
  ```bash
  coverage run --source='.' --omit='*/migrations/*,*/tests.py,manage.py,config/asgi.py,config/wsgi.py' manage.py test
  coverage report
  ```