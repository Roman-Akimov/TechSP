# Лабораторная работа №5 — контейнеризация и развёртывание распределённой системы

## 1. Цель работы

Развернуть многокомпонентное приложение онлайн-библиотеки «ЧитайГород» в отдельных Docker-контейнерах и настроить их взаимодействие с помощью Docker Compose.

## 2. Состав системы

| Сервис | Контейнерная роль | Внутренний порт | Назначение |
|---|---|---:|---|
| `db` | PostgreSQL 16 | 5432 | Хранение данных приложения |
| `api` | FastAPI + Gunicorn/Uvicorn | 8000 | REST API, миграции Alembic, работа с БД |
| `grpc` | gRPC | 50051 | Сервис рекомендаций книг |
| `rabbitmq` | RabbitMQ Management | 5672, 15672 | Брокер событий и веб-панель |
| `notification` | Python WebSocket | 8001 | Получение событий RabbitMQ и отправка уведомлений клиентам |
| `nginx` | Nginx | 80 | Статические страницы, проксирование REST API и WebSocket |

Все контейнеры подключены к пользовательской сети `library_network` с драйвером `bridge`. Внутри сети сервисы обращаются друг к другу по DNS-именам Compose-сервисов: `db`, `grpc`, `rabbitmq`, `notification`, `api`. Внутри контейнера `localhost` обозначает только этот же контейнер.

## 3. Структура контейнеризации

- `Dockerfile` — общий образ Python-приложения для API и gRPC-Service. В образ копируются только необходимые каталоги и файлы.
- `notification_service/Dockerfile` — отдельный образ Notification Service.
- `docker-compose.yml` — описание всех сервисов, портов, сети, томов, переменных окружения, проверок готовности и порядка запуска.
- `.env` — локальные значения конфигурации и пароли. Файл исключён из Git и Docker build context.
- `.env.example` — шаблон переменных окружения без рабочих секретов.
- `nginx/nginx.conf` — маршрутизация запросов к API и WebSocket, раздача статических файлов.

## 4. Запуск системы

Требуется установленный Docker Desktop (Windows/macOS) или Docker Engine и Docker Compose plugin (Linux).

В корне проекта выполнить одну команду:

```bash
docker compose up
```

Compose соберёт образы, создаст сеть и тома, запустит PostgreSQL и RabbitMQ, дождётся их healthcheck, запустит gRPC и Notification Service, затем применит миграции Alembic и запустит API. После проверки API и Notification Service запустится Nginx.

Для принудительной пересборки образов используйте `docker compose up --build`. Запуск в фоне:

```bash
docker compose up -d
```

Если `.env` отсутствует, создать его из `.env.example` и заменить демонстрационные значения:

```bash
cp .env.example .env
```

В PowerShell:

```powershell
Copy-Item .env.example .env
```

## 5. Адреса и порты

| Назначение | Адрес с компьютера-хоста |
|---|---|
| Swagger REST API напрямую | http://localhost:8000/docs |
| REST API через Nginx | http://localhost/docs |
| Главная страница | http://localhost/ |
| Страница WebSocket-уведомлений | http://localhost/notifications.html |
| WebSocket напрямую | `ws://localhost:8001/ws/{user_id}` |
| WebSocket через Nginx | `ws://localhost/notify-ws/{user_id}` |
| RabbitMQ Management UI | http://localhost:15672 |
| PostgreSQL | `localhost:5433` |

Порт `50051` gRPC не опубликован на хост: он доступен API внутри сети по адресу `grpc:50051`. Аналогично API и Notification Service используют внутренние адреса сервисов. Публикация порта наружу нужна только для доступа с хостовой машины.

Учётные данные RabbitMQ и PostgreSQL, а также JWT-секрет задаются в `.env`.

## 6. Демонстрация взаимодействия компонентов

### 6.1 Проверка состояния

```bash
docker compose ps
docker compose logs -f api grpc rabbitmq notification
```

Проверить API:

```bash
curl http://localhost:8000/health
```

Проверить Notification Service:

```bash
curl http://localhost:8001/health
```

### 6.2 Подготовка демонстрационных данных

После запуска контейнеров выполнить:

```bash
docker compose exec api python scripts/seed.py
```

В выводе команды будет ID пользователя-читателя. Тестовые учётные данные: `reader@example.com` / `password123`.

### 6.3 Проверка REST API и уведомлений

1. Открыть `http://localhost:8000/docs` или `http://localhost/docs`.
2. Выполнить `POST /auth/login` с тестовыми данными читателя и скопировать JWT-токен.
3. Нажать `Authorize` в Swagger и передать токен.
4. Открыть `http://localhost/notifications.html`, ввести ID читателя и подключить WebSocket.
5. В Swagger получить список книг (`GET /books`).
6. Добавить книгу, которой ещё нет в избранном, запросом `POST /favorites/{book_id}`.
7. API сохранит изменение в PostgreSQL и опубликует событие `favorite_added` в RabbitMQ.
8. Notification Service получит событие из очереди и отправит уведомление подключённому WebSocket-клиенту. Уведомление появится на странице без перезагрузки.
9. Цепочку можно подтвердить логами:

```bash
docker compose logs api rabbitmq notification
```

### 6.4 Проверка gRPC

После авторизации вызвать `GET /recommendations`. API получит данные книг и предпочтительных жанров из PostgreSQL, отправит запрос в gRPC-Service по адресу `grpc:50051`, а gRPC вернёт отсортированные рекомендации.

Проверить взаимодействие:

```bash
docker compose logs api grpc
```

## 7. Постоянное хранение данных PostgreSQL

PostgreSQL использует именованный Docker Volume `library_postgres_data`, смонтированный в `/var/lib/postgresql/data`. Поэтому данные не пропадают при обычном удалении и повторном создании контейнера:

```bash
docker compose down
docker compose up -d
```

Удаление тома с данными выполняется только явно:

```bash
docker compose down -v
```

Эта команда удалит данные PostgreSQL и RabbitMQ, поэтому для обычной остановки её использовать не нужно.

## 8. Полезные команды управления

```bash
docker compose ps                 # состояние сервисов
docker compose logs -f            # логи всех сервисов
docker compose logs -f api        # логи API
docker compose restart api        # перезапуск API
docker compose build api          # пересборка образа API
docker compose down               # остановка и удаление контейнеров/сети
docker volume ls                  # список томов
docker network ls                 # список сетей
```

## 9. Результат

Приложение онлайн-библиотеки развёртывается как набор отдельных контейнеров. Настроены пользовательская Bridge-сеть, DNS-обращение сервисов друг к другу, конфигурация через переменные окружения, постоянное хранение данных PostgreSQL, проверки готовности и автоматический запуск зависимых компонентов. REST API, gRPC, RabbitMQ и WebSocket-уведомления сохраняют взаимодействие в контейнерной среде.
