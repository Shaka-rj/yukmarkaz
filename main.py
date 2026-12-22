
import asyncio
from pathlib import Path

from read import start_reading
from bot.main import run_bot, bot as main_bot
from inspektor.bot import run_inspector_bot, bot as inspector_bot
from utils.database_cleaner import start_cleaner
from target_worker import start_target_worker

RESTART_DELAY = 5


async def run_service(name, service):
    """
    Har bir xizmatni mustaqil nazorat qiladi.
    Xizmat to'xtasa yoki xato bersa, qayta ishga tushiradi.
    """

    restart_count = 0

    while True:
        try:
            restart_count += 1

            await service()

        except asyncio.CancelledError:
            raise

        except Exception:
            pass

        # Agar bot qayta ishga tushirilsa,
        # avval eski polling sessionni tozalash kerak.
        if name == "Asosiy Bot":
            try:
                await main_bot.session.close()
            except Exception:
                pass

        elif name == "Inspektor Bot":
            try:
                await inspector_bot.session.close()
            except Exception:
                pass
        await asyncio.sleep(RESTART_DELAY)


async def main():
    services = [
        ("Telegram Reader", start_reading),
        ("Asosiy Bot", run_bot),
        ("Inspektor Bot", run_inspector_bot),
        (
            "Database Cleaner",
            lambda: start_cleaner(interval_seconds=3600)
        ),
        # Target Worker kerak bo'lganda yoqing:
        # ("Target Worker", start_target_worker),
    ]

    tasks = [
        asyncio.create_task(
            run_service(name, service),
            name=name
        )
        for name, service in services
    ]

    try:
        await asyncio.gather(*tasks)

    finally:
        for task in tasks:
            task.cancel()

        await asyncio.gather(*tasks, return_exceptions=True)

        # Bot sessiyalarini yopish
        for bot_instance in (main_bot, inspector_bot):
            try:
                await bot_instance.session.close()
            except Exception:
                pass

if __name__ == "__main__":
    try:
        asyncio.run(main())

    except KeyboardInterrupt:
        print("Loyiha to'xtatildi.")
