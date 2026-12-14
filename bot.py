import os
import telebot
from telebot import types
import sqlite3
import time
import threading

BOT_TOKEN = os.environ.get("BOT_TOKEN", "ضع_توكن_البوت_هنا")
GROUP_USERNAME = "referralgrop"
ADMIN_ID = 8797944327

START_BONUS = 1
REWARD_PER_PROOF = 1

COST_NORMAL_POST = 2
COST_PIN_1H = 5
COST_PIN_6H = 15
COST_PIN_24H = 30

STARS_PACKAGES = {
    "pack_5":  {"points": 5,  "stars": 10,  "label": "⭐ 5 نقاط = 10 نجوم"},
    "pack_15": {"points": 15, "stars": 25,  "label": "🌟 15 نقطة = 25 نجمة"},
    "pack_50": {"points": 50, "stars": 75,  "label": "👑 50 نقطة = 75 نجمة"}
}

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")

conn = sqlite3.connect("referral_x.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY, username TEXT, points INTEGER DEFAULT 0, pin_mode INTEGER DEFAULT 0)")
cursor.execute("CREATE TABLE IF NOT EXISTS tasks (task_id INTEGER PRIMARY KEY AUTOINCREMENT, owner_id INTEGER, owner_username TEXT, title TEXT, link TEXT, remaining_slots INTEGER DEFAULT 5)")
cursor.execute("CREATE TABLE IF NOT EXISTS proofs (proof_id INTEGER PRIMARY KEY AUTOINCREMENT, task_id INTEGER, worker_id INTEGER, worker_username TEXT, status TEXT DEFAULT 'pending')")
conn.commit()

cursor.execute("SELECT COUNT(*) FROM tasks")
if cursor.fetchone()[0] == 0:
    cursor.execute("INSERT INTO tasks (owner_id, owner_username, title, link, remaining_slots) VALUES (?, ?, ?, ?, ?)", (ADMIN_ID, "Referral x Admin", "RollerCoin (+1000 Satoshi Bonus)", "https://rollercoin.com/?r=mrhoyl0c", 999))
    cursor.execute("INSERT INTO tasks (owner_id, owner_username, title, link, remaining_slots) VALUES (?, ?, ?, ?, ?)", (ADMIN_ID, "Referral x Admin", "MinerGo Mining Bot", "https://t.me/minergonewbot?start=ref_727NETOK", 999))
    conn.commit()

def get_user(user_id, username=""):
    cursor.execute("SELECT user_id, username, points, pin_mode FROM users WHERE user_id = ?", (user_id,))
    user = cursor.fetchone()
    if not user:
        cursor.execute("INSERT INTO users (user_id, username, points, pin_mode) VALUES (?, ?, ?, 0)", (user_id, username, START_BONUS))
        conn.commit()
        return (user_id, username, START_BONUS, 0)
    return user

def update_points(user_id, delta):
    cursor.execute("UPDATE users SET points = points + ? WHERE user_id = ?", (delta, user_id))
    conn.commit()

def set_pin_mode(user_id, hours):
    cursor.execute("UPDATE users SET pin_mode = ? WHERE user_id = ?", (hours, user_id))
    conn.commit()

def main_menu():
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("🎯 كسب نقاط مجانًا (مهام)", callback_data="earn_points"),
        types.InlineKeyboardButton("➕ أضف رابطك للمهام", callback_data="add_task"),
        types.InlineKeyboardButton("📌 باقات التثبيت المميز", callback_data="pin_menu"),
        types.InlineKeyboardButton("⭐ شحن نقاط بالنجوم", callback_data="buy_stars"),
        types.InlineKeyboardButton("💰 رصيدي وقوانين البوت", callback_data="my_balance")
    )
    return markup

