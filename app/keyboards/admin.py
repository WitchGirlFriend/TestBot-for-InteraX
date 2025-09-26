from aiogram.utils.keyboard import InlineKeyboardBuilder

def admin_main_kb():
    builder = InlineKeyboardBuilder()
    builder.button(text="➕ Добавить товар", callback_data="admin_add_product")
    builder.button(text="❌ Удалить товар", callback_data="admin_delete_product")
    builder.adjust(1)
    return builder.as_markup()

def delete_product_kb(products: list):
    builder = InlineKeyboardBuilder()
    for product in products:
        builder.button(text=product.name, callback_data=f"admin_remove_{product.id}")
    builder.adjust(1)
    return builder.as_markup()
