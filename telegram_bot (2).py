import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command, StateFilter
from aiogram.utils.keyboard import ReplyKeyboardBuilder
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage

# ====== НАСТРОЙКИ ======
BOT_TOKEN = "9046507928:AAFikahRQ86X1DpqlViW97Pu4m0eNyBNnD4"

# ====== ИНИЦИАЛИЗАЦИЯ ======
logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

# Состояния
class KeyState(StatesGroup):
    waiting_for_key = State()

# Пользователи, которые "прошли" проверку (но никто не пройдёт)
authorized_users = set()

# ====== КЛАВИАТУРЫ ======
def main_menu():
    builder = ReplyKeyboardBuilder()
    builder.button(text="🔑 Вставить ключ")
    builder.button(text="📋 Мой ключ")
    builder.button(text="ℹ️ О боте")
    builder.button(text="🎲 Случайное число")
    builder.button(text="😂 Шутка")
    builder.button(text="❓ Помощь")
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True)

def cancel_keyboard():
    builder = ReplyKeyboardBuilder()
    builder.button(text="❌ Отмена")
    return builder.as_markup(resize_keyboard=True)

# ====== ХЕНДЛЕРЫ ======
@dp.message(Command("start"))
async def cmd_start(message: types.Message, state: FSMContext):
    user_id = message.from_user.id
    if user_id not in authorized_users:
        await message.answer(
            "🔐 Для начала пользования ботом введи ключ:",
            reply_markup=types.ReplyKeyboardRemove()
        )
        await state.set_state(KeyState.waiting_for_key)
    else:
        await message.answer("👋 С возвращением!", reply_markup=main_menu())

@dp.message(StateFilter(KeyState.waiting_for_key))
async def process_key(message: types.Message, state: FSMContext):
    # Абсолютно любой ключ не подходит
    await message.answer(
        "❌ Ключ не подходит!\n\n"
        "Никакие ключи, числа, текст и что угодно не принимаются.\n"
        "Попробуй ещё раз:",
    )
    # Состояние остаётся, чтобы снова ждать ключ

@dp.message(F.text == "🔑 Вставить ключ")
async def insert_key(message: types.Message, state: FSMContext):
    if message.from_user.id not in authorized_users:
        await message.answer("Сначала нужно ввести ключ через /start")
        return
    await message.answer("🔑 Отправь свой ключ:", reply_markup=cancel_keyboard())
    await state.set_state(KeyState.waiting_for_key)

@dp.message(F.text == "📋 Мой ключ")
async def show_key(message: types.Message):
    if message.from_user.id not in authorized_users:
        await message.answer("Сначала введи ключ через /start")
        return
    await message.answer("У тебя нет действующего ключа. Все ключи не подходят.")

@dp.message(F.text == "ℹ️ О боте")
async def about(message: types.Message):
    if message.from_user.id not in authorized_users:
        await message.answer("Сначала введи ключ через /start")
        return
    await message.answer("🤖 Бот, который никогда не принимает ключи.")

@dp.message(F.text == "🎲 Случайное число")
async def random_number(message: types.Message):
    if message.from_user.id not in authorized_users:
        await message.answer("Сначала введи ключ через /start")
        return
    import random
    num = random.randint(1, 100)
    await message.answer(f"🎲 Твоё число: **{num}**", parse_mode="Markdown")

@dp.message(F.text == "😂 Шутка")
async def joke(message: types.Message):
    if message.from_user.id not in authorized_users:
        await message.answer("Сначала введи ключ через /start")
        return
    jokes = [
        "Почему программисты путают Хэллоуин и Рождество? Потому что Oct 31 == Dec 25",
        "Сколько программистов нужно, чтобы вкрутить лампочку? Ни одного — это аппаратная проблема.",
        "Я не ленивый, я в режиме энергосбережения."
    ]
    import random
    await message.answer(random.choice(jokes))

@dp.message(F.text == "❓ Помощь")
async def help_cmd(message: types.Message):
    if message.from_user.id not in authorized_users:
        await message.answer("Сначала введи ключ через /start")
        return
    await message.answer("📋 Используй кнопки меню.", reply_markup=main_menu())

@dp.message()
async def any_message(message: types.Message, state: FSMContext):
    user_id = message.from_user.id
    current_state = await state.get_state()
    if current_state == KeyState.waiting_for_key:
        # Уже обработано выше
        return
    if user_id not in authorized_users:
        await message.answer("🔐 Для начала пользования ботом введи ключ. Напиши /start")
    else:
        await message.answer("Не понял 😕 Используй кнопки меню.")

# ====== ЗАПУСК ======
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
