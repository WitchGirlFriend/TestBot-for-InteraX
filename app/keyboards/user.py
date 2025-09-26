from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton


def main_menu_kb():
    builder = InlineKeyboardBuilder()
    builder.button(text="📦 Каталог", callback_data="open_catalog")
    builder.button(text="🛒 Корзина", callback_data="open_cart")
    builder.adjust(2)
    return builder.as_markup()


def catalog_item_kb(item_id: int):
    builder = InlineKeyboardBuilder()
    builder.button(text="➕ Добавить в корзину", callback_data=f"add_to_cart:{item_id}")
    builder.button(text="◀ Назад", callback_data="back_to_catalog")
    builder.adjust(1)
    return builder.as_markup()


def cart_item_kb(item_id: int):
    builder = InlineKeyboardBuilder()
    builder.button(text="❌ Удалить из корзины", callback_data=f"remove_from_cart:{item_id}")
    builder.button(text="◀ Назад в корзину", callback_data="back_to_cart")
    builder.adjust(1)
    return builder.as_markup()