import vk_api
from vk_api.keyboard import VkKeyboard, VkKeyboardColor
from vk_api.longpoll import VkEventType, VkLongPoll
from vk_api.utils import get_random_id

from config import TOKEN

vk_session = vk_api.VkApi(token=TOKEN)
vk = vk_session.get_api()
longpoll = VkLongPoll(vk_session)

def send_message(user_id, text, keyboard=None):
    params = {
        "user_id": user_id,
        "message": text,
        "random_id": get_random_id(),
    }
    if keyboard is not None:
        params["keyboard"] = keyboard.get_keyboard()

    vk.messages.send(**params)

def start_keyboard():
    keyboard = VkKeyboard(one_time=True)
    keyboard.add_button("Поехали!", color=VkKeyboardColor.PRIMARY)
    return keyboard

print("Бот запущен.")

for event in longpoll.listen():
    if event.type == VkEventType.MESSAGE_NEW and event.to_me:
        user_id = event.user_id
        text = event.text.strip().lower()

        if text == "поехали!":
            send_message(user_id, "Кнопка работает!")
        else:
            send_message(user_id, "Нажми «Поехали!».", start_keyboard())
