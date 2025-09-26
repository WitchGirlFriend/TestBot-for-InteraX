from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup
from app.db.session import AsyncSessionLocal
from app.db.models import Product, CartItem
from aiogram.types import InputMediaPhoto

router = Router()
# app/handlers/user.py

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup
from app.db.session import AsyncSessionLocal
from app.db.models import Product, CartItem

router = Router()

# Команда /catalog
@router.message(F.text == "/catalog")
async def show_catalog(message: Message):
    async with AsyncSessionLocal() as session:
        products = (await session.execute(
            Product.__table__.select()
        )).fetchall()

    if not products:
        await message.answer("Каталог пуст 😔")
        return

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=product.name, callback_data=f"product_{product.id}")]
            for (product,) in products
        ]
    )

    await message.answer("Выберите модель из каталога:", reply_markup=keyboard)

# Показать карточку товара
@router.callback_query(F.data.startswith("product_"))
async def show_product_card(callback: CallbackQuery):
    product_id = int(callback.data.split("_")[1])

    async with AsyncSessionLocal() as session:
        product = await session.get(Product, product_id)

    if not product:
        await callback.message.answer("Товар не найден 😕")
        return

    text = f"<b>{product.name}</b>\nЦена: {product.price}₽"

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🛒 Добавить в корзину", callback_data=f"add_{product.id}")]
        ]
    )

    await callback.message.answer_photo(
        photo=product.image_url,
        caption=text,
        reply_markup=keyboard,
        parse_mode="HTML"
    )

    await callback.answer()

# Добавить в корзину
@router.callback_query(F.data.startswith("add_"))
async def add_to_cart(callback: CallbackQuery):
    product_id = int(callback.data.split("_")[1])
    user_id = callback.from_user.id

    async with AsyncSessionLocal() as session:
        # Проверка: есть ли уже в корзине
        existing = await session.execute(
            CartItem.__table__.select().where(
                (CartItem.user_id == user_id) & (CartItem.product_id == product_id)
            )
        )
        if existing.fetchone():
            await callback.answer("Этот товар уже в корзине 🧺", show_alert=True)
            return

        session.add(CartItem(user_id=user_id, product_id=product_id))
        await session.commit()

    await callback.answer("Добавлено в корзину ✅", show_alert=True)


# Команда /cart
@router.message(F.text == "/cart")
async def show_cart(message: Message):
    user_id = message.from_user.id

    async with AsyncSessionLocal() as session:
        result = await session.execute(
            CartItem.__table__.join(Product).select().where(CartItem.user_id == user_id)
        )
        cart_items = result.fetchall()

    if not cart_items:
        await message.answer("Ваша корзина пуста 🧺")
        return

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=item.Product.name, callback_data=f"cartitem_{item.Product.id}")]
            for item in cart_items
        ]
    )

    await message.answer("Ваши товары в корзине:", reply_markup=keyboard)


# Карточка товара из корзины
@router.callback_query(F.data.startswith("cartitem_"))
async def show_cart_item(callback: CallbackQuery):
    product_id = int(callback.data.split("_")[1])
    user_id = callback.from_user.id

    async with AsyncSessionLocal() as session:
        product = await session.get(Product, product_id)

    if not product:
        await callback.message.answer("Товар не найден 😕")
        return

    text = f"<b>{product.name}</b>\nЦена: {product.price}₽"

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="❌ Удалить из корзины", callback_data=f"remove_{product.id}")]
        ]
    )

    await callback.message.answer_photo(
        photo=product.image_url,
        caption=text,
        reply_markup=keyboard,
        parse_mode="HTML"
    )
    await callback.answer()


# Удаление товара из корзины
@router.callback_query(F.data.startswith("remove_"))
async def remove_from_cart(callback: CallbackQuery):
    product_id = int(callback.data.split("_")[1])
    user_id = callback.from_user.id

    async with AsyncSessionLocal() as session:
        await session.execute(
            CartItem.__table__.delete().where(
                (CartItem.user_id == user_id) & (CartItem.product_id == product_id)
            )
        )
        await session.commit()

    await callback.answer("Удалено из корзины ✅", show_alert=True)
    await callback.message.delete()