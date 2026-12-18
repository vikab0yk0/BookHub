import asyncio
import os
import pickle
import websockets

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

WS_PORT = int(os.getenv("WS_PORT", 8001))


async def listen():
    uri = f"ws://localhost:{WS_PORT}"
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