@bot.message_handler(commands=["start"], chat_types=["private"])
def send_welcome(message):
    user = get_user(message.from_user.id, message.from_user.username or message.from_user.first_name)
    text = (
        f"🚀 <b>أهلاً بك في بوت Referral x الرسمي!</b>\n"
        f"Welcome to <b>Referral x Official Bot</b>!\n\n"
        f"💰 <b>رصيدك الحالي / Your Balance:</b> <code>{user[2]} نقطة</code> (يشمل هدية البداية +{START_BONUS} نقطة 🎁)\n\n"
        f"📌 <b>كيف يعمل النظام؟</b>\n"
        f"• نشر رابط عادي في المجموعة يكلف <b>{COST_NORMAL_POST} نقطة</b> فقط.\n"
        f"• <b>للعمل المجاني:</b> أنجز مهام الأعضاء (ادخل روابطهم وأرسل لقطة شاشة) لتربح <b>+{REWARD_PER_PROOF} نقطة</b> عن كل إحالة بلا حدود! 🎯\n"
        f"• <b>للنشر السريع:</b> يمكنك شحن النقاط بنجوم تيليجرام ⭐ وتثبيت إعلانك في أعلى المجموعة! 🔥"
    )
    bot.send_message(message.chat.id, text, reply_markup=main_menu())

