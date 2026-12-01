import os
import json
import re
from dotenv import load_dotenv
from gigachat import GigaChat

load_dotenv()

# Инициализируем клиент GigaChat
client = GigaChat(
    credentials=os.getenv("GIGACHAT_CREDENTIALS"),
    scope="GIGACHAT_API_PERS",
    verify_ssl_certs=False,
    model="GigaChat-2",
    timeout=60  # добавили таймаут в секундах
)

PROMPT = """Ты — финансовый ассистент приложения Spendly. 
Пользователь рассказывает о своих тратах. Твоя задача — извлечь из текста все траты.
Верни ТОЛЬКО JSON-массив. Никакого текста до или после. Формат:
[
  {{"amount": 1000, "category": "other", "note": "игровой клуб"}},
  {{"amount": 500, "category": "food", "note": "шаурма"}}
]
Категории строго из списка: groceries, food, transport, cafe, subs, other.
Учитывай сленг: штукарь=1000, пятихатка=500, косарь=1000, полтос=50, чирик=10.
Текст пользователя: {user_text}
"""

def parse_with_gigachat(text: str):
    try:
        response = client.chat(PROMPT.format(user_text=text))
        raw_text = response.choices[0].message.content
        
        # Очищаем ответ от возможного мусора (ищем квадратные скобки)
        json_str = re.search(r'\[.*\]', raw_text, re.DOTALL).group()
        return json.loads(json_str)
    except Exception as e:
        print(f"Ошибка GigaChat: {e}")
        return None

def parse_with_fallback(text: str):
    # Путь к словарю (он лежит в app/data/slang.json)
    slang_path = os.path.join("app", "data", "slang.json")
    
    try:
        with open(slang_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        return [] # Если словаря нет, возвращаем пустоту

    slang_dict = data.get("сленг", {})
    categories = data.get("категории_слова", {})
    
    text_lower = text.lower()
    results = []
    
    # Разбиваем текст на куски по союзам "и" или запятым
    import re
    chunks = re.split(r'\s+и\s+|,\s*', text_lower)
    
    for chunk in chunks:
        found_amount = None
        found_word = None
        
        # 1. Ищем сленг (по корню слова)
        for word, amount in slang_dict.items():
            root = word[:-1] 
            if root in chunk:
                found_amount = amount
                found_word = word
                break
                
        # 2. Ищем цифры
        if not found_amount:
            numbers = re.findall(r'\b\d+\b', chunk)
            if numbers:
                found_amount = int(numbers[0])
                found_word = "цифра"
                
        # 3. Ищем категорию
        if found_amount:
            category = "other" # Дефолтная английская категория, как у Саши
            for cat, keywords in categories.items():
                if any(kw[:-1] in chunk for kw in keywords):
                    # Переводим русские категории из словаря в английские для Саши
                    cat_map = {
                        "Еда": "groceries",
                        "Транспорт": "transport",
                        "Развлечения": "entertainment",
                        "Жилье": "housing",
                        "Здоровье": "health"
                    }
                    category = cat_map.get(cat, "other")
                    break
            
            results.append({
                "amount": float(found_amount), 
                "category": category, 
                "note": f"{found_word}"
            })
            
    return results

def process_text(text: str):
    # Пытаемся распарсить через нейросеть
    result = parse_with_gigachat(text)
    
    # Если нейросеть упала, включаем наш словарь
    if not result:
        result = parse_with_fallback(text)
        
    return result