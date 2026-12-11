
import os
import sqlite3
import logging
from datetime import datetime
from zoneinfo import ZoneInfo

import telebot
from telebot import types

# TOKEN GitHub Secrets ichidagi BOT_TOKEN dan olinadi
TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
    raise RuntimeError("BOT_TOKEN GitHub Secrets ichida topilmadi!")

ADMIN = 8944874355
CHANNEL = "@VexOnlyRobloxUz"
CHANNEL_URL = "https://t.me/VexOnlyRobloxUz"

bot = telebot.TeleBot(TOKEN)
logging.basicConfig(level=logging.INFO)

# Ma'lumotlar bazasi
db = sqlite3.connect("orders.db", check_same_thread=False)

db.execute("""
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    username TEXT,
    robux INTEGER,
    price TEXT,
    status TEXT
)
""")
db.commit()

# Robux narxlari
prices = {
    40: "8 000 so‘m",
    80: "16 000 so‘m",
    400: "81 000 so‘m",
    800: "163 000 so‘m",
    1200: "245 000 so‘m",
    1700: "327 000 so‘m",
    3150: "572 000 so‘m",
    4500: "816 000 so‘m",
    10000: "1 633 000 so‘m",
    22500: "3 266 000 so‘m"
}

users = {}


# Ish vaqti
def ish_vaqti():
    now = datetime.now(ZoneInfo("Asia/Tashkent"))
    day = now.isoweekday()
    time = now.strftime("%H:%M")

    return day in [1, 3, 5, 7] and (
        "10:00" <= time <= "12:30"
        or "18:25" <= time <= "20:00"
    )


# Obunani tekshirish
def obuna_bormi(user_id):
    try:
        member = bot.get_chat_member(CHANNEL, user_id)
        return member.status not in ["left", "kicked"]
    except Exception:
        return False


# Asosiy menyu
def menu(chat_id):
    markup = types.ReplyKeyboardMarkup(
        resize_keyboard=True
    )

    markup.row("💎 Robux buyurtma qilish")
    markup.row("📋 Buyurtmalarim", "📢 Kanalimiz")
    markup.row("👨‍💻 Admin bilan bog‘lanish")

    bot.send_message(
        chat_id,
        "Kerakli bo‘limni tanlang:",
        reply_markup=markup
    )


# Obuna bo‘lish oynasi
def obuna_oynasi(chat_id):
    markup = types.InlineKeyboardMarkup()

    markup.add(
        types.InlineKeyboardButton(
            "📢 Kanalga obuna bo‘lish",
            url=CHANNEL_URL
        )
    )

    markup.add(
        types.InlineKeyboardButton(
            "✅ Tekshirish",
            callback_data="check"
        )
    )

    bot.send_message(
        chat_id,
        "Botdan foydalanish uchun kanalimizga obuna bo‘ling.",
        reply_markup=markup
    )


# START
@bot.message_handler(commands=["start"])
def start(message):
    if not obuna_bormi(message.from_user.id):
        obuna_oynasi(message.chat.id)
        return

    bot.send_message(
        message.chat.id,
        "👋 VEXONLY ROBUX BOT ga xush kelibsiz!"
    )
    menu(message.chat.id)


# Obunani qayta tekshirish
@bot.callback_query_handler(func=lambda call: call.data == "check")
def check(call):
    if obuna_bormi(call.from_user.id):
        bot.answer_callback_query(
            call.id,
            "Obuna tasdiqlandi!"
        )
        menu(call.message.chat.id)
    else:
        bot.answer_callback_query(
            call.id,
            "Avval kanalga obuna bo‘ling!"
        )


# Kanal
@bot.message_handler(
    func=lambda m: m.text == "📢 Kanalimiz"
)
def channel(message):
    bot.send_message(
        message.chat.id,
        CHANNEL_URL
    )


# Admin bilan bog‘lanish
@bot.message_handler(
    func=lambda m: m.text == "👨‍💻 Admin bilan bog‘lanish"
)
def admin_contact(message):
    bot.send_message(
        message.chat.id,
        "Murojaat uchun: @VexOnlyUz"
    )


# Buyurtma boshlash
@bot.message_handler(
    func=lambda m: m.text == "💎 Robux buyurtma qilish"
)
def buy(message):
    if not obuna_bormi(message.from_user.id):
        obuna_oynasi(message.chat.id)
        return

    if not ish_vaqti():
        bot.send_message(
            message.chat.id,
            "⏰ Hozir buyurtmalar qabul qilinmaydi.\n\n"
            "Ish kunlari: Dushanba, Chorshanba, "
            "Juma va Yakshanba.\n"
            "Ish vaqti: 10:00–12:30 va 18:25–20:00."
        )
        return

    price_text = """VEXONLY ROBUX NARXLARI 💸
Robux Sotuv narxi
40 8 000 so‘m
80 16 000 so‘m
400 81 000 so‘m
800 163 000 so‘m
1 200 245 000 so‘m
1 700 327 000 so‘m
3 150 572 000 so‘m
4 500 816 000 so‘m
10 000 1 633 000 so‘m
22 500 3 266 000 so‘m

‼️ Chek shart!

👨‍🏫 Murojaat uchun: @VexOnlyUz

⚠️ Roblox parolingizni yoki tasdiqlash kodingizni hech kimga yubormang."""

    bot.send_message(message.chat.id, price_text)

    msg = bot.send_message(
        message.chat.id,
        "Roblox username'ingizni yozing:"
    )

    bot.register_next_step_handler(
        msg,
        get_username
    )


