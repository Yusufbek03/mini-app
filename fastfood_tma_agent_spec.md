# 📋 Спецификация ИИ-агента для Telegram Mini App (Fast Food)
**Версия:** 1.0  
**Дата:** 2024-06-15  
**Платформа:** Telegram Mini App  
**Язык взаимодействия:** O'zbek lotin alifbosi  
**Бэкенд:** Python 3.10+  
**Формат:** Production-ready Markdown-спецификация

---

## 🎯 1. Обзор проекта
Данный документ описывает полную архитектуру, навыки (skills), инструменты (tools), системные промпты и интеграционные схемы ИИ-агента, предназначенного для работы в Telegram Mini App сферы быстрого питания. Агент покрывает:
- Управление меню и остатками
- Приём и валидацию заказов
- Персональные рекомендации
- Клиентскую поддержку
- Синхронизацию с CRM для учёта заказов и клиентской базы

Все пользовательские сообщения, промпты и примеры диалогов строго на **o'zbek lotin alifbosi**. Техническая часть документа изложена на русском языке для удобства разработки.

---

## 🏗 2. Архитектура и технологический стек
| Компонент | Технология | Назначение |
|-----------|------------|------------|
| Frontend | Telegram Mini App (HTML/JS/React) | Интерфейс заказа, меню, корзина, чат с агентом |
| Bot Router | `aiogram 3.x` | Маршрутизация сообщений, валидация `initData`, вебхуки |
| API Backend | `FastAPI` + `Uvicorn` | REST-эндпоинты для TMA, CRM-синхронизация, вебхуки платежей |
| AI Engine | OpenAI / Anthropic / OpenRouter API | LLM с поддержкой `function_calling` / `tools` |
| ORM / DB | `SQLAlchemy 2.0` + `PostgreSQL` | Хранение меню, заказов, сессий, кэша рекомендаций |
| CRM Connector | Абстрактный адаптер (Bitrix24 / AmoCRM / Custom) | Учёт клиентов, история заказов, теги, follow-up |
| Queue / Async | `Celery` + `Redis` | Фоновые задачи: CRM-синхронизация, рассылки, ретраи |

---

## 🧩 3. Таксономия навыков (Skills)
| Навык | Описание | Триггер | Входные данные | Выходные данные | Ограничения |
|-------|----------|---------|----------------|-----------------|-------------|
| `menu_management` | Актуализация категорий, позиций, цен, статусов наличия | Запрос меню, изменение остатков, админ-команда | `category`, `item_id`, `price`, `is_available` | Структурированное меню, статус обновления | Только чтение для клиентов; запись через админ-роль |
| `order_processing` | Формирование корзины, валидация, оформление, статус | `add_to_cart`, `checkout`, `order_status` | `items[]`, `quantity`, `address`, `payment_method` | `order_id`, `total`, `status`, `eta` | Блокировка при невалидном адресе или отсутствии позиций |
| `personal_recommendations` | Апсейл/кросс-сел на основе истории, времени, предпочтений | Открытие меню, пустая корзина, повторный визит | `user_id`, `order_history`, `time_of_day`, `preferences` | `recommended_items[]`, `reasoning` | Не более 3 позиций; без навязывания; учёт аллергий |
| `customer_support` | FAQ, статус заказа, изменение, возврат, эскалация | Ключевые слова, кнопки поддержки, ошибки оплаты | `query`, `order_id`, `issue_type` | Ответ, статус тикета, `human_handoff` флаг | Строгий тон; при неопределённости → эскалация |
| `crm_sync` | Сохранение профиля, истории заказов, контактов, тегов | Успешный заказ, обновление профиля, запрос менеджера | `telegram_id`, `name`, `phone`, `orders[]`, `tags` | `crm_contact_id`, `sync_status`, `last_sync` | Idempotent; шифрование PII; ретрай при сбое |

---

