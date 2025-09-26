from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.types import BotCommand
from aiogram.enums import ParseMode
from app.config import BOT_TOKEN
from app.handlers import common, user, admin

import asyncio

async def main():
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    dp = Dispatcher()

    # Регистрируем роутеры с помощью include_router
    dp.include_router(common.router)
    dp.include_router(admin.router)
    dp.include_router(user.router)

    # Устанавливаем команды в меню у бота
    await bot.set_my_commands([
        BotCommand(command="start", description="Запустить бота")
    ])

    # Запуск long-polling с ботом
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())