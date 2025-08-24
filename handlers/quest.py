# Хранилище прогресса пользователей (временное, в памяти)
user_progress = {}

# Определение шагов квеста с ветвлениями
QUEST_STEPS = [
    {
        "id": 0,
        "message": "Привет, Надя! Вова подготовил для тебя несколько сюрпризов в честь твоего дня рождения, а я пришел на помощь, чтобы ты не запуталась.\n\nКак считаешь, ты готова немного повеселиться?",
        "triggers": {
            "Да": 1,
            "Нет": 2
        }
    },
    {
        "id": 1,
        "message": "Я рад что ты согласилась на это путешествие! Обещаю, оно будем веселым и добрым - таким же каким Вова тебя видит каждый день.\n\nДля разминки у меня будет к тебе несколько вопросов, это совсем не сложно, не пугайся!\n\nПогнали!\n\nЧто означает 143?",
        "triggers": {
            "I love you": 3
        }
    },
    {
        "id": 2,
        "message": "Очень жаль это слышать, ты упускаешь очень увлекательное путешествие. Это конечно не Катар, но тут тоже весело. Может все таки пойдешь?",
        "triggers": {
            "Да": 1,
            "Нет": 4
        }
    },
    {
        "id": 3,
        "message": "Ты мастерски отвечаешь, я никогда в тебе не сомневался. И ты заслужила от меня подарок.\nНо чтобы его получить, надо кое куда сходить. Так что собирайся.",
        "has_button": True,
        "button_text": "goooo",
        "next_step": 5
    },
    {
        "id": 4,
        "message": "эх, извини что побеспокоил. Я передам Вове, он скоро тебе позвонит. Но если передумаешь. Я будет тут, пиши, если что!",
        "triggers": {}
    },
    {
        "id": 5,
        "message": "Поздравляю! Ты прошла этот этап. Скоро будет продолжение!",
        "triggers": {}  # Финальное состояние
    }
]

def register_handlers(bot):
    @bot.message_handler(commands=['start'])
    def start(message):
        user_id = message.from_user.id
        user_progress[user_id] = 0  # Начинаем с шага 0
        send_quest_step(user_id, bot)

    @bot.message_handler(func=lambda message: True)
    def handle_message(message):
        user_id = message.from_user.id
        current_step = user_progress.get(user_id)
        
        if current_step is None:
            bot.reply_to(message, "Начни квест командой /start")
            return
        
        step_data = QUEST_STEPS[current_step]
        
        # Если у шага нет триггеров (конечный шаг)
        if not step_data.get("triggers"):
            bot.reply_to(message, "Ты уже прошла этот этап квеста!")
            return
        
        # Проверяем условие перехода
        if message.text in step_data["triggers"]:
            next_step = step_data["triggers"][message.text]
            user_progress[user_id] = next_step
            send_quest_step(user_id, bot)
        else:
            bot.reply_to(message, "Попробуй еще раз! Это не то, что я жду 😉")
    
    @bot.callback_query_handler(func=lambda call: True)
    def handle_callback(call):
        user_id = call.from_user.id
        current_step = user_progress.get(user_id)
        
        if current_step is None:
            bot.answer_callback_query(call.id, "Начни квест командой /start")
            return
            
        step_data = QUEST_STEPS[current_step]
        
        # Проверяем, что текущий шаг имеет кнопку и callback соответствует
        if step_data.get("has_button") and call.data == "button_click":
            next_step = step_data["next_step"]
            user_progress[user_id] = next_step
            bot.answer_callback_query(call.id)
            send_quest_step(user_id, bot)
        else:
            bot.answer_callback_query(call.id, "Неверное действие для этого шага")

def send_quest_step(user_id, bot):
    step_index = user_progress[user_id]
    step_data = QUEST_STEPS[step_index]
    
    if step_data.get("has_button"):
        from telebot import types
        keyboard = types.InlineKeyboardMarkup()
        button = types.InlineKeyboardButton(
            text=step_data["button_text"],
            callback_data="button_click"
        )
        keyboard.add(button)
        bot.send_message(user_id, step_data["message"], reply_markup=keyboard)
    else:
        bot.send_message(user_id, step_data["message"])