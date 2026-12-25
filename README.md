# Трекер полезных привычек (Atomic Habits Tracker)

Бэкенд-часть SPA веб-приложения для формирования полезных привычек по книге Джеймса Клира «Атомные привычки». Проект полностью контейнеризирован с помощью Docker Compose и настроен на автоматическое тестирование и деплой через GitHub Actions.

## Архитектура и сервисы (Docker Compose)
Проект состоит из 6 изолированных контейнеров, запускаемых одной командой:
* **`web`** — Django + Django REST Framework под управлением Gunicorn;
* **`db`** — база данных PostgreSQL 16;
* **`redis`** — брокер сообщений и кэш Redis 7;
* **`celery`** — обработчик отложенных задач (отправка напоминаний в Telegram);
* **`celery-beat`** — планировщик периодических задач (запуск проверки привычек каждую минуту);
* **`nginx`** — reverse-proxy сервер для маршрутизации запросов и раздачи статических файлов.

---

## Локальный запуск проекта (одной командой)

### Требования
* Установленные **Docker** и **Docker Compose** (v2+).

### Шаги запуска
1. Клонируйте репозиторий и перейдите в директорию проекта:
   ```bash
   git clone <ссылка_на_репозиторий>
   cd coursework_5
   ```

2. Создайте файл `.env` на основе шаблона `.env.template` и заполните значения переменных окружения:
   ```bash
   cp .env.template .env
   ```
   Основные переменные в `.env`:
   * `SECRET_KEY` — секретный ключ Django;
   * `DEBUG` — режим отладки (`True` для локального запуска, `False` для продакшена);
   * `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST=db`, `POSTGRES_PORT=5432` — параметры подключения к PostgreSQL;
   * `CELERY_BROKER_URL=redis://redis:6379/0`, `CELERY_RESULT_BACKEND=redis://redis:6379/0` — адрес Redis;
   * `TELEGRAM_BOT_TOKEN` — токен Telegram-бота от `@BotFather`;
   * `CORS_ALLOWED_ORIGINS` — список разрешенных доменов для CORS (через запятую).

3. Соберите образы и запустите все сервисы одной командой:
   ```bash
   docker compose up -d --build
   ```
   *(При запуске автоматически применятся миграции базы данных и соберутся статические файлы).*

4. Проверьте работу сервисов:
   * API: `http://localhost/`
   * Документация Swagger UI: `http://localhost/swagger/`
   * Документация Redoc: `http://localhost/redoc/`

---

## Настройка удаленного сервера и CI/CD (GitHub Actions)

### 1. Подготовка удаленного сервера (Ubuntu)
1. Подключитесь к серверу по SSH и установите Docker, Docker Compose и Git:
   ```bash
   ssh <user>@<SERVER_IP>
   sudo apt update && sudo apt install -y git curl
   curl -fsSL https://docker.com -o get-docker.sh && sudo sh get-docker.sh
   ```

2. Сгенерируйте пару SSH-ключей для деплоя из GitHub Actions и добавьте публичный ключ в `authorized_keys`:
   ```bash
   ssh-keygen -t ed25519 -C "github-actions" -f ~/.ssh/github_deploy -N ""
   cat ~/.ssh/github_deploy.pub >> ~/.ssh/authorized_keys
   chmod 600 ~/.ssh/authorized_keys
   ```

3. Клонируйте репозиторий на сервер и создайте рабочий `.env` файл:
   ```bash
   git clone https://github.com/lutovinovams/coursework_5 /root/coursework_5
   cd /root/coursework_5
   cp .env.template .env
   nano .env
   ```

### 2. Настройка GitHub Secrets
В настройках репозитория на GitHub (**Settings -> Secrets and variables -> Actions -> New repository secret**) добавьте секреты:
* `SERVER_HOST` — публичный IP-адрес удаленного сервера;
* `SERVER_USER` — имя пользователя на сервере (например, `root`);
* `SERVER_PORT` — порт SSH (по умолчанию `22`);
* `SSH_PRIVATE_KEY` — содержимое приватного SSH-ключа (`~/.ssh/github_deploy`);
* `PROJECT_PATH` — абсолютный путь к проекту на сервере (например, `/root/coursework_5`).

### 3. Описание пайплайна CI/CD (`.github/workflows/ci-cd.yml`)
При создании `pull_request` или `push` в ветки `develop` и `main` запускаются три последовательных этапа:
1. **`test-and-lint`**: установка зависимостей, проверка оформления кода по стандарту PEP 8 с помощью `flake8` и запуск автотестов с контролем покрытия (`coverage >= 80%`).
2. **`build-docker`**: проверка успешной сборки всех Docker-образов из `docker-compose.yml`.
3. **`deploy`**: при слиянии изменений (`push`) в ветку `develop` выполняется автоматическое подключение к серверу по SSH, обновление кода (`git pull origin develop`), пересборка и перезапуск контейнеров (`docker compose up -d --build`) и очистка устаревших образов (`docker image prune -f`).
