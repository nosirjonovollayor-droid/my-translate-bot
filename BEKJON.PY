import asyncio
import os
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from deep_translator import GoogleTranslator
import easyocr

# 1. SOZLAMALAR
TOKEN = "8416787238:AAGT4FE45Vx7LTZkWmXa83bhT0YXP-sq7TU"
KANAL_ID = "@bekjonerkinov09"  # Kanal silkasi
KANAL_URL = "https://t.me/bekjonerkinov09"
OPERATOR = "@Bekjon0717"

logging.basicConfig(level=logging.INFO)
bot = Bot(token=TOKEN)
dp = Dispatcher()

# OCR tizimi
print("OCR tizimi yuklanmoqda, kuting...")
reader = easyocr.Reader(['uz', 'en'])

# A'zolikni tekshirish funksiyasi
async def check_sub(user_id: int):
    try:
        member = await bot.get_chat_member(chat_id=KANAL_ID, user_id=user_id)
        if member.status in ["member", "administrator", "creator"]:
            return True
        return False
    except:
        return False

# Kanalga a'zo bo'lish klaviaturasi
def sub_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(text="📢 Kanalga qo'shilish", url=KANAL_URL))
    builder.row(types.InlineKeyboardButton(text="✅ Tekshirish", callback_data="check_subscription"))
    builder.row(types.InlineKeyboardButton(text="👨‍💻 Operator", url=f"https://t.me/{OPERATOR.replace('@', '')}"))
    return builder.as_markup()

@dp.message(Command("start"))
async def start_cmd(message: types.Message):
    is_sub = await check_sub(message.from_user.id)
    if is_sub:
        await message.answer(f"Xush kelibsiz! Matn yuboring yoki rasm tashlang.\nOperator: {OPERATOR}")
    else:
        await message.answer("Botdan foydalanish uchun kanalimizga a'zo bo'lishingiz kerak:", reply_markup=sub_keyboard())

@dp.callback_query(F.data == "check_subscription")
async def check_callback(call: types.CallbackQuery):
    is_sub = await check_sub(call.from_user.id)
    if is_sub:
        await call.message.edit_text("Rahmat! Endi botdan foydalanishingiz mumkin. Matn yoki rasm yuboring.")
    else:
        await call.answer("Siz hali a'zo bo'lmadingiz! ❌", show_alert=True)

@dp.message(F.photo)
async def photo_translate(message: types.Message):
    if not await check_sub(message.from_user.id):
        return await message.answer("Botdan foydalanish uchun kanalga a'zo bo'ling!", reply_markup=sub_keyboard())

    status = await message.answer("Rasmdagi matnni o'qiyapman, kuting...")
    photo = message.photo[-1]
    file = await bot.get_file(photo.file_id)
    file_path = f"temp_{message.from_user.id}.jpg"
    await bot.download_file(file.file_path, file_path)

    try:
        result = reader.readtext(file_path, detail=0)
        text = " ".join(result)
        if not text.strip():
            await status.edit_text("Rasmdan matn topolmadim.")
            return

        translated = GoogleTranslator(source='auto', target='uz').translate(text)
        await status.edit_text(f"📝 Topilgan matn: {text}\n\n✅ Tarjimasi:\n{translated}\n\nYordam uchun: {OPERATOR}")
    except Exception as e:
        await status.edit_text(f"Xatolik bo'ldi: {e}")
    finally:
        if os.path.exists(file_path): os.remove(file_path)

@dp.message(F.text)
async def text_translate(message: types.Message):
    if not await check_sub(message.from_user.id):
        return await message.answer("Botdan foydalanish uchun kanalga a'zo bo'ling!", reply_markup=sub_keyboard())

    text = message.text
    try:
        to_en = GoogleTranslator(source='auto', target='en').translate(text)
        if to_en.lower() == text.lower():
            final = GoogleTranslator(source='auto', target='uz').translate(text)
            await message.reply(f"🇺🇿 O'zbekcha:\n{final}\n\nBog'lanish: {OPERATOR}")
        else:
            await message.reply(f"🇬🇧 English:\n{to_en}\n\nBog'lanish: {OPERATOR}")
    except:
        await message.reply("Tarjimada xatolik bo'ldi.")

async def main():
    print("Bot ishga tushdi!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())