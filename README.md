
# HabitTracker

HabitTracker — backend-приложение для отслеживания полезных привычек, разработанное на Python, Django и Django REST Framework.

Проект основан на концепции формирования полезных привычек, описанной в книге Джеймса Клира «Атомные привычки».

Пользователи могут создавать привычки, управлять расписанием их выполнения, просматривать публичные привычки других пользователей и получать автоматические напоминания через Telegram.

## Возможности проекта

- Регистрация новых пользователей.
- JWT-авторизация с использованием access и refresh токенов.
- Создание, просмотр, редактирование и удаление привычек.
- Разграничение доступа к привычкам пользователей.
- Просмотр публичных привычек.
- Пагинация списков по 5 привычек.
- Валидация правил формирования привычек.
- Настройка периодичности выполнения от 1 до 7 дней.
- Автоматические напоминания через Telegram.
- Фоновые задачи Celery и расписание Celery Beat.
- Защита от повторной отправки напоминаний.
- Настройка CORS для взаимодействия с фронтендом.
- Интерактивная документация Swagger UI и ReDoc.
- Автоматические тесты Django.

## Используемые технологии

- Python 3.14
- Django
- Django REST Framework
- Simple JWT
- Celery
- Kombu (filesystem transport)
- SQLite
- Telegram Bot API
- django-cors-headers
- drf-spectacular
- python-dotenv
- Requests
- Coverage.py
- Black, isort, Flake8

## Структура проекта

```text
HabitTracker/
├── config/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── celery.py
│   ├── asgi.py
│   └── wsgi.py
│
├── users/
│   ├── migrations/
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   └── tests.py
│
├── habits/
│   ├── migrations/
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   ├── tests.py
│   └── test_api.py
│
├── notifications/
│   ├── management/
│   │   └── commands/
│   │       └── send_reminders.py
│   ├── migrations/
│   ├── models.py
│   ├── services.py
│   ├── tasks.py
│   └── tests.py
│
├── .env.template
├── .gitignore
├── README.md
├── requirements.txt
├── pyproject.toml
├── schema.yml
└── manage.py
```

## Модель привычки

Каждая привычка содержит следующие поля:

| Поле | Описание |
|---|---|
| user | Создатель привычки |
| place | Место выполнения |
| time | Время выполнения |
| action | Действие |
| is_pleasant | Признак приятной привычки |
| related_habit | Связанная приятная привычка |
| periodicity | Периодичность в днях |
| start_date | Дата начала привычки |
| reward | Вознаграждение |
| duration | Продолжительность в секундах |
| is_public | Признак публичности |

### Правила валидации

- Нельзя одновременно указывать вознаграждение и связанную привычку.
- Продолжительность выполнения не должна превышать 120 секунд.
- Связанная привычка обязательно должна иметь признак приятной.
- Приятная привычка не может иметь вознаграждение или связанную привычку.
- Периодичность выполнения должна составлять от 1 до 7 дней.

## Установка и запуск

### 1. Клонирование репозитория

```bash
git clone https://github.com/Gellert96/HabitTracker.git
cd HabitTracker
```

Замените `USERNAME` на имя владельца репозитория.

### 2. Создание виртуального окружения

```powershell
python -m venv .venv
```

### 3. Активация окружения

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux / macOS:

```bash
source .venv/bin/activate
```

### 4. Установка зависимостей

```bash
python -m pip install -r requirements.txt
```

### 5. Настройка переменных окружения

Создайте `.env` на основе `.env.template`.

Для Windows PowerShell:

```powershell
Copy-Item .env.template .env
```

Пример содержимого:

```dotenv
DJANGO_SECRET_KEY=replace-with-your-own-secret-key
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost

TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=your_telegram_chat_id

CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

Для генерации собственного SECRET_KEY можно выполнить:

```powershell
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Настоящие секретные ключи и токены нельзя публиковать в GitHub.

### 6. Применение миграций

```powershell
python manage.py migrate
```

### 7. Создание суперпользователя

```powershell
python manage.py createsuperuser
```

### 8. Запуск Django

```powershell
python manage.py runserver
```

После запуска приложение доступно по адресу:

http://127.0.0.1:8000/

Административная панель:

http://127.0.0.1:8000/admin/

## REST API

Все основные эндпоинты реализованы с использованием Django REST Framework.

| Метод | Эндпоинт | Назначение |
|---|---|---|
| POST | /api/register/ | Регистрация пользователя |
| POST | /api/token/ | Получение JWT-токенов |
| POST | /api/token/refresh/ | Обновление access-токена |
| GET | /api/habits/ | Список собственных привычек |
| POST | /api/habits/ | Создание привычки |
| GET | /api/habits/{id}/ | Получение привычки |
| PUT | /api/habits/{id}/ | Полное обновление привычки |
| PATCH | /api/habits/{id}/ | Частичное обновление |
| DELETE | /api/habits/{id}/ | Удаление привычки |
| GET | /api/habits/public/ | Список публичных привычек |

### Права доступа

- Регистрация доступна без авторизации.
- Для работы с привычками необходима авторизация.
- Пользователь может изменять и удалять только свои привычки.
- Публичные привычки других пользователей доступны для просмотра через отдельный эндпоинт.
- Изменение или удаление чужих привычек запрещено.

### JWT-авторизация

