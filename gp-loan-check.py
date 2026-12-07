import telebot
from telebot import types
import requests

# ----------------- CONFIGURATION ----------------- #
BOT_TOKEN = "bot_tokwn"  # এখানে আপনার Bot Father থেকে পাওয়া টোকেন বসান
CHANNEL_USERNAME = "@CXOFB_BACKUP_CHANNEL"  # ইউজারনেম (@ সহ)
CHANNEL_LINK = "https://t.me/CXOFB_BACKUP_CHANNEL"
API_BASE_URL = "https://test.brobinlagbe.workers.dev/msisdn?number="
# ------------------------------------------------- #

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")

# চ্যালেন মেম্বারশিপ চেক করার হেল্পার ফাংশন
def is_user_member(user_id):
    try:
        member = bot.get_chat_member(CHANNEL_USERNAME, user_id)
        if member.status in ['creator', 'administrator', 'member']:
            return True
        return False
    except Exception as e:
        # বট চ্যানেলে এডমিন না থাকলে বা কোনো সমস্যা হলে False রিটার্ন করবে
        return False

# /start কমান্ড হ্যান্ডলার
@bot.message_handler(commands=['start'])
def send_welcome(message):
    user_id = message.from_user.id
    
    # ইনলাইন কিবোর্ড তৈরি (Join & Verify বটন)
    markup = types.InlineKeyboardMarkup(row_width=1)
    btn_join = types.InlineKeyboardButton("📢 JOIN OUR TELEGRAM CHANNEL", url=CHANNEL_LINK)
    btn_verify = types.InlineKeyboardButton("✅ VERIFY JOIN", callback_data="verify_membership")
    markup.add(btn_join, btn_verify)

    welcome_text = (
        "<b>╭━━━━━━━━━━━━━━━━━━━━━━━━━━━━╮</b>\n"
        "<b>   ⚡ WELCOME TO GP CHECKER BOT ⚡   </b>\n"
        "<b>╰━━━━━━━━━━━━━━━━━━━━━━━━━━━━╯</b>\n\n"
        "<b>👋 হেয় {first_name}!</b>\n"
        "আমাদের বট ব্যবহার করতে প্রথমে অফিশিয়াল চ্যানেলে জয়েন করুন।\n\n"
        "📌 <i>নিচের জয়েন বাটনে চাপ দিয়ে চ্যানেলে যুক্ত হয়ে <b>Verify</b> বাটনে ক্লিক করুন।</i>"
    ).format(first_name=message.from_user.first_name)

    bot.send_message(message.chat.id, welcome_text, reply_markup=markup)

# ভেরিফাই বাটনের কলব্যাক হ্যান্ডলার
@bot.callback_query_handler(func=lambda call: call.data == "verify_membership")
def verify_callback(call):
    user_id = call.from_user.id

    if is_user_member(user_id):
        bot.answer_callback_query(call.id, "✅ ভেরিফিকেশন সফল হয়েছে!", show_alert=False)
        
        # মেইন মেনু রিপ্লাই কিবোর্ড
        main_keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=1)
        btn_checker = types.KeyboardButton("💳 Gp Loan Checker")
        main_keyboard.add(btn_checker)

        success_text = (
            "<b>╭━━━━━━━━━━━━━━━━━━━━━━━━━━━━╮</b>\n"
            "<b>    🎉 VERIFICATION SUCCESSFUL 🎉   </b>\n"
            "<b>╰━━━━━━━━━━━━━━━━━━━━━━━━━━━━╯</b>\n\n"
            "✅ <b>ধন্যবাদ!</b> আপনি সফলভাবে চ্যানেলে জয়েন করেছেন।\n"
            "নিচের <b>💳 Gp Loan Checker</b> বাটনে ট্যাপ করে সার্ভিস ব্যবহার করুন।"
        )
        
        # পূর্বের ইনলাইন মেসেজটি এডিট করে দেওয়া
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=success_text
        )
        # প্রধান রিপ্লাই কিবোর্ড সেন্ড করা
        bot.send_message(call.message.chat.id, "👇 <b>মেইন মেনু:</b>", reply_markup=main_keyboard)
    else:
        # যদি ইউজার জয়েন না করে থাকে
        warning_text = "⚠️ আপনি এখনো চ্যানেলটিতে জয়েন করেননি! অনুগ্রহ করে আগে জয়েন করে আবার Verify বাটনে ক্লিক করুন।"
        bot.answer_callback_query(call.id, warning_text, show_alert=True)

