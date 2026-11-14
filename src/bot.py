from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from asyncio import *
from aiogram.fsm.state import State, StatesGroup
from aiogram import Bot, Dispatcher
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import StateFilter
from aiogram.filters import Command
from aiogram.types import ChatMemberUpdated
from aiogram.filters import IS_MEMBER, IS_NOT_MEMBER, ChatMemberUpdatedFilter
from src.conn import *
import base64
from src.models import *


rtr = Router()
queue: asyncio.Queue = asyncio.Queue()


class Form(StatesGroup):
    waiting_sett = State()


async def chat(session, qust, img=None, voice_message=None):
    content = []
    if voice_message is not None:
        content.append({"type": "text", "text": f"[Голосовое сообщение]: {voice_message}"})

    # Изображение (bytes)
    if img is not None:
        content.append({
            "type": "image",
            "source": {
                "type": "base64",
                "media_type": "image/jpeg",  # или image/png, image/webp, image/gif
                "data": base64.b64encode(img).decode("utf-8"),
            },
        })

    # Основной текст
    if qust:
        content.append({"type": "text", "text": qust})

    stream = await client.beta.sessions.events.stream(session.id)

    async with stream:
        await client.beta.sessions.events.send(
            session.id,
            events=[{
                "type": "user.message",
                "content": content,
            }],
        )

        async for event in stream:
            match event.type:
                case "agent.message":
                    for block in event.content:
                        if block.type == "text":
                            yield {"type": "text", "data": block.text}
                case "agent.tool_use":
                    yield {"type": "tool", "data": event.name}
                case "session.status_idle":
                    yield {"type": "done", "data": None}
                    break


def breaking(text: str) -> list[str]:
    if not text:
        return []
    if len(text) <= 4000:
        return [text]

    res = []
    candidate = ""
    for part in text.split("\n\n"):
        if len(candidate) + len(part) + 2 <= 4000:
            candidate = f"{candidate}\n\n{part}" if candidate else part
        else:
            if candidate:
                res.append(candidate)
            candidate = part
    if candidate:
        res.append(candidate)
    return res


@rtr.message(F.text, F.chat.type == 'private')
async def on_message(message: Message):
    await queue.put((message, None, None))


@rtr.message(F.photo, F.chat.type == 'private')
async def on_photo(message: Message):
    file = await message.bot.download(message.photo[-1])
    await queue.put((message, None, file.read()))


@rtr.message(F.voice | F.audio, F.chat.type == 'private')
async def on_voice(message: Message, bot: Bot):
    media = message.voice or message.audio
    buf = BytesIO()
    await bot.download(media, destination=buf)
    buf.seek(0)

    text = await asyncio.to_thread(transcribe, buf)
    await queue.put((message, text, None))


async def sub_():
    session = await setup()

    while True:
        mess = await queue.get()
        message = mess[0]
        q = message.text
        async for item in chat(session, q, mess[2], mess[1]):
            if item["type"] == "text":
                print(item["data"], end="", flush=True)
                for i in breaking(item["data"]):
                    await message.answer(i)
            elif item["type"] == "tool":
                print(f"\n[Using tool: {item['data']}]")
                await message.answer(f"\n[Using tool: {item['data']}]")
            elif item["type"] == "done":
                print("\nAgent finished.")
                await message.answer("\nAgent finished.")