@bot.callback_query_handler(func=lambda call: True)
def handle_callbacks(call):
    uid = call.from_user.id
    uname = call.from_user.username or call.from_user.first_name
    user = get_user(uid, uname)

    if call.data == "back_main":
        bot.edit_message_text(f"🏠 <b>القائمة الرئيسية | رصيدك:</b> <code>{user[2]} نقطة</code>", call.message.chat.id, call.message.message_id, reply_markup=main_menu())

    elif call.data == "my_balance":
        text = (
            f"💳 <b>بطاقة حسابك في Referral x:</b>\n\n"
            f"👤 الاسم: {uname}\n"
            f"💰 الرصيد المتاح: <b>{user[2]} نقطة</b>\n\n"
            f"📊 <b>جدول الأسعار والمكافآت:</b>\n"
            f"• هدية الدخول لأول مرة: +{START_BONUS} نقطة\n"
            f"• إتمام مهمة إحالة موثقة: +{REWARD_PER_PROOF} نقطة\n"
            f"• نشر رابط عادي: -{COST_NORMAL_POST} نقطة\n"
            f"• نشر + تثبيت لمدة ساعة: -{COST_PIN_1H} نقاط\n"
            f"• نشر + تثبيت لمدة 6 ساعات: -{COST_PIN_6H} نقطة\n"
            f"• نشر + تثبيت لمدة 24 ساعة: -{COST_PIN_24H} نقطة"
        )
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("🔙 رجوع", callback_data="back_main"))
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=markup)

    elif call.data == "buy_stars":
        markup = types.InlineKeyboardMarkup(row_width=1)
        for key, pkg in STARS_PACKAGES.items():
            markup.add(types.InlineKeyboardButton(pkg["label"], callback_data=f"pay_{key}"))
        markup.add(types.InlineKeyboardButton("🔙 رجوع", callback_data="back_main"))
        bot.edit_message_text("⭐ <b>شحن النقاط الفوري بنجوم تيليجرام (Telegram Stars):</b>\n\nاختر الباقة المناسبة وسيُضاف الرصيد لحسابك فورًا:", call.message.chat.id, call.message.message_id, reply_markup=markup)

    elif call.data.startswith("pay_pack_"):
        pkg_key = call.data.replace("pay_", "")
        pkg = STARS_PACKAGES[pkg_key]
        prices = [types.LabeledPrice(label=f"{pkg['points']} Points", amount=pkg["stars"])]
        bot.send_invoice(uid, f"شحن {pkg['points']} نقطة - Referral x", f"إضافة {pkg['points']} نقطة إلى رصيدك في مجموعة Referral x.", pkg_key, "", "XTR", prices)

    elif call.data == "pin_menu":
        markup = types.InlineKeyboardMarkup(row_width=1)
        markup.add(
            types.InlineKeyboardButton(f"📌 تثبيت لمدة 1 ساعة ({COST_PIN_1H} نقاط)", callback_data="setpin_1"),
            types.InlineKeyboardButton(f"🔥 تثبيت لمدة 6 ساعات ({COST_PIN_6H} نقطة)", callback_data="setpin_6"),
            types.InlineKeyboardButton(f"👑 تثبيت لمدة 24 ساعة ({COST_PIN_24H} نقطة)", callback_data="setpin_24"),
            types.InlineKeyboardButton("🔙 رجوع", callback_data="back_main")
        )
        bot.edit_message_text(f"📌 <b>خدمة التثبيت المميز في أعلى المجموعة!</b>\nرصيدك الحالي: <b>{user[2]} نقطة</b>\n\nاختر مدة التثبيت المطلوبة ثم أرسل إعلانك في المجموعة:", call.message.chat.id, call.message.message_id, reply_markup=markup)

    elif call.data.startswith("setpin_"):
        hours = int(call.data.split("_")[1])
        cost = COST_PIN_1H if hours == 1 else (COST_PIN_6H if hours == 6 else COST_PIN_24H)
        if user[2] < cost:
            bot.answer_callback_query(call.id, f"❌ رصيدك غير كافٍ! تحتاج {cost} نقاط.", show_alert=True)
            return
        set_pin_mode(uid, hours)
        bot.answer_callback_query(call.id, "✅ تم تفعيل وضع التثبيت لإعلانك القادم!", show_alert=True)
        bot.send_message(uid, f"🎉 <b>تم تفعيل وضع التثبيت لمدة {hours} ساعة!</b>\nاذهب الآن إلى @{GROUP_USERNAME} وأرسل رابط إحالتك، وسيتم تثبيته تلقائيًا! 📌")

    elif call.data == "earn_points":
        cursor.execute("SELECT task_id, owner_username, title, link FROM tasks WHERE remaining_slots > 0 AND owner_id != ? ORDER BY task_id DESC LIMIT 6", (uid,))
        rows = cursor.fetchall()
        if not rows:
            bot.answer_callback_query(call.id, "لا توجد مهام متاحة حاليًا، أضف مهمتك أو عد بعد قليل!", show_alert=True)
            return
        markup = types.InlineKeyboardMarkup(row_width=1)
        for r in rows:
            markup.add(types.InlineKeyboardButton(f"🔗 {r[2]} (بواسطة {r[1]})", callback_data=f"dotask_{r[0]}"))
        markup.add(types.InlineKeyboardButton("🔙 رجوع", callback_data="back_main"))
        bot.edit_message_text(f"🎯 <b>اختر إحدى المهام التالية لإتمامها وكسب +{REWARD_PER_PROOF} نقطة مجانًا:</b>", call.message.chat.id, call.message.message_id, reply_markup=markup)

    elif call.data.startswith("dotask_"):
        tid = int(call.data.split("_")[1])
        cursor.execute("SELECT title, link FROM tasks WHERE task_id = ?", (tid,))
        task = cursor.fetchone()
        if not task:
            return
        msg = bot.send_message(uid, f"📌 <b>المهمة:</b> {task[0]}\n🔗 <b>الرابط:</b> {task[1]}\n\n1️⃣ ادخل الرابط وسجّل بحساب واحد حقيقي.\n2️⃣ التقط <b>صورة شاشة (Screenshot)</b> تثبت التسجيل.\n3️⃣ أرسل الصورة هنا الآن ليتم تأكيدها:")
        bot.register_next_step_handler(msg, receive_proof, tid)

    elif call.data.startswith("approve_") or call.data.startswith("reject_"):
        action, pid, worker_id = call.data.split("_")
        pid, worker_id = int(pid), int(worker_id)
        cursor.execute("SELECT status, task_id FROM proofs WHERE proof_id = ?", (pid,))
        pr = cursor.fetchone()
        if not pr or pr[0] != "pending":
            bot.answer_callback_query(call.id, "تمت معالجة هذا الإثبات مسبقًا.")
            return
        if action == "approve":
            cursor.execute("UPDATE proofs SET status = 'approved' WHERE proof_id = ?", (pid,))
            cursor.execute("UPDATE tasks SET remaining_slots = remaining_slots - 1 WHERE task_id = ?", (pr[1],))
            update_points(worker_id, REWARD_PER_PROOF)
            bot.edit_message_caption("✅ <b>تم قبول الإثبات وإضافة النقطة للعضو!</b>", call.message.chat.id, call.message.message_id)
            bot.send_message(worker_id, f"🎉 <b>تهانينا!</b> تم تأكيد إثباتك وإضافة <b>+{REWARD_PER_PROOF} نقطة</b> إلى رصيدك!")
        else:
            cursor.execute("UPDATE proofs SET status = 'rejected' WHERE proof_id = ?", (pid,))
            conn.commit()
            bot.edit_message_caption("❌ <b>تم رفض الإثبات.</b>", call.message.chat.id, call.message.message_id)
            bot.send_message(worker_id, "❌ <b>للأسف، تم رفض إثباتك من صاحب الرابط لأنه غير مكتمل أو مزيف.</b>")

    elif call.data == "add_task":
        if user[2] < 3 and uid != ADMIN_ID:
            bot.answer_callback_query(call.id, "❌ تحتاج 3 نقاط لإضافة رابطك في قائمة المهام (يجلب لك 5 إحالات موثقة).", show_alert=True)
            return
        msg = bot.send_message(uid, "✍️ أرسل الآن <b>اسم الموقع أو البوت</b> متبوعًا بالرابط في رسالة واحدة (مثال: RollerCoin https://rollercoin.com/?r=mrhoyl0c):")
        bot.register_next_step_handler(msg, save_new_task)

