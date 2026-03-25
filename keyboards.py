from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

main_kb = ReplyKeyboardMarkup(keyboard=[
    [KeyboardButton(text="➕ Доход"), KeyboardButton(text="➖ Расход")],
    [KeyboardButton(text="📊 Отчет"), KeyboardButton(text="📈 Статистика")]
], resize_keyboard=True)

expense_categories_kb = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="🍔 Еда", callback_data="cat_Еда"),
     InlineKeyboardButton(text="🚇 Транспорт", callback_data="cat_Транспорт")],
    [InlineKeyboardButton(text="🎉 Развлечения", callback_data="cat_Развлечения"),
     InlineKeyboardButton(text="🏠 Жилье", callback_data="cat_Жилье")],
    [InlineKeyboardButton(text="➕ Другое", callback_data="cat_Другое")]
])
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

main_kb = ReplyKeyboardMarkup(keyboard=[
    [KeyboardButton(text="➕ Доход"), KeyboardButton(text="➖ Расход")],
    [KeyboardButton(text="📊 Отчет"), KeyboardButton(text="📈 Статистика")]
], resize_keyboard=True)

expense_categories_kb = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="🍔 Еда", callback_data="cat_Еда"),
     InlineKeyboardButton(text="🚇 Транспорт", callback_data="cat_Транспорт")],
    [InlineKeyboardButton(text="🎉 Развлечения", callback_data="cat_Развлечения"),
     InlineKeyboardButton(text="🏠 Жилье", callback_data="cat_Жилье")],
    [InlineKeyboardButton(text="➕ Другое", callback_data="cat_Другое")]
])