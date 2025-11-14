from aiogram import Router, F, types
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.filters import Command
from config import ADMIN_CHAT_ID
from keyboards import main_menu, admin_menu, pairs_kb, order_actions_kb
from db import create_order, get_orders_by_status, update_order_status

router = Router()

class OrderFSM(StatesGroup):
    pair = State()
    amount = State()
    address = State()

@router.message(Command("start"))
async def cmd_start(msg: types.Message, state: FSMContext):
    await state.clear()
    if msg.from_user.id == ADMIN_CHAT_ID:
        await msg.answer("Добро пожаловать, админ!", reply_markup=admin_menu)
    else:
        await msg.answer("Привет! Рад тебя видеть! Выбери действие:", reply_markup=main_menu)

@router.message(lambda m: m.text == "👥 Вступить в группу")
async def join_group(msg: types.Message):
    await msg.answer("Вот ссылка на нашу Telegram-группу:\nhttps://t.me/exchange_brd")


@router.message(lambda m: m.text == "🪙 Обменять валюту")
async def start_exchange(msg: types.Message, state: FSMContext):
    await msg.answer("Выбери валютную пару:", reply_markup=pairs_kb)

@router.message(lambda m: m.text == "🔙 Главное меню")
async def go_back_to_main(msg: types.Message, state: FSMContext):
    await state.clear()  # сброс состояния FSM
    if msg.from_user.id == ADMIN_CHAT_ID:
        await msg.answer("Главное меню:", reply_markup=admin_menu)
    else:
        await msg.answer("Главное меню:", reply_markup=main_menu)

@router.message(lambda m: m.text in ["USDT/UAH", "USDC/UAH", "BTC/UAH", "ETH/UAH"])
async def pair_chosen(msg: types.Message, state: FSMContext):
    await state.set_state(OrderFSM.amount)
    await state.update_data(pair=msg.text)
    await msg.answer("Введи сумму для обмена:")

@router.message(lambda m: m.text == "🔙 Главное меню")
async def go_back_to_main(msg: types.Message, state: FSMContext):
    await state.clear()  # сброс состояния FSM
    if msg.from_user.id == ADMIN_CHAT_ID:
        await msg.answer("Главное меню:", reply_markup=admin_menu)
    else:
        await msg.answer("Главное меню:", reply_markup=main_menu)

@router.message(OrderFSM.amount)
async def amount_chosen(msg: types.Message, state: FSMContext):
    await state.set_state(OrderFSM.address)
    await state.update_data(amount=msg.text)
    await msg.answer("Введи адрес кошелька для получения:")

@router.message(lambda m: m.text == "🔙 Главное меню")
async def go_back_to_main(msg: types.Message, state: FSMContext):
    await state.clear()  # сброс состояния FSM
    if msg.from_user.id == ADMIN_CHAT_ID:
        await msg.answer("Главное меню:", reply_markup=admin_menu)
    else:
        await msg.answer("Главное меню:", reply_markup=main_menu)

@router.message(OrderFSM.address)
async def address_entered(msg: types.Message, state: FSMContext):
    data = await state.get_data()
    await create_order(msg.from_user.id, data["pair"], data["amount"], msg.text)

    text = (
        f"🆕 Новая заявка:"
        f"👤 Пользователь: @{msg.from_user.username or msg.from_user.id}"
        f"💱 Пара: {data['pair']}"
        f"💵 Сумма: {data['amount']}"
        f"🏦 Адрес: {msg.text}"
    )
    await msg.bot.send_message(ADMIN_CHAT_ID, text)

    await msg.answer("Заявка отправлена! Администратор скоро свяжется с вами.", reply_markup=main_menu)
    await state.clear()

@router.message(lambda m: m.text == "📞 Поддержка")
async def support(msg: types.Message):
    await msg.answer("Свяжитесь с администратором: @yar_brd")

@router.message(lambda m: m.text == "📋 Мои заявки")
async def view_orders(msg: types.Message):
    if msg.from_user.id != ADMIN_CHAT_ID:
        await msg.answer("⛔ Доступ запрещён.")
        return

    orders = await get_orders_by_status("pending")
    if not orders:
        await msg.answer("Нет новых заявок.")
        return

    for order in orders:
        text = (
            f"🆔 #{order[0]}"
            f"👤 User ID: {order[1]}"
            f"💱 Пара: {order[2]}"
            f"💵 Сумма: {order[3]}"
            f"🏦 Адрес: {order[4]}"
            f"📌 Статус: {order[5]}"
        )
        await msg.answer(text, reply_markup=order_actions_kb(order_id=order[0]))

@router.callback_query(F.data.startswith("confirm_"))
async def confirm_order(callback: types.CallbackQuery):
    if callback.from_user.id != ADMIN_CHAT_ID:
        await callback.answer("⛔ Нет доступа", show_alert=True)
        return

    order_id = int(callback.data.split("_")[1])
    await update_order_status(order_id, "confirmed")
    await callback.message.edit_reply_markup()
    await callback.answer("✅ Заявка подтверждена")
    await callback.message.answer(f"Заявка #{order_id} переведена в статус ✅ Confirmed")

@router.callback_query(F.data.startswith("cancel_"))
async def cancel_order(callback: types.CallbackQuery):
    if callback.from_user.id != ADMIN_CHAT_ID:
        await callback.answer("⛔ Нет доступа", show_alert=True)
        return

    order_id = int(callback.data.split("_")[1])
    await update_order_status(order_id, "cancelled")
    await callback.message.edit_reply_markup()
    await callback.answer("❌ Заявка отменена")
    await callback.message.answer(f"Заявка #{order_id} переведена в статус ❌ Cancelled")

@router.message(lambda m: m.text == "🔙 Главное меню")
async def go_back_to_main(msg: types.Message, state: FSMContext):
    await state.clear()  # сброс состояния FSM
    if msg.from_user.id == ADMIN_CHAT_ID:
        await msg.answer("Главное меню:", reply_markup=admin_menu)
    else:
        await msg.answer("Главное меню:", reply_markup=main_menu)
