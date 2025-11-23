from collections import defaultdict
from typing import Any, Dict, List, Optional, Set

# ==== Значения по умолчанию ====

DEFAULT_CHANNEL = "@testplaygroundwatermark"
DEFAULT_WATERMARK = "FLP STONE"

# ==== Основные хранилища (в памяти) ====

# Канал, куда постит каждый пользователь
user_channels: Dict[int, str] = defaultdict(lambda: DEFAULT_CHANNEL)

# Текст водяного знака для каждого пользователя
user_watermarks: Dict[int, str] = defaultdict(lambda: DEFAULT_WATERMARK)

# Кеш подготовленного поста:
# post_cache[user_id] = {"media": [...], "caption": "..."}
post_cache: Dict[int, Dict[str, Any]] = {}

# Буфер альбомов (media_group)
# album_buffer[user_id] = {
#   "messages": [Message, ...],
#   "shown": bool,
#   "status_msg_id": Optional[int],
# }
album_buffer: Dict[int, Dict[str, Any]] = defaultdict(
    lambda: {"messages": [], "shown": False, "status_msg_id": None}
)

# Таймеры для альбомов (если используешь)
album_timers: Dict[int, Any] = defaultdict(lambda: None)

# Сообщения пользователя (для последующей уборки)
user_messages: Dict[int, List[int]] = defaultdict(list)

# Сообщения бота
bot_messages: Dict[int, List[int]] = defaultdict(list)

# Сообщения предпросмотра поста
preview_messages: Dict[int, List[int]] = defaultdict(list)

# Сообщения, которые нельзя удалять
protected_messages: Dict[int, Set[int]] = defaultdict(set)

# Флаг "идёт публикация" — защита от двойного нажатия "Опубликовать"
publishing_in_progress: Dict[int, bool] = defaultdict(lambda: False)

# Последнее меню (id сообщения)
last_menu_message: Dict[int, Optional[int]] = defaultdict(lambda: None)

# Сообщение со статусом обработки (id)
processing_status_msg: Dict[int, Optional[int]] = defaultdict(lambda: None)


# ==== Старые хелперы, которые ждёт settings.py ====


def get_prefs(user_id: int) -> dict:
    """
    Вернуть настройки пользователя в старом формате.
    Сейчас: канал + водяной знак.
    """
    return {
        "channel": user_channels[user_id],
        "watermark": user_watermarks[user_id],
    }


def update_prefs(
    user_id: int,
    wm_text: Optional[str] = None,
    channel: Optional[str] = None,
) -> None:
    """
    Обновить настройки пользователя.
    Пример старого вызова:
        update_prefs(user_id, wm_text="Новый текст")
        update_prefs(user_id, channel="@мой_канал")
    """
    if wm_text is not None:
        user_watermarks[user_id] = wm_text
    if channel is not None:
        user_channels[user_id] = channel


def add_channel(user_id: int, channel: str) -> None:
    """
    Старый интерфейс: добавить канал пользователю.
    Сейчас просто сохраняем один канал.
    """
    user_channels[user_id] = channel


def list_channels(user_id: int | None = None) -> list[dict]:
    """
    Старый интерфейс: получить список каналов.

    В старом коде list_channels() вызывалась БЕЗ аргументов:
        for c in list_channels():
            c["chat_id"], c["title"]

    Поэтому:
    - делаем user_id необязательным
    - возвращаем список словарей с ключами "chat_id" и "title"
    """

    # Если передали user_id — берём канал из user_channels
    if user_id is not None:
        ch = user_channels[user_id]
    else:
        # если user_id не передан — используем дефолтный канал
        ch = DEFAULT_CHANNEL

    if not ch:
        return []

    return [
        {
            "chat_id": ch,
            "title": ch,  # пока просто используем имя/юзернейм как title
        }
    ]