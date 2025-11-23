from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def get_settings_menu():
    buttons = [
        [InlineKeyboardButton(text="📡 Установить канал", callback_data="set_channel")],
        [InlineKeyboardButton(text="✍️ Установить вотермарк", callback_data="setmark_text")],
        [InlineKeyboardButton(text="ℹ️ Инфо", callback_data="info")],
        [InlineKeyboardButton(text="❌ Закрыть меню", callback_data="hide_menu")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

# NEW: клавиатура со списком сохранённых каналов
def channels_kb(items: list[tuple[int, str]]) -> InlineKeyboardMarkup:
    rows = [[InlineKeyboardButton(text=title[:64], callback_data=f"pick_channel:{chat_id}")]
            for chat_id, title in items]
    rows.append([InlineKeyboardButton(text="➕ Перешли сообщение из нового канала", callback_data="how_link")])
    return InlineKeyboardMarkup(inline_keyboard=rows)