def save_new_task(message):
    uid = message.from_user.id
    uname = message.from_user.username or message.from_user.first_name
    if not message.text or "http" not in message.text:
        bot.send_message(uid, "❌ صيغة غير صحيحة، تأكد من إرسال الاسم والرابط يبدأ بـ http.", reply_markup=main_menu())
        return
    parts = message.text.split("http", 1)
    title = parts[0].strip() or "مهمة تبادل"
    link = "http" + parts[1].strip()
    if uid != ADMIN_ID:
        update_points(uid, -3)
    cursor.execute("INSERT INTO tasks (owner_id, owner_username, title, link, remaining_slots) VALUES (?, ?, ?, ?, 5)", (uid, uname, title, link))
    conn.commit()
    bot.send_message(uid, "✅ <b>تمت إضافة مهمتك بنجاح!</b> ستظهر للأعضاء حتى تحصل على 5 إحالات موثقة.", reply_markup=main_menu())

def receive_proof(message, task_id):
    uid = message.from_user.id
    uname = message.from_user.username or message.from_user.first_name
    if not message.photo:
        bot.send_message(uid, "❌ يرجى إرسال صورة شاشة (Screenshot) فقط.", reply_markup=main_menu())
        return
    cursor.execute("SELECT owner_id, title FROM tasks WHERE task_id = ?", (task_id,))
    task = cursor.fetchone()
    if not task:
        return
    cursor.execute("INSERT INTO proofs (task_id, worker_id, worker_username) VALUES (?, ?, ?)", (task_id, uid, uname))
    pid = cursor.lastrowid
    conn.commit()
    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton("✅ تأكيد ومنح النقطة", callback_data=f"approve_{pid}_{uid}"),
        types.InlineKeyboardButton("❌ رفض (مزيف)", callback_data=f"reject_{pid}_{uid}")
    )
    bot.send_photo(task[0], message.photo[-1].file_id, caption=f"📩 <b>إثبات جديد لمهمتك:</b> {task[1]}\n👤 <b>من العضو:</b> {uname}\n\nيرجى التحقق من وصول الإحالة والضغط على القرار المناسب:", reply_markup=markup)
    bot.send_message(uid, "⏳ <b>تم إرسال إثباتك لصاحب الرابط!</b> ستصلك النقطة فور تأكيده.", reply_markup=main_menu())

