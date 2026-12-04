import vk_api
from vk_api.utils import get_random_id
from vk_api.longpoll import VkEventType, VkLongPoll
from vk_api.keyboard import VkKeyboard, VkKeyboardColor

from config import TOKEN

vk_session = vk_api.VkApi(token=TOKEN)
vk = vk_session.get_api()
longpoll = VkLongPoll(vk_session)

def send_message(user_id, text, keyboard=None):
    params = {
        "peer_id": user_id,
        "message": text,
        "random_id": get_random_id(),
    }

    if keyboard is not None:
        params["keyboard"] = keyboard.get_keyboard()

    vk.messages.send(**params)

def make_start_keyboard():
    keyboard = VkKeyboard(inline=True)
    keyboard.add_button("Старт", color=VkKeyboardColor.POSITIVE)
    return keyboard

user_state = {}
user_data = {}

def start_dialogue(user_id, text):
    if text.lower() != "старт":
        send_message(
            user_id,
            "Нажми «Старт», чтобы начать анкету.",
            keyboard=make_start_keyboard(),
        )
        return

    user_data[user_id] = {}
    user_state[user_id] = save_name
    send_message(user_id, "Как тебя зовут?")

def save_name(user_id, text):
    if not text:
        send_message(user_id, "Напиши имя текстом.")
        return

    user_data[user_id]["name"] = text
    user_state[user_id] = save_age
    send_message(user_id, f"Привет, {text}! Сколько тебе лет?")

def save_age(user_id, text):
    if not text.isascii() or not text.isdecimal():
        send_message(user_id, "Напиши возраст цифрами. Например: 14.")
        return

    age = int(text)
    if not 1 <= age <= 100:
        send_message(user_id, "Напиши число от 1 до 100.")
        return

    user_data[user_id]["age"] = age
    user_state[user_id] = finished_dialogue
    show_result(user_id)

def show_result(user_id):
    profile = user_data[user_id]
    send_message(
        user_id,
        f'Анкета готова! Имя — {profile["name"]}, возраст — {profile["age"]}.',
    )

def finished_dialogue(user_id, text):
    send_message(user_id, 'Анкета уже готова. Напиши "старт", чтобы заполнить её заново.')

print("Бот запущен. Напиши сообществу во ВКонтакте.")

for event in longpoll.listen():
    if event.type == VkEventType.MESSAGE_NEW and event.to_me:
        user_id = event.user_id
        text = event.text
        text = text.strip()

        if text.lower() == "старт" or user_id not in user_state:
            start_dialogue(user_id, text)
        else:
            current_step_function = user_state[user_id]
            current_step_function(user_id, text)