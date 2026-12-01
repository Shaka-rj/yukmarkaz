
import asyncio
import sys
import aiosqlite

from pathlib import Path
from aiogram import Bot
from aiogram.exceptions import (
    TelegramRetryAfter,
    TelegramForbiddenError,
    TelegramBadRequest
)

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from config import BOT_TOKEN

DB_PATH = str(BASE_DIR / "storage" / "bot_users.db")

# Manba kanal va xabar
SOURCE_CHANNEL = "@shaka_kundalik"
MESSAGE_ID = 1860

# Test rejimi
TEST_MODE = False

# Test rejimida faqat shu foydalanuvchilarga yuboriladi
TEST_CHAT_IDS = [
    933737734,
    8395664884
]


async def get_users():
    async with aiosqlite.connect(DB_PATH) as db:

        if TEST_MODE:
            placeholders = ",".join("?" for _ in TEST_CHAT_IDS)

            query = f"""
                SELECT chat_id
                FROM users
                WHERE chat_id IN ({placeholders})
            """

            params = TEST_CHAT_IDS

        else:
            query = """
                SELECT DISTINCT chat_id
                FROM users
                WHERE chat_id IS NOT NULL
            """

            params = ()

        async with db.execute(query, params) as cursor:
            rows = await cursor.fetchall()

    return [row[0] for row in rows]


async def main():

    bot = Bot(token=BOT_TOKEN)

    users = await get_users()

    success = 0
    failed = 0

    print(f"Jami foydalanuvchilar: {len(users)}")

    for chat_id in users:

        try:

            await bot.copy_message(
                chat_id=chat_id,
                from_chat_id=SOURCE_CHANNEL,
                message_id=MESSAGE_ID
            )

            success += 1
            print(f"Yuborildi: {chat_id}")

        except TelegramRetryAfter as e:

            print(f"Flood limit: {e.retry_after} soniya kutish")

            await asyncio.sleep(e.retry_after + 1)

            try:
                await bot.copy_message(
                    chat_id=chat_id,
                    from_chat_id=SOURCE_CHANNEL,
                    message_id=MESSAGE_ID
                )

                success += 1
                print(f"Qayta yuborildi: {chat_id}")

            except Exception as retry_error:
                failed += 1
                print(f"Qayta yuborishda xatolik ({chat_id}): {retry_error}")

        except TelegramForbiddenError:
            failed += 1
            print(f"Bot bloklangan: {chat_id}")

        except TelegramBadRequest as e:
            failed += 1
            print(f"Telegram xatoligi ({chat_id}): {e}")

        except Exception as e:
            failed += 1
            print(f"Xatolik ({chat_id}): {e}")

        await asyncio.sleep(0.1)

    print("\n========== YAKUN ==========")
    print(f"Jami: {len(users)}")
    print(f"Muvaffaqiyatli: {success}")
    print(f"Xatolik: {failed}")

    await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
