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
    keyboard.add_button("Личная статистика", color=VkKeyboardColor.SECONDARY)
    keyboard.add_line()
    keyboard.add_button("Статистика твоего класса", color=VkKeyboardColor.PRIMARY)
    keyboard.add_line()
    keyboard.add_button("Статистика твоего направления", color=VkKeyboardColor.PRIMARY)
    return keyboard


user_state = {}
user_data = {}


def statistic(user_id, text):
    if text == "Личная статистика":
        send_message(user_id, "Здесь будет твоя статистика, посещаемость занятий и многое другое")
    elif text == "Статистика твоего класса":
        send_message(user_id, "Здесь будет статистика всех учеников твоего класса")
    elif text == "Статистика твоего направления":
        send_message(user_id, "Здесь будет статистика учеников, которые учатся в твоём направлении")
    else:
        send_message(user_id, "Выбери вариант из списка.", keyboard=statistic_keyboard())


def start_dialogue(user_id, text):
    if text == "Профиль":
        handle_profile_entry(user_id)
    elif text == "Статистика":
        user_state[user_id] = statistic
        send_message(user_id, "Выбери, какую хочешь увидеть статистику.", keyboard=statistic_keyboard())
    else:
        send_message(user_id,
                     "1) Нажми «Статистика», чтобы увидеть статистику рейтинга учащихся\n"
                     "2) Нажми «Профиль», чтобы войти в свой личный кабинет.",
                     keyboard=start_keyboard())


def handle_profile_entry(user_id):
    if user_id not in user_data:
        user_data[user_id] = {"registered": False}

    if not user_data[user_id].get("registered"):
        user_state[user_id] = handle_save_name
        send_message(user_id, "Введи своё имя и фамилию:")
    else:
        name = user_data[user_id].get("name", "Пользователь")
        send_message(
            user_id,
            f"{name}, ты уже в своём профиле!\nЧто хочешь сделать?",
            keyboard=exit_keyboard()
        )
        user_state[user_id] = handle_profile_menu


def handle_save_name(user_id, text):
    text = text.strip()
    if len(text) > 60 or any(ch.isdigit() for ch in text):
        send_message(user_id, "Напиши, пожалуйста, реальное имя и фамилию текстом.")
        return

    if user_id not in user_data:
        user_data[user_id] = {}
    user_data[user_id]["name"] = text
    user_data[user_id]["registered"] = True

    send_message(
        user_id,
        f"{text}, ты вошёл в свой профиль!\n"
        "1) Нажми «Статистика», чтобы увидеть статистику рейтинга учащихся\n"
        "2) Нажми «Профиль», чтобы вернуться в личный кабинет.",
        keyboard=start_keyboard()
    )
    user_state.pop(user_id, None)


def handle_profile_menu(user_id, text):
    if text == "Выйти":
        user_state.pop(user_id, None)
        send_message(user_id, "Ты вышел из системы.", keyboard=start_keyboard())
    else:
        send_message(
            user_id,
            "Нажми кнопку «Выйти», чтобы вернуться в главное меню.",
            keyboard=exit_keyboard()
        )

def exit_keyboard():
    keyboard = VkKeyboard(inline=True)
    keyboard.add_button("Выйти", color=VkKeyboardColor.NEGATIVE)
    return keyboard


print("Бот запущен. Напиши сообществу во ВКонтакте.")


for event in longpoll.listen():
    if event.type == VkEventType.MESSAGE_NEW and event.to_me:
        user_id = event.user_id
        text = event.text.strip()
        state = user_state.get(user_id, start_dialogue)
        try:
            state(user_id, text)
        except Exception as e:
            print(f"Ошибка у пользователя {user_id}: {e}")
            send_message(user_id, "Что-то пошло не так. Попробуй ещё раз.")
            user_state.pop(user_id, None)
            user_data.pop(user_id, None)
