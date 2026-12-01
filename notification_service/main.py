import asyncio
import json
import logging
import os
import threading
import signal
from http import HTTPStatus
from collections import defaultdict

import pika
from websockets.asyncio.server import serve, ServerConnection
from websockets.exceptions import ConnectionClosed
from concurrent.futures import TimeoutError as FutureTimeoutError

logging.basicConfig(level=logging.INFO, format="%(asctime)s [NOTIFICATION] %(message)s")
log = logging.getLogger("notification-service")

RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/%2F")
QUEUE = os.getenv("RABBITMQ_QUEUE", "library_events")


class ConnectionManager:
    def __init__(self):
        self.clients = defaultdict(set)

    async def connect(self, user_id: int, websocket: ServerConnection):
        self.clients[user_id].add(websocket)
        log.info("WebSocket подключен: user_id=%s, подключений=%s",
                 user_id, len(self.clients[user_id]))

    def disconnect(self, user_id: int, websocket: ServerConnection):
        self.clients[user_id].discard(websocket) 
        if not self.clients[user_id]:
            self.clients.pop(user_id, None)
        log.info("WebSocket отключен: user_id=%s", user_id)

    async def send_to_user(self,user_id: int,message: dict) -> bool:

        clients = list(self.clients.get(user_id, set()))
        if not clients:
            log.info("Пользователь %s не подключён",user_id)
            return False
        dead = []
        delivered = 0
        for client in clients:
            try:
                await client.send(json.dumps(message, ensure_ascii=False))
                delivered += 1

            except Exception:
                dead.append(client)

        for client in dead:
            self.disconnect(user_id, client)

        log.info("Уведомление отправлено: user_id=%s, клиентов=%s",user_id,delivered)
        return delivered > 0


manager = ConnectionManager()
event_loop = None
stop_event = threading.Event()


def format_notification(event: dict) -> dict:
    event_type = event.get("event_type")
    payload = event.get("payload") or {}
    if event_type == "favorite_added":
        text = f'Книга «{payload.get("book_title", "Без названия")}» добавлена в избранное.'
    else:
        text = f'Получено событие: {event_type}'
    return {
        "type": "notification",
        "title": "ЧитайГород",
        "message": text,
        "event_type": event_type,
        "user_id": event.get("user_id"),
        "created_at": event.get("created_at"),
    }



def consume_events():
    while not stop_event.is_set():
        connection = None

        try:
            params = pika.URLParameters(RABBITMQ_URL)
            params.heartbeat = 30

            connection = pika.BlockingConnection(params)
            channel = connection.channel()

            channel.queue_declare(queue=QUEUE, durable=True)
            channel.basic_qos(prefetch_count=1)

            log.info("Подписка на очередь RabbitMQ: %s", QUEUE)

            def callback(ch, method, properties, body):
                try:
                    event = json.loads(body.decode("utf-8"))
                    notification = format_notification(event)
                    user_id = int(notification["user_id"])

                    if user_id < 1:
                        raise ValueError("Некорректный user_id")

                except (ValueError, TypeError, AttributeError):
                    log.exception("Некорректное сообщение")

                    ch.basic_nack(delivery_tag=method.delivery_tag,requeue=False)
                    return

                try:
                    if not event_loop or not event_loop.is_running():
                        raise RuntimeError("Event Loop недоступен")

                    future = asyncio.run_coroutine_threadsafe(manager.send_to_user(user_id, notification),event_loop)

                    delivered = future.result(timeout=10)

                except FutureTimeoutError:
                    future.cancel()
                    log.warning("Превышено время ожидания доставки")
                    delivered = False

                except Exception:
                    log.exception("Ошибка доставки уведомления")
                    delivered = False

                if delivered:
                    ch.basic_ack(delivery_tag=method.delivery_tag)

                    log.info("ACK: сообщение отправлено user_id=%s",user_id)

                else:
                    stop_event.wait(2)
                    ch.basic_nack(delivery_tag=method.delivery_tag,requeue=True)
                    log.info("NACK: сообщение возвращено в очередь, ""user_id=%s",user_id)

            channel.basic_consume(queue=QUEUE,on_message_callback=callback,auto_ack=False)

            while not stop_event.is_set():
                connection.process_data_events(time_limit=1)

        except Exception:
            if not stop_event.is_set():
                log.exception(
                    "RabbitMQ недоступен, "
                    "повторная попытка через 5 секунд"
                )
                stop_event.wait(5)

        finally:
            if connection and connection.is_open:
                try:
                    connection.close()
                except Exception:
                    log.exception("Ошибка закрытия RabbitMQ")

                    

def process_request(connection, request):
    if request.path == "/health":
        return connection.respond(HTTPStatus.OK, "Notification Service: ok\n")
    parts = request.path.split("/")
    if len(parts) != 3 or parts[1] != "ws" or not parts[2].isascii() or not parts[2].isdigit() or int(parts[2]) < 1:
        return connection.respond(HTTPStatus.NOT_FOUND, "Expected /ws/{user_id}\n")
    return None


async def websocket_endpoint(websocket: ServerConnection):
    user_id = int(websocket.request.path.split("/")[-1])
    await manager.connect(user_id, websocket)
    try:
        async for _ in websocket:
            pass
    except ConnectionClosed:
        pass
    finally:
        manager.disconnect(user_id, websocket)


async def main():
    global event_loop
    event_loop = asyncio.get_running_loop()
    stop_event.clear()
    shutdown = asyncio.Event()
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            event_loop.add_signal_handler(sig, shutdown.set)
        except NotImplementedError:
            pass
    host = os.getenv("NOTIFICATION_HOST", "0.0.0.0")
    port = int(os.getenv("NOTIFICATION_PORT", "8001"))
    async with serve(websocket_endpoint, host, port, process_request=process_request):
        worker = threading.Thread(target=consume_events, daemon=True, name="rabbitmq-consumer")
        worker.start()
        log.info("Notification Service запущен: %s:%s", host, port)
        try:
            await shutdown.wait()
        finally:
            stop_event.set()
            await asyncio.to_thread(worker.join, 12)
            log.info("Notification Service остановлен")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
