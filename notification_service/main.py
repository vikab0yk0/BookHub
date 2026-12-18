import asyncio
import os
import pickle
import aio_pika
import websockets

active_connections = set()
RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "localhost")
RABBITMQ_PORT = int(os.getenv("RABBITMQ_PORT", 5672))
WS_PORT = int(os.getenv("WS_PORT", 8001))


async def ws_handler(websocket):
    active_connections.add(websocket)
    print("[WS] Клиент подключился.")
    try:
        async for message in websocket:
            print(f"[WS] Клиент прислал: {message}")
    except websockets.ConnectionClosed:
        pass
    finally:
        active_connections.discard(websocket)
        print("[WS] Клиент отключился.")


async def rabbitmq_consumer():
    amqp_url = f"amqp://guest:guest@{RABBITMQ_HOST}:{RABBITMQ_PORT}/"
    connection = await aio_pika.connect_robust(amqp_url)
    async with connection:
        channel = await connection.channel()
        queue = await channel.declare_queue("book_events", durable=True)
        print("[RabbitMQ] Ожидание сообщений в 'book_events'...")

        async with queue.iterator() as queue_iter:
            async for message in queue_iter:
                event = pickle.loads(message.body)
                print(f"[RabbitMQ -> WS] Получено событие: {event}")

                notification = {
                    "event": event.get("event"),
                    "book_title": event.get("book_title"),
                    "user_id": event.get("user_id"),
                    "status": event.get("status"),
                    "text": f"Книга «{event.get('book_title')}» добавлена в список ({event.get('status')}) пользователем {event.get('user_id')}",
                }
                payload = pickle.dumps(notification)

                for ws in list(active_connections):
                    try:
                        await ws.send(payload)
                    except Exception as e:
                        print(f"[WS ERROR] Ошибка отправки: {e}")

                await message.ack()


async def main():
    asyncio.create_task(rabbitmq_consumer())

    async with websockets.serve(ws_handler, "0.0.0.0", WS_PORT):
        print(f"[WS] WebSocket-сервер запущен на ws://0.0.0.0:{WS_PORT}")
        await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())