Для получения токенов необходимо отправить POST-запрос:

```http
POST /api/token/
Content-Type: application/json
```

Пример тела запроса:

```json
{
    "username": "testuser",
    "password": "your_password"
}
```

Сервер возвращает access и refresh токены.

При обращении к защищённым эндпоинтам передайте access-токен:

```http
Authorization: Bearer <access_token>
```

## Пагинация

В проекте используется LimitOffsetPagination.

По умолчанию возвращается 5 привычек на страницу.

Пример запроса:

```http
GET /api/habits/?limit=5&offset=0
```

Ответ содержит поля:

```json
{
    "count": 12,
    "next": "http://127.0.0.1:8000/api/habits/?limit=5&offset=5",
    "previous": null,
    "results": []
}
```

Поле `results` содержит привычки текущей страницы. Здесь приведён сокращённый пример структуры ответа.

## Telegram-уведомления

HabitTracker отправляет напоминания пользователям через Telegram Bot API.

Для получения уведомлений необходимо:

1. Создать бота через @BotFather.
2. Добавить токен в `.env`.
3. Начать диалог с созданным ботом.
4. Указать Telegram Chat ID в профиле пользователя.
5. Запустить Celery Worker и Celery Beat.

Уведомления содержат название привычки, место и время выполнения.

### Ручная проверка уведомлений

```powershell
python manage.py send_reminders
```

Команда проверяет привычки, запланированные на текущую минуту.

### Celery

Для фонового выполнения используется Celery.

В локальной учебной конфигурации используется файловый брокер Kombu, не требующий Redis и Docker.

Перед запуском необходимо создать рабочие каталоги:

```powershell
New-Item -ItemType Directory -Force -Path celery_broker/queue, celery_broker/processed, celery_broker/control | Out-Null
```

#### Запуск Celery Worker

В отдельном терминале:

```powershell
python -m celery -A config worker --loglevel=info --pool=solo
```

#### Запуск Celery Beat

В другом терминале:

```powershell
python -m celery -A config beat --loglevel=info
```

Celery Beat создаёт задачу проверки напоминаний каждые 60 секунд.

Celery Worker получает задачи из брокера и выполняет их.

Для корректной работы оба процесса должны оставаться запущенными.

Файловый брокер и запуск Celery на Windows используются только для локальной учебной демонстрации. Для промышленного развёртывания рекомендуется поддерживаемая среда Linux и полноценный брокер задач, например Redis или RabbitMQ.

## Периодичность привычек

Каждая привычка имеет дату начала и периодичность выполнения.

Допустимый интервал — от 1 до 7 дней.

Например, при периодичности 3 дня и дате начала 27 ноября 2026 года напоминания запланированы на:

- 27 ноября
- 30 ноября
- 3 декабря
- 6 декабря

Для предотвращения повторных отправок используется модель ReminderLog, сохраняющая информацию о напоминаниях.

## CORS

Для взаимодействия с отдельным фронтендом подключена библиотека django-cors-headers.

Разрешённые источники задаются через переменную:

```dotenv
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

При развёртывании приложения необходимо указать реальные адреса фронтенда.

## Документация API

Для автоматической генерации OpenAPI-схемы используется drf-spectacular.

Swagger UI:

http://127.0.0.1:8000/api/docs/

ReDoc:

http://127.0.0.1:8000/api/redoc/

OpenAPI-схема:

http://127.0.0.1:8000/api/schema/

Для генерации схемы:

```powershell
python manage.py spectacular --validate --file schema.yml
```

## Тестирование

В проекте реализованы автоматические тесты для проверки:

- Моделей привычек.
- Валидаторов.
- CRUD-операций.
- Прав доступа.
- Регистрации пользователей.
- JWT-авторизации.
- Пагинации.
- Публичных привычек.
- Telegram-напоминаний.
- Периодичности уведомлений.

Запуск тестов:

```powershell
python manage.py test
```

На момент подготовки документации все 22 теста успешно проходили.

### Покрытие тестами

Для измерения покрытия используется Coverage.py.

Запуск:

```powershell
python -m coverage run --source=users,habits,notifications manage.py test
```

Просмотр отчёта:

```powershell
python -m coverage report -m
```

Генерация HTML-отчёта:

```powershell
python -m coverage html
```

Результат измерения покрытия приложений:

**94%**

Минимальное требование курсовой — 80%.

## Качество кода

Для соблюдения PEP 8 используются Black, isort и Flake8.

Проверка Flake8:

```powershell
python -m flake8 users habits notifications config --max-line-length=88 --exclude=migrations,__pycache__
```

Проверка Black:

```powershell
python -m black --check users habits notifications config
```

Проверка isort:

```powershell
python -m isort --check-only --profile black users habits notifications config
```

## Безопасность

- Секретные данные хранятся в `.env`.
- `.env` исключён из Git.
- JWT используется для авторизации API.
- Доступ к пользовательским привычкам ограничен.
- Пароли хранятся с использованием механизмов хеширования Django.
- CORS настроен для разрешённых источников.
- Локальная база SQLite не публикуется в репозитории.

Для промышленной эксплуатации необходимы дополнительные настройки безопасности, включая HTTPS, корректные ALLOWED_HOSTS и отключённый DEBUG.

## Автор

**Grigory Chushenok**

Учебный проект в рамках курса по Python и Django.
