import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart
from aiogram.types import WebAppInfo
from aiogram.utils.keyboard import InlineKeyboardBuilder

TOKEN = "8685139055:AAEioPXrMKmghpDtzogXnbgzSgOwMLlCtTQ"
WEBAPP_URL = "https://miniapp-pro.onrender.com"

bot = Bot(TOKEN)
dp = Dispatcher()

@dp.message(CommandStart())
async def start(message: types.Message):
    kb = InlineKeyboardBuilder()
    kb.button(text="🚀 BOSISH", web_app=WebAppInfo(url=WEBAPP_URL))
    await message.answer("👇 Bos:", reply_markup=kb.as_markup())

async def main():
    await dp.start_polling(bot)

asyncio.run(main())