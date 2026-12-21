Министерство науки и высшего образования Российской Федерации\
Федеральное государственное автономное образовательное\
учреждение высшего образования\
«Самарский национальный исследовательский университет\
имени академика С.П. Королева»

Институт информатики и кибернетики

Кафедра технической кибернетики

**Отчёт по лабораторным работам по дисциплине «Технологии сетевого
программирования»**

**Семестр 7**

Направление подготовки: 01.03.02 Прикладная математика и информатика

Профиль – *«Прикладная математика и программирование»\*

Выполнили: Шерстнёв В.И.,

Акимов Р.О.

Группа 6404-010302D

Преподаватель: Головастиков Н.В.

Самара 2026

СОДЕРЖАНИЕ

[ВВЕДЕНИЕ [4](#_Toc247128851)](#_Toc247128851)

[1 Описание предметной области и назначения системы
[5](#_Toc247128852)](#_Toc247128852)

[1.1 Предметная область [5](#_Toc247128853)](#_Toc247128853)

[1.2 Бизнес-цель [5](#_Toc247128854)](#_Toc247128854)

[1.3 Функциональные возможности [5](#_Toc247128855)](#_Toc247128855)

[2 Сценарии использования приложения
[7](#_Toc247128856)](#_Toc247128856)

[2.1 Читатель [7](#_Toc247128857)](#_Toc247128857)

[2.2 Администратор [7](#_Toc247128858)](#_Toc247128858)

[2.3 Связь сценариев с компонентами [8](#_Toc247128859)](#_Toc247128859)

[3 Структура базы данных [9](#_Toc247128860)](#_Toc247128860)

[3.1 Логическая структура [9](#_Toc247128861)](#_Toc247128861)

[3.2 Основные связи [9](#_Toc247128862)](#_Toc247128862)

[3.3 Физическая реализация и ограничения
[10](#_Toc247128863)](#_Toc247128863)

[4 Архитектура приложения [11](#_Toc247128864)](#_Toc247128864)

[4.1 Схема взаимодействия [11](#_Toc247128865)](#_Toc247128865)

[4.2 REST API и безопасность [12](#_Toc247128866)](#_Toc247128866)

[4.3 Синхронное взаимодействие по gRPC
[12](#_Toc247128867)](#_Toc247128867)

[4.4 Асинхронные события и WebSocket
[13](#_Toc247128868)](#_Toc247128868)

[5 Реализация лабораторной работы № 5: контейнеризация и развёртывание
[14](#_Toc247128869)](#_Toc247128869)

[5.1 Цель и результат контейнеризации
[14](#_Toc247128870)](#_Toc247128870)

[5.2 Сборка Docker-образов [15](#_Toc247128871)](#_Toc247128871)

[5.3 Сеть контейнеров [15](#_Toc247128872)](#_Toc247128872)

[5.4 Переменные окружения [15](#_Toc247128873)](#_Toc247128873)

[5.5 Постоянное хранение данных [15](#_Toc247128874)](#_Toc247128874)

[5.6 Проверки готовности и порядок запуска
[16](#_Toc247128875)](#_Toc247128875)

[5.7 Конфигурация Nginx [16](#_Toc247128876)](#_Toc247128876)

[5.8 Команда запуска [16](#_Toc247128877)](#_Toc247128877)

[6 Реализация программного комплекса
[17](#_Toc247128878)](#_Toc247128878)

[6.1 Общая организация программного комплекса
[17](#_Toc247128879)](#_Toc247128879)

[6.2 Реализация сервиса рекомендаций на основе gRPC
[18](#_Toc247128880)](#_Toc247128880)

[6.3 Реализация обмена событиями с использованием RabbitMQ
[19](#_Toc247128881)](#_Toc247128881)

[6.4 Контейнеризация компонентов приложения
[20](#_Toc247128882)](#_Toc247128882)

[СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ [22](#_Toc202274337)](#_Toc202274337)

[ПРИЛОЖЕНИЕ А [23](#_Toc247128885)](#_Toc247128885)

[ПРИЛОЖЕНИЕ Б [26](#_Toc247128886)](#_Toc247128886)

[ПРИЛОЖЕНИЕ В [27](#Appendix200)](#Appendix200)

[ПРИЛОЖЕНИЕ Г [28](#Appendix201)](#Appendix201)

<span id="_Toc247128851" class="anchor"></span>ВВЕДЕНИЕ

Цель работы – разработать онлайн-библиотеку «ЧитайГород», в которой
читатель может найти книгу, сохранить страницу чтения и получить
рекомендации по своему избранному.

В рамках курса последовательно реализованы слой доступа к данным, REST
API, отдельный рекомендательный микросервис на основе gRPC, асинхронный
обмен событиями через RabbitMQ, доставка уведомлений клиентам по
WebSocket, а также контейнеризация компонентов и их совместный запуск
средствами Docker Compose.

При запросе рекомендаций читатель ожидает ранжированный список книг в
том же HTTP-ответе. При добавлении книги в избранное действие сначала
фиксируется в базе, а уведомление доставляется по открытому соединению с
браузером. На этих двух сценариях в работе рассматриваются синхронный
вызов удалённого метода и асинхронный обмен сообщениями \[1, 2\].

Для воспроизведения обоих сценариев на одном компьютере в проекте заданы
образы контейнеров, адреса сервисов, проверки готовности и тома данных.
Проверить работу системы можно через интерфейс REST API, журнал сервиса
рекомендаций и страницу уведомлений читателя.

1.  <span id="_Toc247128852" class="anchor"></span>Описание предметной
    области и назначения системы

2.  <span id="_Toc247128853" class="anchor"></span>Предметная область

Предметная область проекта – электронные каталоги литературы и
онлайн-чтение цифровых книг. Система объединяет каталог книг, жанровую
классификацию, пользовательские профили, избранное, отзывы и
индивидуальный прогресс чтения.

Одну цифровую книгу могут читать несколько пользователей. Прогресс
чтения хранится отдельно для каждой пары «пользователь – книга». Для
упрощения выбора литературы предусмотрен рекомендательный сервис,
который ранжирует доступные книги с учётом жанров, представленных в
избранном пользователя, и среднего рейтинга книг.

3.  <span id="_Toc247128854" class="anchor"></span>Бизнес-цель

Бизнес-цель проекта: создать единое средство доступа к цифровой
библиотеке, которое позволяет читателям находить книги, сохранять
интересующие произведения, фиксировать прогресс чтения и получать
персонализированные рекомендации, а администраторам поддерживать
актуальность каталога.

4.  <span id="_Toc247128855" class="anchor"></span>Функциональные
    возможности

Система поддерживает следующие операции:

1)  регистрация пользователя и вход в систему;

2)  разделение пользователей на роли reader (читатель) и admin
    (администратор);

3)  просмотр каталога книг и жанров, получение карточки книги;

4)  поиск книг по названию, жанру, языку и году публикации;

5)  добавление книг в избранное и удаление из избранного;

6)  сохранение и получение текущей страницы чтения;

7)  создание, просмотр, изменение и удаление отзывов;

8)  добавление, изменение и удаление книг и жанров администратором;

9)  получение персональных рекомендаций через отдельный gRPC-сервис;

10) публикация события при добавлении книги в избранное и доставка
    уведомления по WebSocket.

<!-- -->

5.  <span id="_Toc247128856" class="anchor"></span>Сценарии
    использования приложения

6.  <span id="_Toc247128857" class="anchor"></span>Читатель

Регистрация: пользователь отправляет email, пароль и имя через POST
/register. Сервис проверяет входные данные, создаёт учётную запись и
связывает её с ролью reader.

Аутентификация: пользователь отправляет email и пароль через POST
/login. При успешной проверке API возвращает JWT access token, который
передаётся в последующих защищённых запросах.

Поиск книги: пользователь обращается к GET /books и при необходимости
указывает параметры genre, language, publication_year или search.

Работа с избранным: пользователь получает список избранного через GET
/favorites, добавляет книгу запросом POST /favorites/{book_id} или
удаляет её через DELETE /favorites/{book_id}.

Сохранение прогресса: пользователь получает состояние чтения через GET
/progress/{book_id} и обновляет последнюю прочитанную страницу через PUT
/progress/{book_id}.

Работа с отзывами: пользователь просматривает отзывы книги, создаёт или
обновляет свой отзыв и при необходимости удаляет его.

Рекомендации: пользователь вызывает GET /recommendations. API формирует
список книг-кандидатов, передаёт их отдельному gRPC-сервису и возвращает
ранжированный результат.

Получение уведомления: клиент открывает WebSocket-соединение для своего
идентификатора пользователя. После добавления книги в избранное API
публикует событие, а Notification Service отправляет клиенту
уведомление.

7.  <span id="_Toc247128858" class="anchor"></span>Администратор

Администратор регистрируется или входит в систему и получает JWT-токен.

Для управления каталогом администратор обращается к операциям создания,
изменения и удаления книг и жанров.

Попытки выполнения административных операций обычным читателем
отклоняются механизмом проверки роли.

8.  <span id="_Toc247128859" class="anchor"></span>Связь сценариев с
    компонентами

Связь сценариев с компонентами представлена в таблице 1.

Таблица 1 – Сценарии и компоненты.

| Сценарий | Основные компоненты | Результат |
|----|----|----|
| Регистрация и вход | FastAPI, Pydantic, SQLAlchemy, PostgreSQL, JWT | Создание пользователя и выдача токена |
| Каталог и жанры | FastAPI, SQLAlchemy, PostgreSQL | Получение и изменение данных каталога |
| Прогресс, избранное, отзывы | FastAPI, SQLAlchemy, PostgreSQL | Сохранение пользовательских данных |
| Рекомендации | FastAPI, gRPC, Protocol Buffers | Список книг с оценками и пояснениями |
| Уведомления | FastAPI, RabbitMQ, Notification Service, WebSocket | Доставка события подключённому клиенту |
| Развёртывание | Docker, Docker Compose, Nginx | Запуск компонентов в общей сети |

9.  <span id="_Toc247128860" class="anchor"></span>Структура базы данных

10. <span id="_Toc247128861" class="anchor"></span>Логическая структура

База данных PostgreSQL содержит восемь таблиц. Основные сущности: роли,
пользователи, книги, жанры, избранное, отзывы и прогресс чтения. Для
связи книг с жанрами используется промежуточная таблица book_genres.
Назначение таблиц и их ключевые поля приведены в таблице 2.

Таблица 2 – Основные сущности базы данных.

| Таблица | Назначение | Ключевые поля и связи |
|----|----|----|
| roles | Справочник ролей | id (PK), code, name, description |
| users | Учётные записи | id (PK), email, password_hash, role_id (FK → roles.id) |
| books | Каталог книг | id (PK), title, isbn, publication_year, publisher, file_url, total_pages, language |
| genres | Справочник жанров | id (PK), name, description |
| book_genres | Связь книг и жанров M:N | book_id (PK, FK), genre_id (PK, FK) |
| favorites | Избранное пользователей M:N | user_id (PK, FK), book_id (PK, FK), created_at |
| reviews | Отзывы на книги | id (PK), user_id (FK), book_id (FK), rating, comment |
| reading_progress | Прогресс чтения | user_id (PK, FK), book_id (PK, FK), last_page, updated_at |

11. <span id="_Toc247128862" class="anchor"></span>Основные связи

roles 1:N users – одна роль может быть назначена нескольким
пользователям;

users M:N books через favorites – пользователь может добавить в
избранное несколько книг, а одна книга может находиться в избранном у
нескольких пользователей;

books M:N genres через book_genres – книга может относиться к нескольким
жанрам, а жанр может быть назначен нескольким книгам;

users 1:N reviews и books 1:N reviews – отзывы связывают пользователя и
книгу;

users 1:N reading_progress и books 1:N reading_progress – прогресс
хранится для каждой пары пользователь-книга.

12. <span id="_Toc247128863" class="anchor"></span>Физическая реализация
    и ограничения

Модели таблиц описаны средствами SQLAlchemy 2.x в файле app/models.py.
Для первичных ключей используется тип BigInteger с Identity. Связи
реализованы внешними ключами. Для таблиц book_genres, favorites и
reading_progress применяются составные первичные ключи. Для избранного
дополнительно задано ограничение уникальности пары user_id и book_id
\[3\].

В моделях предусмотрены ограничения целостности: рейтинг отзыва должен
находиться в диапазоне от 1 до 5, количество страниц книги должно быть
положительным, номер последней страницы чтения должен быть не меньше 1,
год публикации ограничен диапазоном 0–2100. Для email пользователя и
ISBN книги предусмотрена уникальность.

Изменения структуры БД применяются через Alembic. В контейнере API
миграции запускаются командой alembic upgrade head до старта Gunicorn.

13. <span id="_Toc247128864" class="anchor"></span>Архитектура
    приложения

Состав компонентов представлен в таблице 3.

Таблица 3 – Состав компонентов.

| Компонент | Технологии | Назначение |
|----|----|----|
| Клиент | Браузер, Swagger UI, Postman/cURL | Отправка HTTP-запросов и получение WebSocket-уведомлений |
| Nginx | Nginx 1.27 | Единая точка входа, раздача статических файлов, reverse proxy для API и WebSocket |
| API Service | FastAPI, Gunicorn, Uvicorn, Pydantic | REST-интерфейс, бизнес-логика, JWT, доступ к БД и вызов внешних сервисов |
| Слой данных | SQLAlchemy 2.x, Alembic | ORM, CRUD-операции и миграции |
| База данных | PostgreSQL 16 | Постоянное хранение данных библиотеки |
| gRPC Service | gRPC, Protocol Buffers | Ранжирование книг-кандидатов |
| Брокер сообщений | RabbitMQ 3 Management | Асинхронная очередь событий |
| Notification Service | Python, asyncio, websockets, pika | Получение событий RabbitMQ и отправка WebSocket-сообщений |

14. <span id="_Toc247128865" class="anchor"></span>Схема взаимодействия

Схема представлена на рисунке 1.

<img src="assets/media/image1.png"
style="width:5.74026in;height:3.54533in"
alt="C:\Users\Yggc\Downloads\architecture.png" />

Рисунок 1 – Общая схема взаимодействия компонентов системы

15. <span id="_Toc247128866" class="anchor"></span>REST API и
    безопасность

API реализован на FastAPI. Маршруты разделены по назначению:
аутентификация, книги, жанры и пользовательские действия. Для проверки
входных данных используются Pydantic-схемы, отделённые от ORM-моделей.
Зависимости FastAPI применяются для получения сервисов, сессии БД и
текущего пользователя \[4, 5\].

JWT используется для подтверждения личности пользователя в защищённых
запросах. Для административных операций применяется проверка роли admin.
Пароль хранится в виде хеша, а не в открытом виде.

16. <span id="_Toc247128867" class="anchor"></span>Синхронное
    взаимодействие по gRPC

Контракт сервиса определён в grpc_service/recommendation.proto. Сервис
RecommendationService предоставляет RPC-метод GetRecommendations. Запрос
содержит предпочтительные идентификаторы жанров, список книг-кандидатов
с жанрами и средним рейтингом, а также лимит результата.

Сервис рассчитывает оценку кандидата по формуле: score = 10 × число
совпавших предпочтительных жанров + средний рейтинг. Книги сортируются
по убыванию оценки. В ответе передаются идентификатор, название, оценка
и текстовое объяснение. API получает рекомендации по gRPC, после чего
дополняет их данными книг из PostgreSQL.

17. <span id="_Toc247128868" class="anchor"></span>Асинхронные события и
    WebSocket

При добавлении книги в избранное API формирует событие favorite_added и
публикует его в durable-очередь library_events RabbitMQ. Сообщение
сериализуется в JSON и содержит тип события, user_id, payload и время
создания.

Сервис уведомлений получает событие из очереди и выбирает все
WebSocket-соединения с указанным user_id. Если отправка хотя бы в одно
соединение завершилась успешно, сервис подтверждает сообщение брокеру
(ACK). Если активных соединений нет или все попытки отправки завершились
ошибкой, сервис возвращает сообщение в очередь (NACK с requeue=True).
Некорректное событие отклоняется без повторной постановки в очередь.

Например, если читатель открыл страницу уведомлений в двух вкладках под
одним идентификатором, сервис отправляет сообщение в обе вкладки.
Подтверждение брокеру фиксирует результат отправки со стороны сервиса.
Отдельная отметка о прочтении сообщения пользователем в приложении не
предусмотрена.

18. <span id="_Toc247128869" class="anchor"></span>Реализация
    лабораторной работы № 5: контейнеризация и развёртывание

19. <span id="_Toc247128870" class="anchor"></span>Цель и результат
    контейнеризации

Цель лабораторной работы № 5 – подготовить распределённую систему к
запуску в воспроизводимом окружении. Для этого каждый инфраструктурный
или прикладной компонент запускается в отдельном контейнере, а общая
конфигурация задаётся в docker-compose.yml.

В docker-compose.yml описаны шесть сервисов: db, api, grpc, rabbitmq,
notification и nginx. Nginx принимает запросы браузера и направляет их в
API или сервис уведомлений. Контейнеры и сетевые порты представлены в
таблице 4.

Таблица 4 – Контейнеры и сетевые порты.

| Compose-сервис | Образ / приложение | Порт внутри контейнера | Публикация на хост |
|----|----|:--:|----|
| db | postgres:16-alpine | 5432 | \${POSTGRES_PORT:-5433}:5432 |
| api | FastAPI + Gunicorn/Uvicorn | 8000 | \${API_PORT:-8000}:8000 |
| grpc | grpc_service.server | 50051 | Не публикуется; доступен внутри сети |
| rabbitmq | rabbitmq:3-management-alpine | 5672, 15672 | \${RABBITMQ_PORT:-5672}, \${RABBITMQ_MANAGEMENT_PORT:-15672} |
| notification | notification_service.main | 8001 | \${NOTIFICATION_PORT:-8001}:8001 |
| nginx | nginx:1.27-alpine | 80 | \${NGINX_PORT:-80}:80 |

20. <span id="_Toc247128871" class="anchor"></span>Сборка Docker-образов

Основной Dockerfile основан на python:3.12-slim. В образ устанавливаются
зависимости из requirements.txt, после чего копируются каталоги app,
grpc_service, alembic и scripts. Этот образ используется как для API
Service, так и для gRPC Service; различается команда запуска контейнера.

Для Notification Service предусмотрен отдельный Dockerfile в каталоге
notification_service. Благодаря этому сервис уведомлений имеет
собственный набор зависимостей и запускается независимо от API.

21. <span id="_Toc247128872" class="anchor"></span>Сеть контейнеров

В docker-compose.yml объявлена пользовательская сеть library_network с
драйвером bridge. Все шесть сервисов подключены к этой сети. Контейнеры
обращаются друг к другу по DNS-именам Compose-сервисов, например API
использует db:5432 для PostgreSQL, grpc:50051 для рекомендательного
сервиса и rabbitmq:5672 для брокера.

Внутри контейнера localhost указывает на сам контейнер, поэтому для
межсервисного взаимодействия применяются имена сервисов. Порт gRPC не
публикуется на хост, поскольку он нужен только API внутри общей сети.

22. <span id="_Toc247128873" class="anchor"></span>Переменные окружения

Конфигурация сервисов передаётся через environment и подстановки
переменных Compose. Для PostgreSQL задаются имя БД, пользователь и
пароль; для API — DATABASE_URL, JWT_SECRET_KEY, алгоритм и срок действия
токена, адрес gRPC и параметры RabbitMQ; для Notification Service –
адрес брокера, имя очереди и параметры WebSocket-сервера.

23. <span id="_Toc247128874" class="anchor"></span>Постоянное хранение
    данных

Для PostgreSQL объявлен именованный том library_postgres_data,
подключённый к каталогу /var/lib/postgresql/data. Для RabbitMQ
предусмотрен том library_rabbitmq_data. Именованные тома позволяют
сохранять состояние сервисов при пересоздании контейнеров.

Команда docker compose down останавливает и удаляет контейнеры и сеть,
но не удаляет именованные тома. Команда docker compose down -v удаляет
тома и, следовательно, должна использоваться только при осознанном
удалении сохранённых данных.

24. <span id="_Toc247128875" class="anchor"></span>Проверки готовности и
    порядок запуска

Для PostgreSQL используется проверка pg_isready, для RabbitMQ —
rabbitmq-diagnostics -q ping. API ожидает успешной проверки PostgreSQL,
gRPC и RabbitMQ. Notification Service ожидает готовности RabbitMQ. Nginx
запускается после успешных healthcheck API и Notification Service.

При старте API сначала выполняется alembic upgrade head, затем
запускается Gunicorn с UvicornWorker и двумя worker-процессами. Это
обеспечивает применение миграций перед обработкой HTTP-запросов.

25. <span id="_Toc247128876" class="anchor"></span>Конфигурация Nginx

Nginx принимает запросы на порту 80. Корневая страница и статические
ресурсы обслуживаются непосредственно Nginx. Остальные HTTP-запросы
проксируются на API Service по адресу api:8000. Запросы к /notify-ws/
перенаправляются на WebSocket-сервер Notification Service по адресу
notification:8001. Для WebSocket настроены заголовки Upgrade и
Connection. Конфигурация приведена в приложении Г.

26. <span id="_Toc247128877" class="anchor"></span>Команда запуска

После подготовки .env система запускается из корневого каталога проекта
следующей командой:

$`docker\ compose\ up`$.

Для сборки образов перед запуском рекомендуется использовать:

$`docker\ compose\ up\ –build`$.

Для фонового запуска:

$`docker\ compose\ up\  - d`$.

27. <span id="_Toc247128878" class="anchor"></span>Реализация
    программного комплекса

28. <span id="_Toc247128879" class="anchor"></span>Общая организация
    программного комплекса

Прикладная часть комплекса состоит из REST API, сервиса рекомендаций и
сервиса уведомлений. Контейнер каждого сервиса запускает собственный
процесс. Адреса и порты для взаимодействия задаются в конфигурации
развёртывания.

Полная конфигурация взаимодействия контейнеров приведена в приложении А.
Исходные файлы Dockerfile, используемые для сборки образов приложения,
представлены в приложении Б.

На изображении 2 показаны маршруты REST API для работы с каталогом и
данными читателя. На изображении 3 приведён пример входа пользователя.

<img src="assets/media/image2.png"
style="width:5.32396in;height:2.95513in" />

Рисунок 2 – Реализация REST API

<img src="assets/media/image3.png"
style="width:6.06981in;height:3.13671in" />

Рисунок 3 – Вход пользователя в систему

29. <span id="_Toc247128880" class="anchor"></span>Реализация сервиса
    рекомендаций на основе gRPC

Взаимодействие между API Service и сервисом рекомендаций организовано с
использованием технологии gRPC и формата описания сообщений Protocol
Buffers. Контракт взаимодействия определён в файле
grpc_service/recommendation.proto (приложение В).

Получение персональных рекомендаций показано на рисунке 4. Работа
сервиса gRPC в логах Docker продемонстрирована на рисунке 5.

<img src="assets/media/image4.png"
style="width:5.767in;height:3.71531in" />

Рисунок 4 – Получение персональных рекомендаций книг

<img src="assets/media/image5.png"
style="width:5.73125in;height:0.90141in" />

Рисунок 5 – Работа gRPC-сервиса в логах Docker

30. <span id="_Toc247128881" class="anchor"></span>Реализация обмена
    событиями с использованием RabbitMQ

Для организации асинхронного взаимодействия между API Service и
Notification Service используется брокер сообщений RabbitMQ.

В проекте используется очередь library_events. Она предназначена для
передачи событий, связанных с действиями пользователей.

В частности, при добавлении книги в избранное через конечную точку POST
/favorites/{book_id} API Service формирует событие favorite_added. В
сообщении передаются сведения о пользователе и добавленной книге,
необходимые для последующего формирования уведомления.

На рисунке 6 показан интерфейс управления RabbitMQ, на рисунке 7 –
уведомление, которое получил браузер после добавления книги в избранное.

<img src="assets/media/image6.png"
style="width:5.79649in;height:2.125in" />

Рисунок 6 – Работа RabbitMQ Management

<img src="assets/media/image7.png"
style="width:5.07882in;height:3.63889in" />

Рисунок 7 – Публикация события при добавлении книги в избранное

31. <span id="_Toc247128882" class="anchor"></span>Контейнеризация
    компонентов приложения

Для обеспечения независимого запуска компонентов и воспроизводимости
окружения в проекте применена технология Docker.

Для API Service и gRPC Service используется общий Dockerfile,
позволяющий собрать образ с необходимыми зависимостями Python. При
запуске контейнеров для каждого сервиса задаётся собственная команда,
определяющая запускаемый модуль приложения.

Сервис уведомлений собирается по отдельному файлу
notification_service/Dockerfile и запускается командой python -m
notification_service.main. Соединения принимает сервер библиотеки
websockets. Оба файла сборки приведены в приложении Б.

В качестве базового образа используется облегчённая версия Python. Это
позволяет сократить размер итоговых образов и уменьшить количество
лишних компонентов внутри контейнеров.

Оркестрация выполняется с помощью Docker Compose. В конфигурационном
файле docker-compose.yml описаны все необходимые сервисы, их параметры
запуска, сетевые настройки, переменные окружения, тома и проверки
работоспособности.

Для запуска всех компонентов из каталога с docker-compose.yml выполняют
команду docker compose up -d --build. В Docker Desktop группу проекта
можно раскрыть и проверить состояние каждого контейнера,
продемонстрировано на рисунке 8. Команда docker ps выводит имена
запущенных контейнеров, их состояние и опубликованные порты, это
показано на рисунке 9. Сетевые соединения компонентов показаны на
рисунке 10.

<img src="assets/media/image8.png"
style="width:5.84858in;height:3.29311in" />

Рисунок 8 – Контейнеры проекта в Docker Desktop

<img src="assets/media/image9.png"
style="width:6.16944in;height:1.01408in" />

Рисунок 9 – Состояние контейнеров по выводу docker ps

<img src="assets/media/image10.png"
style="width:5.49339in;height:3.9186in" />

Рисунок 10 – Соединения сервисов в сети Docker Compose. Стрелки
указывают инициатора соединения.

<span id="_Toc202274337" class="anchor"></span>СПИСОК ИСПОЛЬЗОВАННЫХ
ИСТОЧНИКОВ

1.  Ричардсон, К. Микросервисы. Паттерны разработки и рефакторинга / К.
    Ричардсон. – Санкт-Петербург: Питер, 2019.

2.  Newman, S. Building Microservices / S. Newman. – 2nd ed. – O’Reilly
    Media, 2021.

3.  Silberschatz, A. Database System Concepts / A. Silberschatz, H.F.
    Korth, S. Sudarshan. – 7th ed. – McGraw-Hill, 2019.

4.  Любанович, Б. FastAPI: веб-разработка на Python / Б. Любанович. –
    Санкт-Петербург: Питер, 2024.

5.  Voron, F. Building Data Science Applications with FastAPI / F.
    Voron. – 2nd ed. – Packt Publishing, 2023.

<span id="_Toc247128885" class="anchor"></span>**ПРИЛОЖЕНИЕ А**

Конфигурация сервисов в docker-compose.yml

services:

  \# Реляционная база данных. Данные находятся в именованном томе
pgdata.

  db:

    image: postgres:16-alpine

    restart: unless-stopped

    environment:

      POSTGRES_DB: \${POSTGRES_DB}

      POSTGRES_USER: \${POSTGRES_USER}

      POSTGRES_PASSWORD: \${POSTGRES_PASSWORD}

    ports:

      - "\${POSTGRES_PORT:-5433}:5432"

    volumes:

      - pgdata:/var/lib/postgresql/data

    healthcheck:

      test: \["CMD-SHELL", "pg_isready -U \$\${POSTGRES_USER} -d
\$\${POSTGRES_DB}"\]

      interval: 5s

      timeout: 3s

      retries: 20

      start_period: 5s

    networks:

      - library_network

  \# Брокер событий между API и Notification Service.

  rabbitmq:

    image: rabbitmq:3-management-alpine

    restart: unless-stopped

    environment:

      RABBITMQ_DEFAULT_USER: \${RABBITMQ_USER}

      RABBITMQ_DEFAULT_PASS: \${RABBITMQ_PASSWORD}

    ports:

      - "\${RABBITMQ_PORT:-5672}:5672"

      - "\${RABBITMQ_MANAGEMENT_PORT:-15672}:15672"

    volumes:

      - rabbitmq_data:/var/lib/rabbitmq

    healthcheck:

      test: \["CMD", "rabbitmq-diagnostics", "-q", "ping"\]

      interval: 5s

      timeout: 5s

      retries: 20

      start_period: 10s

    networks:

      - library_network

  \# Отдельный gRPC-сервер рекомендаций. Порт доступен внутри
Docker-сети.

  grpc:

    build:

      context: .

      dockerfile: Dockerfile

    restart: unless-stopped

    command: \["python", "-m", "grpc_service.server"\]

    expose:

      - "50051"

    healthcheck:

      test: \["CMD", "python", "-c", "import socket;
s=socket.create_connection(('127.0.0.1', 50051), 3); s.close()"\]

      interval: 5s

      timeout: 4s

      retries: 15

      start_period: 5s

    networks:

      - library_network

  \# Получает события из RabbitMQ и отправляет их подключённым
WebSocket-клиентам.

  notification:

    build:

      context: .

      dockerfile: notification_service/Dockerfile

    restart: unless-stopped

    environment:

      RABBITMQ_URL:
amqp://\${RABBITMQ_USER}:\${RABBITMQ_PASSWORD}@rabbitmq:5672/%2F

      RABBITMQ_QUEUE: \${RABBITMQ_QUEUE}

      NOTIFICATION_HOST: 0.0.0.0

      NOTIFICATION_PORT: 8001

    depends_on:

      rabbitmq:

        condition: service_healthy

    ports:

      - "\${NOTIFICATION_PORT:-8001}:8001"

    healthcheck:

      test: \["CMD", "python", "-c", "import urllib.request;
urllib.request.urlopen('http://127.0.0.1:8001/health', timeout=3)"\]

      interval: 10s

      timeout: 4s

      retries: 10

      start_period: 5s

    networks:

      - library_network

  \# REST API. При старте применяет миграции Alembic.

  api:

    build:

      context: .

      dockerfile: Dockerfile

    restart: unless-stopped

    environment:

      DATABASE_URL:
postgresql+psycopg://\${POSTGRES_USER}:\${POSTGRES_PASSWORD}@db:5432/\${POSTGRES_DB}

      JWT_SECRET_KEY: \${JWT_SECRET_KEY}

      JWT_ALGORITHM: \${JWT_ALGORITHM:-HS256}

      ACCESS_TOKEN_EXPIRE_MINUTES: \${ACCESS_TOKEN_EXPIRE_MINUTES:-60}

      GRPC_RECOMMENDATION_TARGET: grpc:50051

      RABBITMQ_URL:
amqp://\${RABBITMQ_USER}:\${RABBITMQ_PASSWORD}@rabbitmq:5672/%2F

      RABBITMQ_QUEUE: \${RABBITMQ_QUEUE}

    depends_on:

      db:

        condition: service_healthy

      grpc:

        condition: service_healthy

      rabbitmq:

        condition: service_healthy

    command: \>

      sh -c "alembic upgrade head &&

             gunicorn app.main:app -k uvicorn.workers.UvicornWorker

             --bind 0.0.0.0:8000 --workers 2"

    ports:

      - "\${API_PORT:-8000}:8000"

    healthcheck:

      test: \["CMD", "python", "-c", "import urllib.request;
urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)"\]

      interval: 10s

      timeout: 4s

      retries: 10

      start_period: 20s

    networks:

      - library_network

  \# Единая точка входа: REST API и статические страницы / WebSocket
proxy.

  nginx:

    image: nginx:1.27-alpine

    restart: unless-stopped

    ports:

      - "\${NGINX_PORT:-80}:80"

    volumes:

      - ./nginx/nginx.conf:/etc/nginx/nginx.conf:ro

      - ./static:/usr/share/nginx/html:ro

    depends_on:

      api:

        condition: service_healthy

      notification:

        condition: service_healthy

    networks:

      - library_network

volumes:

  pgdata:

    name: library_postgres_data

  rabbitmq_data:

    name: library_rabbitmq_data

networks:

  library_network:

    name: library_network

    driver: bridge

<span id="_Toc247128886" class="anchor"></span>**ПРИЛОЖЕНИЕ Б**

Dockerfile для REST API и сервиса рекомендаций

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \\

    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt ./requirements.txt

RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

COPY grpc_service ./grpc_service

COPY alembic ./alembic

COPY alembic.ini ./alembic.ini

COPY scripts ./scripts

EXPOSE 8000 50051

CMD \["gunicorn", "app.main:app", "-k", "uvicorn.workers.UvicornWorker",
"--bind", "0.0.0.0:8000", "--workers", "2"\]

Dockerfile для сервиса уведомлений

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \\

PYTHONUNBUFFERED=1

WORKDIR /app

COPY notification_service/requirements.txt ./requirements.txt

RUN pip install --no-cache-dir -r requirements.txt

COPY notification_service ./notification_service

EXPOSE 8001

CMD \["python", "-m", "notification_service.main"\]

<span id="Appendix200" class="anchor"></span>ПРИЛОЖЕНИЕ В

Контракт сервиса рекомендаций (grpc_service/recommendation.proto)

syntax = "proto3";

package library.recommendations;

service RecommendationService {

rpc GetRecommendations (RecommendationRequest) returns
(RecommendationResponse);

}

message CandidateBook {

int64 id = 1;

string title = 2;

repeated int64 genre_ids = 3;

double average_rating = 4;

}

message RecommendationRequest {

repeated int64 preferred_genre_ids = 1;

repeated CandidateBook candidates = 2;

int32 limit = 3;

}

message RecommendedBook {

int64 id = 1;

string title = 2;

double score = 3;

string reason = 4;

}

message RecommendationResponse {

repeated RecommendedBook recommendations = 1;

}

<span id="Appendix201" class="anchor"></span>ПРИЛОЖЕНИЕ Г

Маршрутизация HTTP и WebSocket в Nginx (nginx/nginx.conf)

events {

worker_connections 1024;

}

http {

include /etc/nginx/mime.types;

default_type application/octet-stream;

\# группа бэк-серверов (FastAPI / Gunicorn + Uvicorn workers)

upstream backend {

server api:8000;

}

server {

listen 80;

server_name localhost;

\# 1) раздача статики напрямую с диска Nginx

location /static/ {

alias /usr/share/nginx/html/;

try_files \$uri \$uri/ =404;

expires 1h;

}

\# главная страница со статикой

location = / {

root /usr/share/nginx/html;

index index.html;

}

location /notify-ws/ {

proxy_pass http://notification:8001/ws/;

proxy_http_version 1.1;

proxy_read_timeout 75s;

proxy_set_header Upgrade \$http_upgrade;

proxy_set_header Connection "upgrade";

proxy_set_header Host \$host;

}

location = /notifications.html {

root /usr/share/nginx/html;

}

\# 2) обратное проксирование запросов на FastAPI бэкенд

location / {

proxy_pass http://backend;

proxy_set_header Host \$host;

proxy_set_header X-Real-IP \$remote_addr;

proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;

proxy_set_header X-Forwarded-Proto \$scheme;

}

}

}

Полный код доступен на github:
https://github.com/Roman-Akimov/TechSP/tree/lab5.