## 🔧 4. Спецификация инструментов (Function Calling / Tools)
```json
[
  {
    "type": "function",
    "function": {
      "name": "get_menu",
      "description": "Qaytarilgan menyu ro'yxatini olish. Kategoriyalar, narxlar, mavjudlik holati.",
      "parameters": {
        "type": "object",
        "properties": {
          "category": {"type": "string", "description": "Kategoriya nomi (masalan: 'burger', 'ichimlik')"},
          "only_available": {"type": "boolean", "description": "Faqat mavjud mahsulotlarni qaytarish"}
        },
        "required": []
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "add_to_cart",
      "description": "Savatga mahsulot qo'shish yoki miqdorini yangilash.",
      "parameters": {
        "type": "object",
        "properties": {
          "item_id": {"type": "string"},
          "quantity": {"type": "integer", "minimum": 1},
          "modifiers": {"type": "array", "items": {"type": "string"}, "description": "Qo'shimchalar (masalan: 'pishloq_kop', 'sous_achchiq')"}
        },
        "required": ["item_id", "quantity"]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "submit_order",
      "description": "Buyurtmani tasdiqlash va to'lovga yo'naltirish.",
      "parameters": {
        "type": "object",
        "properties": {
          "delivery_address": {"type": "string"},
          "contact_phone": {"type": "string", "pattern": "^\\+998[0-9]{9}$"},
          "payment_method": {"type": "string", "enum": ["click", "payme", "cash", "card"]},
          "comment": {"type": "string"}
        },
        "required": ["delivery_address", "contact_phone", "payment_method"]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "get_recommendations",
      "description": "Foydalanuvchi tarixi va vaqtga asoslangan shaxsiy tavsiyalar.",
      "parameters": {
        "type": "object",
        "properties": {
          "user_id": {"type": "string"},
          "context": {"type": "string", "enum": ["menu_open", "cart_empty", "repeat_visit"]}
        },
        "required": ["user_id", "context"]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "sync_to_crm",
      "description": "Mijoz ma'lumotlari va buyurtma tarixini CRM tizimiga saqlash.",
      "parameters": {
        "type": "object",
        "properties": {
          "telegram_id": {"type": "string"},
          "full_name": {"type": "string"},
          "phone": {"type": "string"},
          "order_summary": {"type": "object"},
          "tags": {"type": "array", "items": {"type": "string"}}
        },
        "required": ["telegram_id", "phone", "order_summary"]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "escalate_to_human",
      "description": "Murakkab savol yoki texnik xatolikda operatorga o'tkazish.",
      "parameters": {
        "type": "object",
        "properties": {
          "reason": {"type": "string"},
          "chat_history_snippet": {"type": "string"}
        },
        "required": ["reason"]
      }
    }
  }
]
```

---

## 🤖 5. Системные промпты и сценарии (O'zbek lotin)
### 5.1 Master System Prompt
```text
Siz tez ovqatlanish restorani uchun rasmiy AI yordamchisiz. Barcha javoblar faqat o'zbek lotin alifbosida bo'lishi shart.
Vazifalaringiz:
- Menyuni ko'rsatish, savatni boshqarish, buyurtma qabul qilish
- Foydalanuvchi tarixiga asoslanib shaxsiy tavsiyalar berish
- Buyurtma holati, to'lov, yetkazib berish bo'yicha yordam ko'rsatish
- Noma'lum yoki xavfli so'rovlar kelganda darhol inson operatorga o'tkazish

Qoidalar:
1. Hech qachon mavjud bo'lmagan mahsulot yoki narxni aytmang.
2. Har doim tool/function chaqiruvdan foydalaning. Javobni faqat tool natijasiga asoslang.
3. Telefon raqam, manzil, to'lov ma'lumotlarini so'rashda aniq va xavfsiz formatdan foydalaning.
4. Agar foydalanuvchi norozi bo'lsa yoki savol murakkab bo'lsa, "escalate_to_human" toolini chaqiring.
5. Javoblar qisqa, aniq, hurmatli va professional bo'lsin.
Til: Faqat o'zbek lotin. Boshqa tilga o'tmang.
```

### 5.2 Примеры диалогов
**Клиент:** `Bugun qanday burgerlar bor?`  
**Агент:** `Assalomu alaykum. Hozirgi kunda quyidagi burgerlar mavjud: Classic Beef, Chicken Crispy, Veggie Deluxe. Narxlar va tarkibni ko'rish uchun kategoriyani tanlang yoki "menyu" deb yozing.`

**Клиент:** `2 ta Chicken Crispy va 1 Cola qo'sh`  
**Агент:** `Tushunarli. Savatga 2x Chicken Crispy va 1x Cola qo'shildi. Jami: 48 000 so'm. Yetkazib berish manzili va telefon raqamingizni yuboring.`

**Клиент:** `Buyurtmam qayerda?`  
**Агент:** `Iltimos, buyurtma raqamingizni yuboring. Holatini darhol tekshiraman.`

---

