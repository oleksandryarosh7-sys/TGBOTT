from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

main_menu = ReplyKeyboardMarkup(keyboard=[
    [KeyboardButton(text="🪙 Обменять валюту")],
    [KeyboardButton(text="👥 Вступить в группу")],
    [KeyboardButton(text="📞 Поддержка")]
], resize_keyboard=True)

admin_menu = ReplyKeyboardMarkup(keyboard=[
    [KeyboardButton(text="📋 Мои заявки")],
    [KeyboardButton(text="🪙 Обменять валюту"), KeyboardButton(text="📞 Поддержка")]
], resize_keyboard=True)

pairs_kb = ReplyKeyboardMarkup(keyboard=[
    [KeyboardButton(text="USDT/UAH"), KeyboardButton(text="USDC/UAH")],
    [KeyboardButton(text="BTC/UAH"), KeyboardButton(text="ETH/UAH")],
    [KeyboardButton(text="🔙 Главное меню")]
], resize_keyboard=True)

support_group_kb = ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="Вступить в группу", url="https://t.me/exchange_brd")],
        [KeyboardButton(text="🔙 Назад")]
    ],
    resize_keyboard=True)

def order_actions_kb(order_id: int):
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Подтвердить", callback_data=f"confirm_{order_id}"),
            InlineKeyboardButton(text="❌ Отменить", callback_data=f"cancel_{order_id}")
        ]
    ])