@bot.pre_checkout_query_handler(func=lambda query: True)
def checkout(pre_checkout_query):
    bot.answer_pre_checkout_query(pre_checkout_query.id, ok=True)

@bot.message_handler(content_types=["successful_payment"])
def got_payment(message):
    pkg_key = message.successful_payment.invoice_payload
    pkg = STARS_PACKAGES.get(pkg_key)
    if pkg:
        update_points(message.from_user.id, pkg["points"])
        bot.send_message(message.chat.id, f"🌟 <b>تم الدفع بنجاح!</b> تمت إضافة <b>+{pkg['points']} نقطة</b> لرصيدك فورًا. 🚀", reply_markup=main_menu())

def unpin_later(chat_id, message_id, delay_seconds):
    time.sleep(delay_seconds)
    try:
        bot.unpin_chat_message(chat_id, message_id)
    except Exception:
        pass

@bot.message_handler(func=lambda m: m.chat.username and m.chat.username.lower() == GROUP_USERNAME.lower(), content_types=["text", "photo", "video"])
def monitor_group(message):
    member = bot.get_chat_member(message.chat.id, message.from_user.id)
    if member.status in ["creator", "administrator"] or message.from_user.is_bot:
        return

    text_content = message.text or message.caption or ""
    has_link = ("http://" in text_content.lower()) or ("https://" in text_content.lower()) or ("t.me/" in text_content.lower())

    if has_link:
        user = get_user(message.from_user.id, message.from_user.username or message.from_user.first_name)
        points, pin_hours = user[2], user[3]

        if pin_hours > 0:
            cost = COST_PIN_1H if pin_hours == 1 else (COST_PIN_6H if pin_hours == 6 else COST_PIN_24H)
            if points >= cost:
                update_points(message.from_user.id, -cost)
                set_pin_mode(message.from_user.id, 0)
                try:
                    bot.pin_chat_message(message.chat.id, message.message_id, disable_notification=True)
                    threading.Thread(target=unpin_later, args=(message.chat.id, message.message_id, pin_hours * 3600)).start()
                    bot.reply_to(message, f"📌 <b>إعلان مميز مثبت لمدة {pin_hours} ساعة!</b> (تم خصم {cost} نقاط) 🔥")
                except Exception:
                    pass
                return

        if points >= COST_NORMAL_POST:
            update_points(message.from_user.id, -COST_NORMAL_POST)
            bot.reply_to(message, f"✅ <b>تم قبول الإعلان!</b> (تم خصم {COST_NORMAL_POST} نقطة | المتبقي: {points - COST_NORMAL_POST} نقطة)")
        else:
            try:
                bot.delete_message(message.chat.id, message.message_id)
            except Exception:
                pass
            bot_username = bot.get_me().username
            markup = types.InlineKeyboardMarkup()
            markup.add(types.InlineKeyboardButton("🎯 اجمع نقاط مجانًا أو اشحن الآن", url=f"https://t.me/{bot_username}?start=rules"))
            warn = bot.send_message(
                message.chat.id,
                f"⛔ عذرًا <b>{message.from_user.first_name}</b>، رصيدك <b>({points} نقطة)</b> غير كافٍ لنشر رابط!\n"
                f"📌 تحتاج <b>{COST_NORMAL_POST} نقطة</b> للنشر (لديك +1 نقطة هدية في البوت، أنجز مهمة واحدة مجانًا أو اشحن بالنجوم ⭐):",
                reply_markup=markup
            )
            threading.Timer(25.0, lambda: bot.delete_message(message.chat.id, warn.message_id)).start()

print("Bot is running...")
bot.infinity_polling()
