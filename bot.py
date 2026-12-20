
import os
import telebot
import requests
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
OPENAI_KEY = os.getenv("OPENAI_API_KEY")

bot = telebot.TeleBot(TOKEN)

def ask_gpt(message):
    url = "https://api.openai.com/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {OPENAI_KEY}",
        "Content-Type": "application/json"
    }

    data = {
        "model": "gpt-4o-mini",
        "messages": [
            {
                "role": "system",
                "content": "Ти Pocket GPT — дружній персональний помічник. Відповідай українською мовою."
            },
            {
                "role": "user",
                "content": message
            }
        ]
    }

    response = requests.post(
        url,
        headers=headers,
        json=data,
        timeout=60
    )

    if not response.ok:
        print("OpenAI details:", response.text)

    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(
        message,
        "Привіт! 👋 Я Pocket GPT.\n"
        "Тепер я працюю на ChatGPT! 🧠\n\n"
        "Напиши мені будь-яке запитання."
    )

@bot.message_handler(func=lambda message: True)
def reply(message):
    try:
        bot.send_chat_action(message.chat.id, "typing")
        answer = ask_gpt(message.text or "")
        bot.reply_to(message, answer)
    except Exception as e:
        import traceback
        traceback.print_exc()
        bot.reply_to(
            message,
            "Вибач, сталася помилка. Спробуй ще раз."
        )

print("Pocket GPT запущено!")
bot.infinity_polling()

