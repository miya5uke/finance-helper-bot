from aiogram import F, Router, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
import database as db
import keyboards as kb

router = Router()

class AddExpense(StatesGroup):
    waiting_for_amount = State()
    waiting_for_category = State()
    waiting_for_description = State()

@router.message(Command("start"))
async def cmd_start(message: types.Message):
    db.add_user(message.from_user.id, message.from_user.username)
    await message.answer(
        "Привет! Я Финансовый помощник.\n"
        "Я помогу учитывать твои доходы и расходы.\n"
        "Используй кнопки ниже или просто напиши '-500 такси'.",
        reply_markup=kb.main_kb
    )

@router.message(Command("help"))
async def cmd_help(message: types.Message):
    await message.answer(
        "Доступные команды:\n"
        "/start - Начало работы\n"
        "/add - Добавить операцию (пошагово)\n"
        "/report - История за месяц\n"
        "/stats - Статистика по категориям"
    )

@router.message(F.text.in_({"➕ Доход", "➖ Расход"}))
async def add_transaction_start(message: types.Message, state: FSMContext):
    trans_type = "income" if message.text == "➕ Доход" else "expense"
    await state.update_data(trans_type=trans_type)
    await state.set_state(AddExpense.waiting_for_amount)
    await message.answer("Введите сумму:")

@router.message(AddExpense.waiting_for_amount)
async def add_transaction_amount(message: types.Message, state: FSMContext):
    try:
        amount = float(message.text.replace(",", "."))
        await state.update_data(amount=amount)
        await state.set_state(AddExpense.waiting_for_category)
        await message.answer("Выберите категорию:", reply_markup=kb.expense_categories_kb)
    except ValueError:
        await message.answer("Пожалуйста, введите число (например, 500).")

@router.callback_query(AddExpense.waiting_for_category, F.data.startswith("cat_"))
async def add_transaction_category(callback: types.CallbackQuery, state: FSMContext):
    category = callback.data.split("_")[1]
    await state.update_data(category=category)
    await state.set_state(AddExpense.waiting_for_description)
    await callback.message.edit_text(f"Категория: {category}. Введите описание (или отправьте '-'):")

@router.message(AddExpense.waiting_for_description)
async def add_transaction_finish(message: types.Message, state: FSMContext):
    description = message.text if message.text != "-" else ""
    data = await state.get_data()
    db.add_transaction(
        user_id=message.from_user.id,
        trans_type=data['trans_type'],
        amount=data['amount'],
        category=data['category'],
        description=description
    )
    await state.clear()
    await message.answer("✅ Запись добавлена!", reply_markup=kb.main_kb)

@router.message(F.text.regexp(r'^[+-]?\d+\s+.+'))
async def smart_add(message: types.Message):
    text = message.text
    parts = text.split(maxsplit=1)
    amount_part = parts[0]
    description = parts[1] if len(parts) > 1 else ""

    trans_type = "expense" if amount_part.startswith('-') else "income"
    amount = abs(float(amount_part.replace(',', '.')))

    category = "Прочее"
    low_desc = description.lower()
    if any(word in low_desc for word in ['еда', 'обед', 'продукты', 'кофе']):
        category = "Еда"
    elif any(word in low_desc for word in ['такси', 'метро', 'бензин']):
        category = "Транспорт"

    db.add_transaction(message.from_user.id, trans_type, amount, category, description)
    await message.answer(f"✅ Записано: {'Доход' if trans_type=='income' else 'Расход'} - {amount}₽ ({category})", reply_markup=kb.main_kb)

@router.message(F.text == "📊 Отчет")
async def report(message: types.Message):
    transactions = db.get_transactions(message.from_user.id, period_days=30)
    if not transactions:
        await message.answer("За последний месяц операций не было.")
        return

    report_lines = ["📋 *История операций за месяц:*"]
    for t in transactions[:10]:
        emoji = "🟢" if t[0] == 'income' else "🔴"
        report_lines.append(f"{emoji} {t[1]}₽ | {t[2]} | {t[3] or '-'}")
    await message.answer("\n".join(report_lines), parse_mode="Markdown")
