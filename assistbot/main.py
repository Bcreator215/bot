import telebot
from telebot.types import Message

TOKEN = "8417267038:AAHerPZ_JpLRSIoLYvyKQCPyAxlCr-vF_aA"
ADMIN_ID = 7707737828

bot = telebot.TeleBot(TOKEN)
user_list = []  # foydalanuvchilar ID ro‘yxati
current_target = None  # admin hozir kimga yozyapti
merge_mode = False  # birlashtirish rejimi


@bot.message_handler(func=lambda m: True)
def handle_all(message: Message):
    global current_target, merge_mode

    # Agar foydalanuvchi yozgan bo‘lsa (admin emas)
    if message.from_user.id != ADMIN_ID:
        user_id = message.chat.id
        if user_id not in user_list:
            user_list.append(user_id)

        # Admin uchun ko‘rsatish
        bot.send_message(
            ADMIN_ID,
            f"💬 <b>{message.from_user.first_name}</b> (@{message.from_user.username or 'username yo‘q'}) dan xabar:\n\n"
            f"{message.text}\n\n"
            f"Reply qilib yozsangiz, o‘sha foydalanuvchiga yuboriladi.",
            parse_mode="HTML"
        )

    # Agar admin yozgan bo‘lsa
    else:
        text = message.text.strip()

        # 1-foydalanuvchiga yozish
        if text == "/f":
            if user_list:
                current_target = user_list[0]
                merge_mode = False
                bot.reply_to(message, "🟢 1-foydalanuvchiga yozish rejimi yoqildi.")
            else:
                bot.reply_to(message, "❌ Hech kim yozmagan hali.")

        # keyingi foydalanuvchiga yozish
        elif text == "/s":
            if len(user_list) > 1:
                current_target = user_list[1]
                merge_mode = False
                bot.reply_to(message, "🟢 2-foydalanuvchiga yozish rejimi yoqildi.")
            else:
                bot.reply_to(message, "❌ 2-foydalanuvchi yo‘q hali.")

        # foydalanuvchilar ro‘yxatini ko‘rsatish
        elif text == "/list":
            if not user_list:
                bot.reply_to(message, "📭 Hozircha hech kim yozmagan.")
            else:
                txt = "👥 Foydalanuvchilar ro‘yxati:\n\n"
                for i, uid in enumerate(user_list, 1):
                    txt += f"{i}. ID: {uid}\n"
                bot.reply_to(message, txt)

        # barcha foydalanuvchilarga xabar yuborish
        elif text == "/merge":
            merge_mode = True
            current_target = None
            bot.reply_to(message, "🔁 Birlashtirilgan yozish rejimi yoqildi.\nEndi yozgan xabaringiz barcha foydalanuvchilarga boradi.")

        # yozishni to‘xtatish
        elif text == "/stop":
            merge_mode = False
            current_target = None
            bot.reply_to(message, "⛔ Yozish rejimi to‘xtatildi.")

        # reply qilib yozilsa (to‘g‘ridan foydalanuvchiga)
        elif message.reply_to_message and "dan xabar:" in message.reply_to_message.text:
            lines = message.reply_to_message.text.split('\n')
            name_line = lines[0]
            for uid in user_list:
                if str(uid) in message.reply_to_message.text:
                    bot.send_message(uid, f"👤 Admin: {text}")
                    bot.reply_to(message, "✅ Xabar yuborildi.")
                    return
            # fallback — agar ID topilmasa, oxirgi foydalanuvchiga yuborish
            if user_list:
                bot.send_message(user_list[-1], f"👤 Admin: {text}")
                bot.reply_to(message, "✅ Reply orqali xabar yuborildi.")

        # agar merge rejimida bo‘lsa
        elif merge_mode:
            if user_list:
                for uid in user_list:
                    try:
                        bot.send_message(uid, f"👑 Admin (Umumiy): {text}")
                    except Exception:
                        pass
                bot.reply_to(message, f"✅ {len(user_list)} foydalanuvchiga yuborildi.")
            else:
                bot.reply_to(message, "❌ Hech kim yo‘q hali.")

        # oddiy individual rejimda
        elif current_target:
            bot.send_message(current_target, f"👑 Admin: {text}")
            bot.reply_to(message, "✅ Xabar yuborildi.")

        else:
            bot.reply_to(message, "ℹ️ Avval /f, /s yoki /merge buyrug‘ini yuboring.")


print("🤖 Bot ishga tushdi...")
bot.infinity_polling()
