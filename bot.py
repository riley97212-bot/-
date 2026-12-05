import os
import json
import random
import requests
from groq import Groq

# =====================================================================
# 👇 НАСТРОЙКИ КАНАЛА (Единственное место, которое нужно изменить под себя)
# =====================================================================

# Впишите сюда публичную ссылку на ваш канал (обязательно со знаком @)
CHANNEL_ID = "@ваш_канал"

# Темы, на которые нейросеть будет писать посты (можете заменить на свои)
TOPICS = [
    "Полезный лайфхак или скрытая функция в современных нейросетях, которая экономит часы работы или учёбы",
    "Подробный обзор крутой нейросети для генерации картинок, видео, звука или презентаций (название и пошагово как применять)",
    "Готовый мощный промпт (запрос) для нейросети с разбором, как его настроить под свои задачи",
    "Важный тренд в мире искусственного интеллекта: как ИИ-агенты и нейросети меняют профессии и бизнес",
    "Разбор продвинутой техники общения с нейросетями с понятными примерами",
    "Необычный и практичный способ использования нейросетей в быту: финансы, изучение языков, здоровье или планирование",
    "Разбор 3 частых ошибок при работе с ИИ и как их исправить, чтобы получать идеальный результат"
]

# Подпись в самом конце каждого поста (оставьте пустые кавычки "", если подпись не нужна)
FOOTER = '\n\n━━━━━━━━━━━━━━\n🧠 <b>Читать ещё:</b> @ваш_канал'

# =====================================================================
# ⚙️ СИСТЕМНЫЙ КОД (Дальше ничего менять не нужно)
# =====================================================================

TG_TOKEN = os.environ.get("TG_TOKEN", "").strip()
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "").strip()
HISTORY_FILE = "posted.json"

def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_history(history):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history[-100:], f, ensure_ascii=False, indent=2)

def get_working_model(client):
    models = client.models.list().data
    text_models = [
        m.id for m in models 
        if "whisper" not in m.id.lower() and "guard" not in m.id.lower() and "tts" not in m.id.lower()
    ]
    for preferred in ["70b", "llama", "qwen", "gemma", "mixtral"]:
        for m_id in text_models:
            if preferred in m_id.lower():
                return m_id
    return text_models[0]

def generate_post(topic, recent_titles):
    client = Groq(api_key=GROQ_API_KEY)
    model_name = get_working_model(client)
    print("Использую модель: " + model_name)
    
    avoid_text = "\n".join(recent_titles[-15:]) if recent_titles else "Пока постов не было"
    
    prompt = f"""
    Ты — талантливый автор популярного Telegram-канала.
    Напиши развёрнутый, глубокий, очень полезный и красиво оформленный пост на тему:
    «{topic}»

    НЕ повторяй темы и заголовки этих недавних постов:
    {avoid_text}

    Строгие правила структуры и красивого оформления (HTML):
    1. Заголовок: 1 яркий эмодзи + цепляющий заголовок в теге <b>...</b>. После заголовка пустая строка.
    2. Вступление: 2–3 живых предложения, цепляющих внимание читателя («на пальцах», без воды).
    3. Основная часть: структурированный разбор с подзаголовками (через <b>...</b>) и аккуратными списками с эмодзи или символом ▸.
    4. Практический блок: выдели главный вывод, лайфхак или инсайт в красивую цитату через тег <blockquote>...</blockquote>. Если даёшь пример промпта — оберни его в тег <code>...</code>, чтобы читатель мог скопировать его одним нажатием.
    5. Используй ТОЛЬКО HTML-теги: <b></b>, <i></i>, <code></code>, <blockquote></blockquote>. Категорически запрещено использовать Markdown (**, ##, ```).
    6. Длина поста: от 1200 до 1800 символов.
    7. Не добавляй хэштеги и ссылки в конце.
    """
    
    chat_completion = client.chat.completions.create(
        messages=[{"role": "user", "content": prompt}],
        model=model_name,
        temperature=0.85,
    )
    text = chat_completion.choices[0].message.content.strip()
    return text + FOOTER

def send_to_telegram(text):
    host = "api.telegram.org"
    path = f"/bot{TG_TOKEN}/sendMessage"
    url = f"https://{host}{path}"
    
    payload = {
        "chat_id": CHANNEL_ID,
        "text": text,
        "parse_mode": "HTML"
    }
        
    response = requests.post(url, json=payload, timeout=20)
    if not response.ok:
        print("Ошибка Telegram API:", response.text)
    response.raise_for_status()

def main():
    history = load_history()
    topic = random.choice(TOPICS)
    print("Выбрана рубрика: " + topic)
    
    post_text = generate_post(topic, history)
    first_line = post_text.split("\n")[0]
    print(f"Сгенерирован пост ({len(post_text)} симв.): {first_line}")
    
    send_to_telegram(post_text)
    history.append(first_line)
    save_history(history)
    print("УСПЕХ! Пост опубликован в Telegram!")

if __name__ == "__main__":
    main()
