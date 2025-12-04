import telebot
import os
from datetime import datetime
import time
import threading

TOKEN = os.getenv('BOT_TOKEN')

if not TOKEN:
    print('Ошибка проверки токена бота')

bot = telebot.TeleBot(TOKEN)


def background_timer(chat_id, h, m, s):
    sec_sum = int(h) * 3600 + int(m) * 60 + int(s)
    time.sleep(sec_sum)
    bot.send_message(chat_id, f'Таймер на {h}:{m}:{s} завершил свою работу!')


def background_alarm(chat_id, h, m, s):
    while True:
        now = datetime.now()
        time.sleep(1)
        if (now.hour == h and now.minute == m and now.second >= s):

            bot.send_message(chat_id, f'Будильник! Время {h}:{m}:{s}!')
            break


@bot.message_handler(commands=["start"])
def start_message(message):
    markup = telebot.types.InlineKeyboardMarkup(row_width=2)
    btn_1, btn_2 = (telebot.types.InlineKeyboardButton(text="Установить таймер", callback_data="got_timer"),
                    telebot.types.InlineKeyboardButton(text="Установить будильник", callback_data="got_clock"))
    markup.add(btn_1, btn_2)

    bot.send_message(chat_id=message.chat.id,
                     text="Это тестовый бот для установки будильника и таймера от Летнёва. Что вы желаете сделать?",
                     reply_markup=markup)


@bot.callback_query_handler(lambda x: x)
def got_callback(callback):
    c_data = callback.data
    if c_data == "got_timer":
        send_text(callback, c_data)
    elif c_data == "got_clock":
        send_text(callback, c_data)
    elif c_data == "to_main_menu":
        start_message(callback.message)


def send_text(callback, t_or_c):
    bot.edit_message_text(chat_id=callback.message.chat.id, message_id=callback.message.id, text="Введите время в формате:\n"
                                                                                         "ЧЧ:ММ:СС")
    if t_or_c == "got_timer":
        bot.register_next_step_handler(message=callback.message, callback=timer_func)
    elif t_or_c == "got_clock":
        bot.register_next_step_handler(message=callback.message, callback=clock_func)


def timer_func(callback):
    markup = telebot.types.InlineKeyboardMarkup()
    btn_1 = (telebot.types.InlineKeyboardButton(text="Назад", callback_data="to_main_menu"))
    markup.add(btn_1)

    try:
        h, m, s = map(str, callback.text.split(":"))

        thread = threading.Thread(target=background_timer, args=(callback.chat.id, h, m, s), daemon=True)
        thread.start()

        bot.send_message(chat_id=callback.chat.id, text=f"Таймер установлен! Он заработает через {callback.text}", reply_markup=markup)

    except Exception as e:
        bot.send_message(chat_id= callback.chat.id, text="Неверный формат вводных данных! Требуемый формат: ЧЧ:ММ:СС")

def clock_func(callback):
    markup = telebot.types.InlineKeyboardMarkup()
    btn_1 = (telebot.types.InlineKeyboardButton(text="Назад", callback_data="to_main_menu"))
    markup.add(btn_1)

    try:
        h, m, s = map(str, callback.text.split(":"))

        thread = threading.Thread(target=background_alarm, args=(callback.chat.id, h, m, s), daemon=True)
        thread.start()

        bot.send_message(chat_id=callback.chat.id, text=f"Будильник установлен на {callback.text}!", reply_markup=markup)

    except Exception as e:
        bot.send_message(chat_id=callback.chat.id, text="Неверный формат вводных данных! Требуемый формат: ЧЧ:ММ:СС")

bot.infinity_polling()