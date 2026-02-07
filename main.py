import asyncio
import logging

from argparse import ArgumentParser
from websockets.asyncio.client import connect
from websockets.asyncio.server import serve, broadcast


'''
logging.basicConfig(
    format="%(asctime)s, %(message)s",
    level=logging.DEBUG
)'''

parser = ArgumentParser("broadcast-server")
parser.add_argument(
    "type",
    choices=["start", "connect"]
)
args = parser.parse_args()

CONNECTED = set()

# client
async def send_message(websocket):
    loop =asyncio.get_event_loop()
    while True:
        message = await loop.run_in_executor(None, input, "> ")
        await websocket.send(message)


async def recieve_messages(websocket):
    async for message in websocket:
        print(f'\n< {message}')


async def clien_ws():
    async with connect("ws://localhost:8080") as websocket:
        await asyncio.gather(
            send_message(websocket),
            recieve_messages(websocket)
        )


# server
async def handle(websocket):
    CONNECTED.add(websocket)
    try:
        async for message in websocket:
            broadcast(CONNECTED, message)
    finally:
        CONNECTED.remove(websocket)


async def server_ws():
    async with serve(handle, "", 8080) as server:
        await server.serve_forever()


if __name__ == "__main__":
    if args.type == "start":
        asyncio.run(server_ws())
    else:
        asyncio.run(clien_ws())
