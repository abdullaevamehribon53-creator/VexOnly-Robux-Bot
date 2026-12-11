import telebot
from telebot import types
from datetime import datetime
from zoneinfo import ZoneInfo
import sqlite3
import os

TOKEN = os.getenv("9189375372:AAFAl7Vikx3Fu-3HnJWXYBI-pbTMiJU05a0")
ADMIN = 8944874355
CHANNEL = "@VexOnlyRobloxUz"

bot = telebot.TeleBot(TOKEN)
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

def ish_vaqti():
    now = datetime.now(ZoneInfo("Asia/Tashkent"))
    day = now.isoweekday()
    time = now.strftime("%H:%M")
    return day in [1, 3, 5, 7] and (
        "10:00" <= time <= "12:30" or
        "18:25" <= time <= "20:00"
    )

def menu(chat_id):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row("💎 Robux buyurtma qilish")
    markup.row("📋 Buyurtmalarim", "📢 Kanalimiz")
    markup.row("👨‍💻 Admin bilan bog‘lanish")
    bot.send_message(chat_id, "Kerakli bo‘limni tanlang:", reply_markup=markup)

@bot.message_handler(commands=["start"])
def start(message):
    try:
        member = bot.get_chat_member(CHANNEL, message.from_user.id)
        if member.status in ["left", "kicked"]:
            markup = types.InlineKeyboardMarkup()
            markup.add(types.InlineKeyboardButton(
                "📢 Kanalga obuna bo‘lish",
                url="https://t.me/VexOnlyRobloxUz"
            ))
            markup.add(types.InlineKeyboardButton(
                "✅ Tekshirish", callback_data="check"
            ))
            bot.send_message(
                message.chat.id,
                "Botdan foydalanish uchun kanalga obuna bo‘ling.",
                reply_markup=markup
            )
            return
    except Exception:
        bot.send_message(message.chat.id, "Kanal obunasini tekshirib bo‘lmadi.")
        return

    bot.send_message(message.chat.id, "👋 VEXONLY ROBUX BOT ga xush kelibsiz!")
    menu(message.chat.id)

@bot.callback_query_handler(func=lambda call: call.data == "check")
def check(call):
    try:
        member = bot.get_chat_member(CHANNEL, call.from_user.id)
        if member.status not in ["left", "kicked"]:
            bot.answer_callback_query(call.id, "Obuna tasdiqlandi!")
            menu(call.message.chat.id)
        else:
            bot.answer_callback_query(call.id, "Avval kanalga obuna bo‘ling!")
    except Exception:
        bot.answer_callback_query(call.id, "Tekshirishda xatolik!")

@bot.message_handler(func=lambda m: m.text == "📢 Kanalimiz")
def channel(message):
    bot.send_message(message.chat.id, "📢 https://t.me/VexOnlyRobloxUz")

@bot.message_handler(func=lambda m: m.text == "👨‍💻 Admin bilan bog‘lanish")
def admin_contact(message):
    bot.send_message(message.chat.id, "Murojaat uchun: @VexOnlyUz")

@bot.message_handler(func=lambda m: m.text == "💎 Robux buyurtma qilish")
def buy(message):
    if not ish_vaqti():
        bot.send_message(
            message.chat.id,
            "⏰ Hozir buyurtmalar qabul qilinmaydi.\n"
            "Ish kunlari: 1, 3, 5, 7.\n"
            "Ish vaqti: 10:00–12:30 va 18:25–20:00."
        )
        return

    text = """VEXONLY ROBUX NARXLARI 💸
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
🤝 Ushbu paketlar akkauntingizga kirib sotib olinadi.

‼️ Chek shart!

👨‍🏫 Murojaat uchun: @VexOnlyUz"""
    bot.send_message(message.chat.id, text)
    msg = bot.send_message(message.chat.id, "Roblox username'ingizni yozing:")
    bot.register_next_step_handler(msg, get_username)