# Username olish
def get_username(message):
    if not message.text or message.text.startswith("/"):
        msg = bot.send_message(
            message.chat.id,
            "Iltimos, Roblox username'ingizni matn shaklida yozing."
        )
        bot.register_next_step_handler(msg, get_username)
        return

    username = message.text.strip()

    if len(username) > 20:
        msg = bot.send_message(
            message.chat.id,
            "Username juda uzun. Qayta yozing."
        )
        bot.register_next_step_handler(msg, get_username)
        return

    users[message.from_user.id] = {
        "username": username
    }

    markup = types.ReplyKeyboardMarkup(
        resize_keyboard=True
    )

    for amount in prices:
        markup.add(types.KeyboardButton(str(amount)))

    msg = bot.send_message(
        message.chat.id,
        "Kerakli Robux miqdorini tanlang:",
        reply_markup=markup
    )

    bot.register_next_step_handler(
        msg,
        get_amount
    )


# Robux miqdorini olish
def get_amount(message):
    try:
        amount = int(message.text.replace(" ", ""))

        if amount not in prices:
            raise ValueError

    except (ValueError, AttributeError):
        msg = bot.send_message(
            message.chat.id,
            "Ro‘yxatdagi miqdorlardan birini tanlang."
        )
        bot.register_next_step_handler(msg, get_amount)
        return

    user = users.get(message.from_user.id)

    if not user:
        menu(message.chat.id)
        return

    user["amount"] = amount
    user["price"] = prices[amount]

    markup = types.ReplyKeyboardMarkup(
        resize_keyboard=True
    )
    markup.add("❌ Bekor qilish")

    msg = bot.send_message(
        message.chat.id,
        f"📦 {amount} Robux\n"
        f"💰 {prices[amount]}\n\n"
        "To‘lov chekini rasm shaklida yuboring.\n"
        "Parol yoki tasdiqlash kodini yubormang.",
        reply_markup=markup
    )

    bot.register_next_step_handler(
        msg,
        get_receipt
    )


# Chek rasmini olish
def get_receipt(message):
    if message.text == "❌ Bekor qilish":
        users.pop(message.from_user.id, None)
        menu(message.chat.id)
        return

    if not message.photo:
        msg = bot.send_message(
            message.chat.id,
            "Chekni rasm shaklida yuboring."
        )
        bot.register_next_step_handler(msg, get_receipt)
        return

    user = users.get(message.from_user.id)

    if not user:
        menu(message.chat.id)
        return

    cursor = db.execute(
        """
        INSERT INTO orders
        (user_id, username, robux, price, status)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            message.from_user.id,
            user["username"],
            user["amount"],
            user["price"],
            "Kutilmoqda"
        )
    )

    order_id = cursor.lastrowid
    db.commit()

    markup = types.InlineKeyboardMarkup()

    markup.row(
        types.InlineKeyboardButton(
            "✅ Qabul qilish",
            callback_data=f"accept_{order_id}"
        ),
        types.InlineKeyboardButton(
            "❌ Rad etish",
            callback_data=f"reject_{order_id}"
        )
    )

    caption = (
        f"🛒 Yangi buyurtma #{order_id}\n"
        f"👤 Roblox: {user['username']}\n"
        f"🆔 ID: {message.from_user.id}\n"
        f"💎 {user['amount']} Robux\n"
        f"💰 {user['price']}\n"
        f"📌 Holat: Kutilmoqda"
    )

    bot.send_photo(
        ADMIN,
        message.photo[-1].file_id,
        caption=caption,
        reply_markup=markup
    )

    bot.send_message(
        message.chat.id,
        "✅ Buyurtmangiz adminga yuborildi!"
    )

    users.pop(message.from_user.id, None)
    menu(message.chat.id)


# Admin buyurtmani tasdiqlashi yoki rad etishi
@bot.callback_query_handler(
    func=lambda call: call.data.startswith(
        ("accept_", "reject_")
    )
)
def order_action(call):
    if call.from_user.id != ADMIN:
        bot.answer_callback_query(
            call.id,
            "Bu tugma faqat admin uchun!"
        )
        return

    action, order_id = call.data.split("_")
    order_id = int(order_id)

    row = db.execute(
        "SELECT user_id, status FROM orders WHERE id=?",
        (order_id,)
    ).fetchone()

    if not row:
        bot.answer_callback_query(
            call.id,
            "Buyurtma topilmadi!"
        )
        return

    if row[1] != "Kutilmoqda":
        bot.answer_callback_query(
            call.id,
            "Bu buyurtma avval ko‘rib chiqilgan!"
        )
        return

    status = (
        "Qabul qilindi"
        if action == "accept"
        else "Rad etildi"
    )

    db.execute(
        "UPDATE orders SET status=? WHERE id=?",
        (status, order_id)
    )
    db.commit()

    bot.send_message(
        row[0],
        f"📦 Buyurtma #{order_id}\n"
        f"Holati: {status}"
    )

    bot.edit_message_reply_markup(
        call.message.chat.id,
        call.message.message_id,
        reply_markup=None
    )

    bot.answer_callback_query(call.id, status)


# Buyurtmalar tarixi
@bot.message_handler(
    func=lambda m: m.text == "📋 Buyurtmalarim"
)
def my_orders(message):
    rows = db.execute(
        """
        SELECT id, robux, price, status
        FROM orders
        WHERE user_id=?
        ORDER BY id DESC
        """,
        (message.from_user.id,)
    ).fetchall()

    if not rows:
        bot.send_message(
            message.chat.id,
            "Sizda hali buyurtmalar yo‘q."
        )
        return

    text = "📋 BUYURTMALARIM:\n\n"

    for order in rows:
        text += (
            f"#{order[0]} | {order[1]} Robux\n"
            f"💰 {order[2]}\n"
            f"📌 {order[3]}\n\n"
        )

    bot.send_message(message.chat.id, text)


print("VEXONLY ROBUX BOT ISHGA TUSHDI!")

bot.infinity_polling(skip_pending=True)