# Gp Loan Checker বাটন হ্যান্ডলার
@bot.message_handler(func=lambda message: message.text == "💳 Gp Loan Checker")
def ask_gp_number(message):
    user_id = message.from_user.id

    # সার্ভিস ব্যবহারের আগে চ্যানেল সাবস্ক্রিপশন চেক
    if not is_user_member(user_id):
        bot.reply_to(message, "❌ <b>অ্যাক্সেস প্রত্যাখ্যাত!</b>\nসার্ভিস পেতে আগে চ্যানেলে জয়েন করুন এবং /start লিখে ভেরিফাই করুন।")
        return

    prompt_text = (
        "<b>╭━━━━━━━━━━━━━━━━━━━━━━━━━━━━╮</b>\n"
        "<b>    📱 GP NUMBER INPUT REQUIRED   </b>\n"
        "<b>╰━━━━━━━━━━━━━━━━━━━━━━━━━━━━╯</b>\n\n"
        "👉 <b>Enter Your GP Number (017/013 supported):</b>\n"
        "<i>উদাহরণ: <code>01760638388</code></i>"
    )
    
    sent_msg = bot.send_message(message.chat.id, prompt_text)
    bot.register_next_step_handler(sent_msg, process_gp_loan_check)

# নম্বর প্রসেসিং এবং API কল
def process_gp_loan_check(message):
    number = message.text.strip()

    # নম্বর ভ্যালিডেশন চেক
    if not (number.startswith("017") or number.startswith("013")) or len(number) != 11 or not number.isdigit():
        bot.reply_to(
            message, 
            "❌ <b>অবৈধ নম্বর!</b>\nঅনুগ্রহ করে একটি সঠিক GP নম্বর লিখুন (১১ ডিজিট, শুরু হতে হবে 017 বা 013 দিয়ে)।"
        )
        return

    # প্রসেসিং মেসেজ
    loading_msg = bot.reply_to(message, "🔄 <b>তথ্য খোঁজা হচ্ছে... অনুগ্রহ করে অপেক্ষা করুন!</b>")

    try:
        # API তে রিকোয়েস্ট পাঠানো
        response = requests.get(f"{API_BASE_URL}{number}", timeout=15)
        data = response.json()

        # ডাটা প্রসেসিং
        if data.get("status") == "success" and "data" in data and "data" in data["data"]:
            result = data["data"]["data"]
            phone_num = result.get("number", number)
            emergency_due = result.get("Emergency Balance Due", "N/A")
            api_msg = result.get("message", "N/A")

            # প্রিমিয়াম কার্ড স্টাইল ডিজাইন
            result_card = (
                "<b>╭━━━━━━━━━━━━━━━━━━━━━━━━━━━╮</b>\n"
                "<b>      ⚡ GP LOAN CHECK RESULT ⚡   </b>\n"
                "<b>╰━━━━━━━━━━━━━━━━━━━━━━━━━━━╯</b>\n\n"
                "<b>┌── 📋 ACCOUNT DETAILS ───────</b>\n"
                f"<b>│ 📱 Phone Number :</b> <code>{phone_num}</code>\n"
                f"<b>│ 💰 Emergency Due :</b> <code>{emergency_due} BDT</code>\n"
                f"<b>│ 📌 System Message:</b> <i>{api_msg}</i>\n"
                "<b>└──────────────────────────────</b>\n\n"
                "<b>╭━━━━━━━━━━━━━━━━━━━━━━━━━━━╮</b>\n"
                "<b>  🟢 STATUS: SUCCESSFULLY FETCHED  </b>\n"
                "<b>╰━━━━━━━━━━━━━━━━━━━━━━━━━━━╯</b>\n"
                "🤖 <i>Powered by CXOFB Services</i>"
            )

            bot.delete_message(message.chat.id, loading_msg.message_id)
            bot.send_message(message.chat.id, result_card)
        else:
            bot.delete_message(message.chat.id, loading_msg.message_id)
            bot.send_message(message.chat.id, "❌ <b>দুঃখিত!</b> সার্ভার থেকে কোনো তথ্য পাওয়া যায়নি বা API রেসপন্স সফল হয়নি।")

    except Exception as e:
        bot.delete_message(message.chat.id, loading_msg.message_id)
        bot.send_message(message.chat.id, "⚠️ <b>API এরর!</b> সার্ভারে কানেক্ট করতে সমস্যা হচ্ছে। পরে চেষ্টা করুন।")

# বট রান করা
if __name__ == "__main__":
    print("🚀 Bot is running smoothly...")
    bot.infinity_polling()
