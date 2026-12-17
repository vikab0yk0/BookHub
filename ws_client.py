import asyncio
import pickle
import websockets


async def listen():
    uri = "ws://localhost:8001"
    async with websockets.connect(uri) as websocket:
        print(f"[CLIENT] Подключено к {uri}. Ожидание уведомлений...")
        async for raw_message in websocket:
            notification = pickle.loads(raw_message)
            print(f"[CLIENT] Новое уведомление: {notification['text']}")
            print(f"         Детали: {notification}")


if __name__ == "__main__":
    try:
        asyncio.run(listen())
    except KeyboardInterrupt:
        print("\n[CLIENT] Отключено.")