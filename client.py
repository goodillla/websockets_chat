import asyncio
import websockets
import random
import string
import aioconsole  # для асинхронного input


# Генерация случайного имени
def random_username(length=6):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))


async def client():
    username = input("Enter your nickname: ")
    uri = f"ws://localhost:8000/ws/{username}"
    print(f"Connecting as {username}...\n")

    async with websockets.connect(uri) as websocket:
        print("Connected to chat. Type messages and press Enter.\n")

        async def send_messages():
            while True:
                msg = await aioconsole.ainput()
                if msg.strip():
                    await websocket.send(msg)

        async def receive_messages():
            while True:
                try:
                    msg = await websocket.recv()
                    print(msg)
                except websockets.ConnectionClosed:
                    print("Connection closed")
                    break

        await asyncio.gather(send_messages(), receive_messages())

asyncio.run(client())