def get_username(message):
    users[message.from_user.id] = {"username": message.text.strip()}
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    for amount in prices:
        markup.add(types.KeyboardButton(str(amount)))
    msg = bot.send_message(message.chat.id, "Kerakli Robux miqdorini tanlang:", reply_markup=markup)
    bot.register_next_step_handler(msg, get_amount)

def get_amount(message):
    try:
        amount = int(message.text.replace(" ", ""))
        if amount not in prices:
            raise ValueError
    except ValueError:
        msg = bot.send_message(message.chat.id, "Ro‘yxatdagi miqdorlardan birini tanlang.")
        bot.register_next_step_handler(msg, get_amount)
        return

    user = users.get(message.from_user.id)
    if not user:
        menu(message.chat.id)
        return

    user["amount"] = amount
    user["price"] = prices[amount]

    msg = bot.send_message(
        message.chat.id,
        f"📦 {amount} Robux\n💰 {prices[amount]}\n\n"
        "Buyurtmani yuborish uchun to‘lov chekini rasm qilib jo‘nating."
    )
    bot.register_next_step_handler(msg, get_receipt)

def get_receipt(message):
    if not message.photo:
        msg = bot.send_message(message.chat.id, "Chekni rasm shaklida yuboring.")
        bot.register_next_step_handler(msg, get_receipt)
        return

    user = users.get(message.from_user.id)
    if not user:
        menu(message.chat.id)
        return

    cursor = db.execute(
        "INSERT INTO orders (user_id, username, robux, price, status) VALUES (?, ?, ?, ?, ?)",
        (message.from_user.id, user["username"], user["amount"], user["price"], "Kutilmoqda")
    )
    order_id = cursor.lastrowid
    db.commit()

    markup = types.InlineKeyboardMarkup()
    markup.row(
        types.InlineKeyboardButton("✅ Qabul qilish", callback_data=f"accept_{order_id}"),
        types.InlineKeyboardButton("❌ Rad etish", callback_data=f"reject_{order_id}")
    )

    caption = (
        f"🛒 Yangi buyurtma #{order_id}\n"
        f"👤 {user['username']}\n"
        f"🆔 {message.from_user.id}\n"
        f"💎 {user['amount']} Robux\n"
        f"💰 {user['price']}"
    )

    bot.send_photo(ADMIN, message.photo[-1].file_id, caption=caption, reply_markup=markup)
    bot.send_message(message.chat.id, "✅ Buyurtmangiz adminga yuborildi!")
    menu(message.chat.id)

@bot.callback_query_handler(func=lambda call: call.data.startswith(("accept_", "reject_")))
def order_action(call):
    if call.from_user.id != ADMIN:
        bot.answer_callback_query(call.id, "Bu tugma faqat admin uchun!")
        return

    action, order_id = call.data.split("_")
    order_id = int(order_id)

    row = db.execute(
        "SELECT user_id, status FROM orders WHERE id=?", (order_id,)
    ).fetchone()

    if not row:
        bot.answer_callback_query(call.id, "Buyurtma topilmadi!")
        return

    if row[1] != "Kutilmoqda":
        bot.answer_callback_query(call.id, "Bu buyurtma avval ko‘rib chiqilgan!")
        return

    status = "Qabul qilindi" if action == "accept" else "Rad etildi"
    db.execute("UPDATE orders SET status=? WHERE id=?", (status, order_id))
    db.commit()

    bot.send_message(row[0], f"Buyurtma #{order_id}: {status}.")

    bot.edit_message_reply_markup(
        call.message.chat.id,
        call.message.message_id,
        reply_markup=None
    )
    bot.answer_callback_query(call.id, status)

@bot.message_handler(func=lambda m: m.text == "📋 Buyurtmalarim")
def my_orders(message):
    rows = db.execute(
        "SELECT id, robux, price, status FROM orders WHERE user_id=? ORDER BY id DESC",
        (message.from_user.id,)
    ).fetchall()

    if not rows:
        bot.send_message(message.chat.id, "Sizda hali buyurtmalar yo‘q.")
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
