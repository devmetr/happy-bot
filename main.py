import telebot
from config import BOT_TOKEN
from handlers.quest import register_handlers

bot = telebot.TeleBot(BOT_TOKEN)

# Регистрируем обработчики
register_handlers(bot)

print("Бот запущен!")
bot.infinity_polling()