@router.message(F.text == "📈 Статистика")
async def stats(message: types.Message):
    transactions = db.get_transactions(message.from_user.id, period_days=30)
    if not transactions:
        await message.answer("За последний месяц нет операций.")
        return

    total_income = sum(t[1] for t in transactions if t[0] == 'income')
    total_expense = sum(t[1] for t in transactions if t[0] == 'expense')
    balance = total_income - total_expense

    # Статистика по категориям расходов
    expenses_by_cat = {}
    for t in transactions:
        if t[0] == 'expense':
            cat = t[2]
            expenses_by_cat[cat] = expenses_by_cat.get(cat, 0) + t[1]

    # Формируем сообщение
    lines = ["📊 *Статистика за месяц*",
             f"💰 Доходы: {total_income} ₽",
             f"💸 Расходы: {total_expense} ₽",
             f"📦 Баланс: {balance} ₽",
             "\n*Расходы по категориям*:"]
    if expenses_by_cat:
        for cat, amount in sorted(expenses_by_cat.items(), key=lambda x: x[1], reverse=True):
            lines.append(f"  • {cat}: {amount} ₽")
    else:
        lines.append("  Нет расходов")

    await message.answer("\n".join(lines), parse_mode="Markdown")
import csv
import io
from aiogram import F, Router, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import BufferedInputFile
import database as db
import keyboards as kb

router = Router()

class AddExpense(StatesGroup):
    waiting_for_amount = State()
    waiting_for_category = State()
    waiting_for_description = State()

@router.message(Command("start"))
async def cmd_start(message: types.Message):
    db.add_user(message.from_user.id, message.from_user.username)
    await message.answer(
        "Привет! Я Финансовый помощник.\n"
        "Я помогу учитывать твои доходы и расходы.\n"
        "Используй кнопки ниже или просто напиши '-500 такси'.",
        reply_markup=kb.main_kb
    )

@router.message(Command("help"))
async def cmd_help(message: types.Message):
    await message.answer(
        "📘 *Инструкция*\n\n"
        "Как пользоваться:\n"
        "• Напишите сумму и категорию в одном сообщении, например:\n"
        "  `-500 такси` или `+3000 зарплата`\n"
        "• Используйте кнопки под полем ввода для пошагового добавления.\n"
        "• Команды:\n"
        "  /start – начать работу\n"
        "  /help – эта инструкция\n"
        "  /report – история за месяц\n"
        "  /stats – статистика с диаграммой\n"
        "  /export – выгрузить все операции в CSV\n"
        "Все данные хранятся в безопасности.",
        parse_mode="Markdown"
    )

@router.message(Command("export"))
async def export_csv(message: types.Message):
    transactions = db.get_all_transactions(message.from_user.id)
    if not transactions:
        await message.answer("Нет операций для экспорта.")
        return

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Тип", "Сумма", "Категория", "Описание", "Дата"])
    for t in transactions:
        writer.writerow([
            "Доход" if t[0] == "income" else "Расход",
            t[1],
            t[2],
            t[3] or "",
            t[4]
        ])

    csv_bytes = output.getvalue().encode('utf-8-sig')
    file = BufferedInputFile(csv_bytes, filename="transactions.csv")
    await message.answer_document(file, caption="📁 Экспорт транзакций")

@router.message(F.text.in_({"➕ Доход", "➖ Расход"}))
async def add_transaction_start(message: types.Message, state: FSMContext):
    trans_type = "income" if message.text == "➕ Доход" else "expense"
    await state.update_data(trans_type=trans_type)
    await state.set_state(AddExpense.waiting_for_amount)
    await message.answer("Введите сумму:")

