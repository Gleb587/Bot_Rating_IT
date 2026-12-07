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

def start_keyboard():
    keyboard = VkKeyboard(inline=True)
    keyboard.add_button("Статистика", color=VkKeyboardColor.SECONDARY)
    keyboard.add_button("Профиль", color=VkKeyboardColor.POSITIVE)
    return keyboard

def statistic_keyboard():
    keyboard = VkKeyboard(inline=True)
    keyboard.add_button("Вся статистика", color=VkKeyboardColor.SECONDARY)
    keyboard.add_button("Статистика твоего класса", color=VkKeyboardColor.PRIMARY)
    keyboard.add_button("Статистика твоего направления", color=VkKeyboardColor.PRIMARY)
    return keyboard

user_state = {}
user_data = {}

def save_name(user_id, text):
    if not text:
        send_message(user_id, "Напиши имя и фамилию текстом.")
        return

    user_data[user_id]["name"] = text
    user_state[user_id] = finished_profile
    send_message(user_id, f"{text}, ты вошёл в свой профиль!")

def start_dialogue(user_id, text):
    if text not in ("Профиль", "Статистика", "Выйти"):
        send_message(user_id, "1) Нажми «Статистика», чтобы увидеть статистику рейтинга учащихся\n2) Нажми «Профиль», чтобы войти в свой личный кабинет.", keyboard=start_keyboard())
        return
    elif text == "Профиль":
        profile(user_id)
    elif text== "Статистика":
        statistic(user_id)

def statistic(user_id):
    send_message(user_id, "Выбери какую хочешь увидеть статистику.", keyboard=statistic_keyboard())


def profile(user_id):
    user_data[user_id] = {}
    user_state[user_id] = save_name
    send_message(user_id, "Введи своё имя и фамилию:")

def finished_profile(user_id):
    send_message(user_id, 'Регистрация уже пройдена. Нажми «Выйти», чтобы выйти из системы')

print("Бот запущен. Напиши сообществу во ВКонтакте.")


for event in longpoll.listen():
    if event.type == VkEventType.MESSAGE_NEW and event.to_me:
        user_id = event.user_id
        text = event.text.strip()

        state = user_state.get(user_id, start_dialogue)
        state(user_id, text)
