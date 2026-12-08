import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

# Импорт конфигурации и роутера
from config import load_config
from handlers_mature import router as mature_router

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream=sys.stdout
)
logger = logging.getLogger("derzhis_mature_main")

async def main():
    # 1. Загрузка конфигурации (защита от TypeError)
    cfg = load_config()
    if not cfg.bot_token:
        logger.critical("ОШИБКА: BOT_TOKEN не найден в переменных окружения!")
        return

    # 2. Инициализация бота и диспетчера (aiogram 3.x)
    bot = Bot(
        token=cfg.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    dp = Dispatcher()

    # 3. Подключение роутера 18+ модуля
    dp.include_router(mature_router)

    # 4. Запуск (Long Polling — надежнее для изолированного бота без публичного домена)
    logger.info("Запуск изолированного Mature-бота...")
    try:
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Сбой при работе бота: {e}")
    finally:
        await bot.session.close()
        logger.info("Бот остановлен. Сессия закрыта.")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Завершение работы (Ctrl+C)...")