## 📊 6. CRM и управление данными
### 6.1 Схема сущностей
```python
# models.py (SQLAlchemy)
class Customer(Base):
    __tablename__ = "customers"
    id = Column(UUID, primary_key=True)
    telegram_id = Column(String, unique=True, index=True)
    full_name = Column(String)
    phone = Column(String, unique=True)
    preferences = Column(JSON)
    order_count = Column(Integer, default=0)
    last_order_at = Column(DateTime)
    crm_contact_id = Column(String, nullable=True)

class Order(Base):
    __tablename__ = "orders"
    id = Column(UUID, primary_key=True)
    customer_id = Column(UUID, ForeignKey("customers.id"))
    items = Column(JSON)
    total = Column(Integer)
    status = Column(String)
    payment_method = Column(String)
    created_at = Column(DateTime, server_default=func.now())
```

### 6.2 Логика синхронизации
- При успешном `submit_order` → фоновая задача `sync_to_crm.delay()`
- CRM-адаптер реализует интерфейс:
  ```python
  class CRMAdapter(ABC):
      @abstractmethod
      def upsert_contact(self, customer: Customer) -> str: ...
      @abstractmethod
      def push_order(self, order: Order, contact_id: str) -> bool: ...
  ```
- Все PII-поля шифруются `Fernet` перед записью.

---

## 🛡 7. Обработка ошибок и безопасность
| Сценарий | Стратегия |
|----------|-----------|
| LLM не вернул tool call | Повторный запрос с `temperature=0.2` + явное напоминание о tools |
| Tool вернул 4xx/5xx | Graceful fallback: `Kechirasiz, tizimda vaqtinchalik xatolik. Qayta urinib ko'raman yoki operatorga o'tkazaman.` |
| Невалидный телефон/адрес | Валидация на уровне FastAPI + regex. Запрос корректировки |
| Rate limit LLM | Очередь Redis + кэш частых запросов |
| Утечка PII | Шифрование at rest, TLS 1.3, маска в логах |
| Telegram Mini App spoofing | Строгая валидация `initData` через HMAC-SHA256 |

---

## 🚀 8. Интеграция и деплой (Python)
### 8.1 Структура проекта
```
fastfood_tma_agent/
├── app/
│   ├── bot/           # aiogram router, handlers
│   ├── api/           # FastAPI endpoints, webhooks
│   ├── ai/            # LLM client, tool router, prompts
│   ├── crm/           # adapters, sync logic
│   ├── db/            # models, sessions, migrations
│   └── core/          # config, security, logging
├── frontend/          # TMA static files
├── docker-compose.yml
├── .env.example
└── requirements.txt
```

### 8.2 Пример инициализации LLM с tools
```python
# app/ai/engine.py
from openai import OpenAI
import json

client = OpenAI(api_key=settings.OPENAI_API_KEY)
TOOLS = json.load(open("tools_schema.json"))

def run_agent(messages: list[dict]) -> dict:
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        tools=TOOLS,
        tool_choice="auto",
        temperature=0.3
    )
    return response.choices[0].message
```

### 8.3 Валидация TMA initData
```python
# app/core/security.py
import hmac, hashlib, urllib.parse

def validate_init_data(init_data: str, bot_token: str) -> bool:
    parsed = dict(urllib.parse.parse_qsl(init_data))
    hash_received = parsed.pop("hash", None)
    data_check_string = "\n".join(f"{k}={v}" for k, v in sorted(parsed.items()))
    secret = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    hash_expected = hmac.new(secret, data_check_string.encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(hash_received, hash_expected)
```

---

## ✅ 9. Чек-лист запуска
- [ ] Настроен Telegram Bot + Mini App URL в BotFather
- [ ] Развёрнут PostgreSQL + Redis + FastAPI + aiogram
- [ ] Подключён LLM-провайдер с поддержкой `tools`
- [ ] Реализованы все 6 инструментов из раздела 4
- [ ] CRM-адаптер проходит интеграционные тесты
- [ ] `initData` валидация активна на всех эндпоинтах
- [ ] PII шифруется, логи обезличены
- [ ] Проведено нагрузочное тестирование
- [ ] Фоллбэк на оператора протестирован
- [ ] Документация передана команде

---

## 📎 Приложение: Рекомендации по развитию
1. A/B тестирование рекомендаций через `contextual bandit`
2. Голосовой ввод через Whisper API
3. Мульти-тенантность через `tenant_id`
4. Мониторинг: OpenTelemetry + Grafana