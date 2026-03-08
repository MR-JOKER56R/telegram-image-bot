import telebot
import requests
import io
import time

# ===== التوكنات =====
BOT_TOKEN = "8492922677:AAGW__pUE_lsOHfahVgQ5Qz-nWz3aT8VUYY"
HF_TOKEN = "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"

# ===== إعداد البوت =====
bot = telebot.TeleBot(BOT_TOKEN)

# ===== ترجمة النص العربي إلى إنجليزي =====
def translate_arabic_to_english(text):
    url = "https://api-inference.huggingface.co/models/Helsinki-NLP/opus-mt-ar-en"
    headers = {"Authorization": f"Bearer {HF_TOKEN}"}
    payload = {"inputs": text}
    
    for attempt in range(3):
        response = requests.post(url, headers=headers, json=payload)
        if response.status_code == 200:
            result = response.json()
            if isinstance(result, list) and len(result) > 0:
                return result[0].get("translation_text", text)
        elif response.status_code == 503:
            time.sleep(5)
    return text

# ===== توليد الصورة =====
def generate_image(prompt_en):
    url = "https://api-inference.huggingface.co/models/black-forest-labs/FLUX.1-schnell"
    headers = {"Authorization": f"Bearer {HF_TOKEN}"}
    payload = {
        "inputs": prompt_en,
        "parameters": {
            "num_inference_steps": 4,
            "guidance_scale": 0.0
        }
    }
    
    for attempt in range(3):
        response = requests.post(url, headers=headers, json=payload)
        if response.status_code == 200:
            return response.content
        elif response.status_code == 503:
            time.sleep(10)
    return None

# ===== أمر /start =====
@bot.message_handler(commands=['start'])
def start(message):
    welcome = (
        "🎨 *مرحباً بك في بوت توليد الصور بالذكاء الاصطناعي!*\n\n"
        "✅ فقط أرسل وصفاً *بالعربية* وسأولّد لك صورة احترافية!\n\n"
        "📌 *مثال:*\n"
        "غروب الشمس فوق صحراء ذهبية مع نخيل\n\n"
        "⚡ *مدعوم بـ FLUX.1 Schnell*"
    )
    bot.reply_to(message, welcome, parse_mode="Markdown")

# ===== أمر /help =====
@bot.message_handler(commands=['help'])
def help_cmd(message):
    help_text = (
        "📖 *كيفية الاستخدام:*\n\n"
        "1️⃣ أرسل وصفاً بالعربية لأي صورة تريدها\n"
        "2️⃣ انتظر بضع ثوانٍ\n"
        "3️⃣ استلم صورتك! 🖼️\n\n"
        "💡 *نصائح للحصول على أفضل النتائج:*\n"
        "• كن دقيقاً في الوصف\n"
        "• اذكر الألوان والإضاءة\n"
        "• حدد الأسلوب (فوتوغرافي، رسم، كارتون...)\n\n"
        "⚠️ *ملاحظة:* قد تستغرق الصورة 10-30 ثانية"
    )
    bot.reply_to(message, help_text, parse_mode="Markdown")

# ===== معالجة الرسائل النصية =====
@bot.message_handler(func=lambda message: True)
def handle_message(message):
    user_text = message.text.strip()
    
    if not user_text:
        bot.reply_to(message, "⚠️ أرسل وصفاً نصياً من فضلك!")
        return
    
    # رسالة انتظار
    wait_msg = bot.reply_to(message, "🔄 *جاري معالجة طلبك...*\n\n1️⃣ ترجمة النص...", parse_mode="Markdown")
    
    # ترجمة النص
    translated = translate_arabic_to_english(user_text)
    
    bot.edit_message_text(
        f"🔄 *جاري معالجة طلبك...*\n\n✅ تمت الترجمة\n2️⃣ توليد الصورة...",
        chat_id=message.chat.id,
        message_id=wait_msg.message_id,
        parse_mode="Markdown"
    )
    
    # توليد الصورة
    image_data = generate_image(translated)
    
    if image_data:
        bot.delete_message(message.chat.id, wait_msg.message_id)
        caption = (
            f"🎨 *صورتك جاهزة!*\n\n"
            f"📝 *وصفك:* {user_text}\n"
            f"🔤 *الترجمة:* {translated}"
        )
        bot.send_photo(
            message.chat.id,
            io.BytesIO(image_data),
            caption=caption,
            parse_mode="Markdown"
        )
    else:
        bot.edit_message_text(
            "❌ *حدث خطأ في توليد الصورة*\n\nحاول مرة أخرى بعد قليل أو غيّر الوصف.",
            chat_id=message.chat.id,
            message_id=wait_msg.message_id,
            parse_mode="Markdown"
        )

# ===== تشغيل البوت =====
print("✅ البوت يعمل الآن!")
bot.infinity_polling()
