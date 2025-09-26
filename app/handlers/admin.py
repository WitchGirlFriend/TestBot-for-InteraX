from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from app.db.session import AsyncSessionLocal
from app.db.models import Product
from app.keyboards.admin import admin_main_kb, delete_product_kb
from app.config import ADMIN_IDS
from aiogram.fsm.state import StatesGroup, State

class AddProductFSM(StatesGroup):
    waiting_for_name = State()
    waiting_for_price = State()
    waiting_for_image = State()

router = Router()

@router.message(F.text == "/admin")
async def admin_panel(message: Message):
    if message.from_user.id != ADMIN_IDS:
        await message.answer("Нет доступа")
        return
    await message.answer("Панель администратора:", reply_markup=admin_main_kb())

@router.callback_query(F.data == "admin_add_product")
async def admin_add_product(callback: CallbackQuery, state: FSMContext):
    if callback.from_user.id != ADMIN_IDS:
        await callback.answer("Нет доступа", show_alert=True)
        return

    await callback.message.answer("Введите название товара:")
    await state.set_state(AddProductFSM.waiting_for_name)
    await callback.answer()

@router.message(AddProductFSM.waiting_for_name)
async def process_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Введите цену товара (числом):")
    await state.set_state(AddProductFSM.waiting_for_price)

@router.message(AddProductFSM.waiting_for_price)
async def process_price(message: Message, state: FSMContext):
    try:
        price = float(message.text)
    except ValueError:
        await message.answer("Пожалуйста, введите цену числом.")
        return

    await state.update_data(price=price)
    await message.answer("Отправьте ссылку на изображение или file_id:")
    await state.set_state(AddProductFSM.waiting_for_image)

@router.message(AddProductFSM.waiting_for_image)
async def process_image(message: Message, state: FSMContext):
    data = await state.get_data()
    image = message.text

    new_product = Product(
        name=data['name'],
        price=data['price'],
        image_file_id=image
    )

    async with AsyncSessionLocal() as session:
        session.add(new_product)
        await session.commit()

    await message.answer(f"✅ Товар добавлен:\n\n<b>{data['name']}</b>\nЦена: {data['price']}₽")
    await state.clear()

@router.callback_query(F.data == "admin_delete_product")
async def admin_delete_product(callback: CallbackQuery):
    if callback.from_user.id != ADMIN_IDS:
        await callback.answer("Нет доступа", show_alert=True)
        return

    async with AsyncSessionLocal() as session:
        result = await session.execute(Product.__table__.select())
        products = result.fetchall()

    if not products:
        await callback.message.answer("Нет товаров для удаления.")
        return

    await callback.message.answer("Выберите товар для удаления:", reply_markup=delete_product_kb(products))
    await callback.answer()

@router.callback_query(F.data.startswith("admin_remove_"))
async def remove_product(callback: CallbackQuery):
    if callback.from_user.id != ADMIN_IDS:
        await callback.answer("Нет доступа", show_alert=True)
        return

    product_id = int(callback.data.split("_")[2])

    async with AsyncSessionLocal() as session:
        product = await session.get(Product, product_id)
        if not product:
            await callback.message.answer("Товар не найден.")
            return

        await session.delete(product)
        await session.commit()

    await callback.message.answer(f"✅ Товар «{product.name}» удалён.")
    await callback.answer()
