
import asyncio
import aiosqlite
import sys
from pathlib import Path

from aiogram import Bot
from aiogram.types import (
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from config import BOT_TOKEN

DB_PATH = str(BASE_DIR / "storage" / "bot_users.db")


async def main():
    bot = Bot(token=BOT_TOKEN)

    # Asosiy menyu
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📦 E'lonlarni ko'rish")],
            [KeyboardButton(text="🔀 Yunalishni tanlash")],
            [KeyboardButton(text="💳 Balans")]
        ],
        resize_keyboard=True
    )

    # Balansni to'ldirish tugmasi
    inline_keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="➕ Balansni to‘ldirish",
                    callback_data="billing:topup"
                )
            ]
        ]
    )

    TEST_CHAT_IDS = [933737734, 8395664884]

    '''async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("""
            SELECT u.chat_id, b.balance
            FROM users u
            JOIN billing_accounts b ON b.chat_id = u.chat_id
            WHERE b.balance < 0
            AND u.chat_id IN (?, ?)
        """, TEST_CHAT_IDS) as cursor:
            users = await cursor.fetchall()'''


    # Qarzdor foydalanuvchilarni bazadan olish
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("""
            SELECT u.chat_id, b.balance
            FROM users u
            JOIN billing_accounts b ON b.chat_id = u.chat_id
            WHERE b.balance < -5000
        """) as cursor:
            users = await cursor.fetchall()

    success = 0
    failed = 0

    print(f"Jami qarzdor foydalanuvchilar: {len(users)}")

    for chat_id, balance in users:

        # Manfiy balansni musbat qarzdorlikka aylantirish
        debt = abs(balance)

        # Pulni formatlash
        debt_text = f"{debt:,.0f}".replace(",", " ")

        try:
            days = (balance + 20000) / 1000
            await bot.send_message(
                chat_id=chat_id,
                text=(
                    "Hurmatli foydalanuvchi!\n\n"
                    f"Sizning tizimdagi joriy qarzdorligingiz "
                    f"<b>-{debt_text} so‘m</b>ni tashkil etmoqda.\n\n"
                    "Amaldagi tartibga ko‘ra, qarzdorlik "
                    "<b>-20 000 so‘m</b>ga yetganida bot xizmatidan "
                    "foydalanish avtomatik ravishda to‘xtatiladi.\n\n"
                    "⏳ Joriy foydalanish sur’ati bo‘yicha "
                    f"taxminan <b>{days:g} kundan keyin</b> qarzdorlik "
                    "limitga yetishi kutilmoqda.\n\n"
                    "Bot xizmatidan uzluksiz foydalanishda davom "
                    "etish uchun hisobingizni oldindan to‘ldirishingizni so‘raymiz.\n\n"
                    "💳 To‘lovni amalga oshirib, xizmatdan foydalanishda davom eting!"
                ),
                reply_markup=inline_keyboard,
                parse_mode="HTML"
            )

            success += 1
            print(f"Yuborildi: {chat_id} | Qarzdorlik: {debt_text} so'm")

        except Exception as e:
            failed += 1
            print(f"Xatolik ({chat_id}): {e}")

        await asyncio.sleep(0.05)

    print("\nTarqatish yakunlandi!")
    print(f"Jami: {len(users)}")
    print(f"Yuborildi: {success}")
    print(f"Yuborilmadi: {failed}")

    await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
