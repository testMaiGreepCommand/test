from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand

from src.bot import rtr as tasks_router
from src.bot import *
import os
from dotenv import load_dotenv


load_dotenv()
tokeen = os.getenv("BOT_TOKEN")


async def commands(bot: Bot):
    commands = [BotCommand(command='start', description='/start')]
    await bot.set_my_commands(commands)


def on_done(task: asyncio.Task):
    if task.cancelled():
        return
    exc = task.exception()
    if exc:
        import traceback
        traceback.print_exception(exc)


async def main():
    storage = MemoryStorage()
    bot = Bot(token=tokeen)
    dp = Dispatcher(storage=storage)

    dp.include_router(tasks_router)

    worker_task = asyncio.create_task(sub_())
    worker_task.add_done_callback(on_done)

    print("Бот запущен")
    try:
        await dp.start_polling(bot)
    finally:
        worker_task.cancel()

if __name__ == "__main__":
    asyncio.run(main())