@router.message(AddExpense.waiting_for_amount)
async def add_transaction_amount(message: types.Message, state: FSMContext):
    try:
        amount = float(message.text.replace(",", "."))
        await state.update_data(amount=amount)
        await state.set_state(AddExpense.waiting_for_category)
        await message.answer("Выберите категорию:", reply_markup=kb.expense_categories_kb)
    except ValueError:
        await message.answer("Пожалуйста, введите число (например, 500).")

@router.callback_query(AddExpense.waiting_for_category, F.data.startswith("cat_"))
async def add_transaction_category(callback: types.CallbackQuery, state: FSMContext):
    category = callback.data.split("_")[1]
    await state.update_data(category=category)
    await state.set_state(AddExpense.waiting_for_description)
    await callback.message.edit_text(f"Категория: {category}. Введите описание (или отправьте '-'):")

@router.message(AddExpense.waiting_for_description)
async def add_transaction_finish(message: types.Message, state: FSMContext):
    description = message.text if message.text != "-" else ""
    data = await state.get_data()
    db.add_transaction(
        user_id=message.from_user.id,
        trans_type=data['trans_type'],
        amount=data['amount'],
        category=data['category'],
        description=description
    )
    await state.clear()
    await message.answer("✅ Запись добавлена!", reply_markup=kb.main_kb)

@router.message(F.text.regexp(r'^[+-]?\d+\s+.+'))
async def smart_add(message: types.Message):
    text = message.text
    parts = text.split(maxsplit=1)
    amount_part = parts[0]
    description = parts[1] if len(parts) > 1 else ""

    trans_type = "expense" if amount_part.startswith('-') else "income"
    amount = abs(float(amount_part.replace(',', '.')))

    category = "Прочее"
    low_desc = description.lower()
    if any(word in low_desc for word in ['еда', 'обед', 'продукты', 'кофе']):
        category = "Еда"
    elif any(word in low_desc for word in ['такси', 'метро', 'бензин']):
        category = "Транспорт"

    db.add_transaction(message.from_user.id, trans_type, amount, category, description)
    await message.answer(f"✅ Записано: {'Доход' if trans_type=='income' else 'Расход'} - {amount}₽ ({category})", reply_markup=kb.main_kb)

@router.message(F.text == "📊 Отчет")
async def report(message: types.Message):
    transactions = db.get_transactions(message.from_user.id, period_days=30)
    if not transactions:
        await message.answer("За последний месяц операций не было.")
        return

    report_lines = ["📋 *История операций за месяц:*"]
    for t in transactions[:10]:
        emoji = "🟢" if t[0] == 'income' else "🔴"
        report_lines.append(f"{emoji} {t[1]}₽ | {t[2]} | {t[3] or '-'}")
    await message.answer("\n".join(report_lines), parse_mode="Markdown")

@router.message(F.text == "📈 Статистика")
async def stats(message: types.Message):
    transactions = db.get_transactions(message.from_user.id, period_days=30)
    if not transactions:
        await message.answer("За последний месяц нет операций.")
        return

    total_income = sum(t[1] for t in transactions if t[0] == 'income')
    total_expense = sum(t[1] for t in transactions if t[0] == 'expense')
    balance = total_income - total_expense

    expenses_by_cat = {}
    for t in transactions:
        if t[0] == 'expense':
            cat = t[2]
            expenses_by_cat[cat] = expenses_by_cat.get(cat, 0) + t[1]

    text = (f"📊 *Статистика за месяц*\n"
            f"💰 Доходы: {total_income} ₽\n"
            f"💸 Расходы: {total_expense} ₽\n"
            f"📦 Баланс: {balance} ₽\n\n"
            f"*Расходы по категориям*:\n")

    if expenses_by_cat:
        max_amount = max(expenses_by_cat.values())
        for cat, amount in sorted(expenses_by_cat.items(), key=lambda x: x[1], reverse=True):
            bar_length = int(20 * amount / max_amount) if max_amount > 0 else 0
            bar = "█" * bar_length
            text += f"• {cat}: {amount} ₽ {bar}\n"
    else:
        text += "Нет расходов"

    await message.answer(text, parse_mode="Markdown")