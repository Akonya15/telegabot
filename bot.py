
import requests
import json
import time


class UltraSimpleBot:
    def __init__(self, token):
        self.token = token
        self.url = f"https://api.telegram.org/bot{token}"
        
    def send_message(self, chat_id, text, reply_markup=None):
        data = {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "HTML"
        }
        if reply_markup:
            data["reply_markup"] = json.dumps(reply_markup)
            
        response = requests.post(f"{self.url}/sendMessage", json=data)
        return response.json()

    def get_updates(self, offset=None):
        params = {"timeout": 30}
        if offset:
            params["offset"] = offset
            
        response = requests.get(f"{self.url}/getUpdates", params=params)
        return response.json()

# 🔑 Токен бота
TOKEN ="7994156762:AAEDrYAWlpjw-tpLserNIUZfpCVJ04qrgoU"

bot = UltraSimpleBot(TOKEN)

# 📝 Хранилище анкет
user_forms = {}

# 🎨 Создание клавиатуры
def create_keyboard():
    return {
        "inline_keyboard": [
            [{"text": "📝 Заполнить анкету", "callback_data": "fill_form"}],
            [{"text": "🏆 О кланах", "callback_data": "about_clans"}],
            [{"text": "👑 Контакты", "callback_data": "admin_contact"}]
        ]
    }

# 🔄 Обработка сообщений
def handle_message(update):
    if "message" in update:
        message = update["message"]
        user_id = message["from"]["id"]
        text = message.get("text", "")
        
        if text == "/start":
            bot.send_message(
                user_id, 
                f"🎮 Привет, {message['from']['first_name']}!\nДобро пожаловать в PUBG Clan Assistant!",
                create_keyboard()
            )
        elif user_id in user_forms:
            handle_form(user_id, text)
            
    elif "callback_query" in update:
        callback = update["callback_query"]
        data = callback["data"]
        user_id = callback["from"]["id"]
        
        if data == "fill_form":
            user_forms[user_id] = {"step": "name"}
            bot.send_message(user_id, "✏️ Введи своё имя:")
        elif data == "about_clans":
            bot.send_message(
                user_id, 
                "🏅 Наши кланы:\n\n🔥 OVERDOZA ОСНОВА - от 16 лет\n⚡️ OVERDOZA KIDS - от 11 лет",
                create_keyboard()
            )
        elif data == "admin_contact":
            bot.send_message(
                user_id,
                "👑 Контакты:\n📱 Главный админ: @ellissoch",
                create_keyboard()
            )

# 📋 Обработка анкеты
def handle_form(user_id, text):
    data = user_forms[user_id]
    
    if data["step"] == "name":
        data["name"] = text
        data["step"] = "age"
        bot.send_message(user_id, "📅 Сколько тебе лет?")
        
    elif data["step"] == "age":
        data["age"] = text
        data["step"] = "clan"
        bot.send_message(user_id, "🏆 В какой клан хочешь вступить? (OVERDOZA ОСНОВА, OVERDOZA KIDS)")
        
    elif data["step"] == "clan":
        data["clan"] = text
        data["step"] = "id"
        bot.send_message(user_id, "🔢 Укажи свой PUBG ID:")
        
    elif data["step"] == "id":
        data["id"] = text
        
        # Сообщение пользователю
        summary = f"✅ Анкета заполнена!\n\nИмя: {data['name']}\nВозраст: {data['age']}\nКлан: {data['clan']}\nPUBG ID: {data['id']}"
        bot.send_message(user_id, summary, create_keyboard())
        
        # Сообщение админу
        admin_msg = f"📥 Новая анкета!\nИмя: {data['name']}\nВозраст: {data['age']}\nКлан: {data['clan']}\nPUBG ID: {data['id']}"
        bot.send_message(6278288912, admin_msg)
        
        del user_forms[user_id]

# 🚀 Запуск бота
def main():
    print("✅ Бот запущен!")
    offset = 0
    
    while True:
        try:
            updates = bot.get_updates(offset)
            if updates.get("ok"):
                for update in updates["result"]:
                    handle_message(update)
                    offset = update["update_id"] + 1
            time.sleep(1)
        except Exception as e:
            print(f"Ошибка: {e}")
            time.sleep(5)

if __name__ == "__main__":
    main()