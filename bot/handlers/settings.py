from __future__ import annotations
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State

from bot.storage import get_prefs, update_prefs, add_channel, list_channels
from bot.utils.channel_permissions import check_admin_permissions
from bot.keyboards.settings import get_settings_menu, channels_kb

router = Router(name="settings")

class SG(StatesGroup):
    waiting_wm_text = State()

@router.message(Command("settings"))
@router.message(F.text == "⚙️ Настройки")
async def open_settings(msg: Message):
    await msg.answer("Настройки:", reply_markup=get_settings_menu())

@router.callback_query(F.data == "set_channel")
async def set_channel(cb: CallbackQuery):
    items = [(c["chat_id"], c["title"]) for c in list_channels()]
    if items:
        await cb.message.edit_text("Выбери канал для публикации или пришли новый:",
                                   reply_markup=channels_kb(items))
    else:
        await cb.message.edit_text("Перешли сюда ЛЮБОЕ сообщение из нужного канала — проверю админство и запомню.")
    await cb.answer()

@router.callback_query(F.data.startswith("pick_channel:"))
async def pick_existing(cb: CallbackQuery):
    chat_id = int(cb.data.split(":", 1)[1])
    update_prefs(cb.from_user.id, channel_id=chat_id)
    await cb.message.edit_text(f"✅ Канал выбран: <code>{chat_id}</code>")
    await cb.answer()

@router.callback_query(F.data == "how_link")
async def how_link(cb: CallbackQuery):
    await cb.message.edit_text("Перешли боту ЛЮБОЕ сообщение из канала. "
                               "Я проверю, что и ты, и я — админы, и сохраню канал.")
    await cb.answer()

@router.message(F.forward_from_chat)
async def link_via_forward(msg: Message):
    chat = msg.forward_from_chat
    if not chat or chat.type not in {"channel", "supergroup"}:
        await msg.answer("Нужен канал (или супергруппа). Перешли сообщение из канала.")
        return

    chat_id = chat.id
    title = chat.title or str(chat_id)

    if not await bot_is_admin(msg.bot, chat_id):
        await msg.answer("❌ Я не админ в этом канале. Добавь меня админом и перешли сообщение ещё раз.")
        return
    if not await is_admin(msg.bot, chat_id, msg.from_user.id):
        await msg.answer("❌ Ты не админ в этом канале.")
        return

    add_channel(chat_id, title, msg.from_user.id)
    update_prefs(msg.from_user.id, channel_id=chat_id, channel_title=title)
    await msg.answer(f"✅ Канал сохранён: {title}\nТеперь можно публиковать.")

# ✍️ Установить вотермарк — запросить текст и сохранить
@router.callback_query(F.data == "setmark_text")
async def setmark_text(cb: CallbackQuery, state: FSMContext):
    await state.set_state(SG.waiting_wm_text)
    await cb.message.edit_text("Введи текст для водяного знака (до 64 символов).")
    await cb.answer()

@router.message(SG.waiting_wm_text)
async def got_wm_text(msg: Message, state: FSMContext):
    text = (msg.text or "").strip()[:64]
    if not text:
        await msg.answer("Пусто. Введи любой текст для водяного знака.")
        return
    update_prefs(msg.from_user.id, wm_text=text)
    await msg.answer(f"✅ Текст сохранён: <code>{text}</code>")
    await state.clear()

@router.callback_query(F.data == "info")
async def info(cb: CallbackQuery):
    await cb.message.edit_text("Это меню настроек: выбор канала и текст водяного знака.")
    await cb.answer()

@router.callback_query(F.data == "hide_menu")
async def hide_menu(cb: CallbackQuery):
    try:
        await cb.message.delete()
    except Exception:
        await cb.message.edit_text("Меню скрыто.")
    await cb.answer()
