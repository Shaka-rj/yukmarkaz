from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext

from bot.database import add_user
from bot.billing import require_access
from bot.keyboards.reply import get_main_keyboard
from bot.keyboards.inline import get_regions_keyboard, get_regions_for_route_keyboard
from bot.states import ElonState
from aiogram.filters import CommandObject
from bot.database import get_load_by_id
from utils.filter import get_phone

router = Router()

@router.message(CommandStart())
async def cmd_start(
    message: Message,
    state: FSMContext,
    command: CommandObject
):
    await state.clear()

    # birinchi marta
    if add_user(chat_id=message.chat.id):
        await message.answer(
            "Assalomu alaykum! 👋\n\nXurmatli foydalanuvchi botimizdan foydalanish narxi kuniga 1000 so‘m.\nBirinchi 20 kun foydalanish bepul",
            reply_markup=get_main_keyboard()
        )

    # Oddiy /start

    if not command.args:
        await message.answer(
            "Assalomu alaykum! 👋\nBotimizga xush kelibsiz.",
            reply_markup=get_main_keyboard()
        )
        return

    if not await require_access(message):
        await message.answer(
            'Balansingizni yetarli mablag‘ mavjud emas balansingizni to‘ldiring',
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="➕ Balansni to‘ldirish", callback_data="billing:topup")]])
        )
        return

    args = command.args.split("_", 1)

    try:
        load_id = int(args[0])
    except ValueError:
        await message.answer("❌ E'lon ID noto‘g‘ri.")
        return

    ad_type = args[1] if len(args) > 1 else None

    if ad_type != "free":
        if not await require_access(message):
            await message.answer(
                'Balansingizda mablag‘ yetarli emas. Balansingizni to‘ldiring.',
                reply_markup=InlineKeyboardMarkup(
                    inline_keyboard=[[
                        InlineKeyboardButton(
                            text="➕ Balansni to‘ldirish",
                            callback_data="billing:topup"
                        )
                    ]]
                )
            )
    
    load = get_load_by_id(load_id)
    if load:
        username_text = (
            f"👤 E'lon beruvchi: @{load['from']}\n\n"
            if load['from'] else ""
        )

        await message.answer(
            f"{username_text}{load['message']}",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
                InlineKeyboardButton(
                    text="📞 Qo'ng'iroq 📞",
                    url=f"https://2l.uz/yuk_markaz.html?phone={get_phone(load['message'])}",
                    style="success"
                )
            ]]),
        )
    else:
        await message.answer(
            "❌ Ushbu e'lon topilmadi.",
            reply_markup=get_main_keyboard()
        )

    return

    '''
    if command.args:
        try:
            load_id = int(command.args)
            load = get_load_by_id(load_id)

            if load:
                username_text = (
                    f"👤 E'lon beruvchi: @{load['from']}\n\n"
                    if load['from'] else ""
                )

                await message.answer(
                    f"{username_text}{load['message']}",
                    reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
                        InlineKeyboardButton(
                            text="📞 Qo'ng'iroq 📞",
                            url=f"https://2l.uz/yuk_markaz.html?phone={get_phone(load['message'])}",
                            style="success"
                        )
                    ]]),
                )
            else:
                await message.answer(
                    "❌ Ushbu e'lon topilmadi.",
                    reply_markup=get_main_keyboard()
                )

        except ValueError:
            await message.answer("❌ E'lon ID noto‘g‘ri.")

        return
    '''

@router.message(F.text == "📦 E'lonlarni ko'rish")
async def show_regions(message: Message, state: FSMContext):
    if not await require_access(message):
        return
    await state.set_state(ElonState.choosing_region)
    await message.answer(
        "E'lonlar viloyatini tanlang",
        reply_markup=get_regions_keyboard()
    )

@router.message(F.text == "🔀 Yunalishni tanlash")
async def show_regions(message: Message, state: FSMContext):
    if not await require_access(message):
        return
    await state.set_state(ElonState.select_route)
    await message.answer(
        "1-nuqtani tanlang",
        reply_markup=get_regions_for_route_keyboard()
    )

@router.message(F.text == "/izlash")
async def show_regions(message: Message, state: FSMContext):
    if not await require_access(message):
        return
    await state.set_state(ElonState.choosing_region)
    await message.answer(
        "Viloyat buyicha yuklarni ko'rish",
        reply_markup=get_regions_keyboard()
    )