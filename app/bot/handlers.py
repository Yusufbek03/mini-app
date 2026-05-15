from aiogram import Router, types, F
from aiogram.filters import CommandStart
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import FSInputFile
from collections import Counter
import logging
import os

router = Router()

IMG_DIR = "/Users/yusufbek/Documents/mini app/img"

# Menu data
MENU = {
    "Pizzalar": [
        {"id": "p1", "name": "Margarita (25 sm)", "price": 45000, "image": None},
        {"id": "p2", "name": "Margarita (35 sm)", "price": 60000, "image": None},
        {"id": "p3", "name": "Peperoni (25 sm)", "price": 65000, "image": None},
        {"id": "p4", "name": "Peperoni (35 sm)", "price": 75000, "image": None},
        {"id": "p5", "name": "Go'shtli (25 sm)", "price": 65000, "image": None},
        {"id": "p6", "name": "Go'shtli (35 sm)", "price": 95000, "image": None},
        {"id": "p7", "name": "Assorti (25 sm)", "price": 70000, "image": None},
        {"id": "p8", "name": "Assorti (35 sm)", "price": 99000, "image": None},
        {"id": "p9", "name": "Tovuqli (25 sm)", "price": 65000, "image": None},
        {"id": "p10", "name": "Tovuqli (35 sm)", "price": 75000, "image": None},
        {"id": "p11", "name": "Qo'ziqorinli (25 sm)", "price": 65000, "image": None},
        {"id": "p12", "name": "Qo'ziqorinli (35 sm)", "price": 75000, "image": None},
        {"id": "p13", "name": "Diyor's (New) (35 sm)", "price": 110000, "image": None},
        {"id": "p14", "name": "Diyor's (New) (25 sm)", "price": 70000, "image": None},
        {"id": "p15", "name": "Diyor's (Old/Standard)", "price": 99000, "image": None},
    ],
    "Lavashlar": [
        {"id": "l1", "name": "Lavash Standard", "price": 28000, "image": os.path.join(IMG_DIR, "lavash.jpeg")},
        {"id": "l2", "name": "Lavash (Achchiq)", "price": 30000, "image": os.path.join(IMG_DIR, "lavash.jpeg")},
        {"id": "l3", "name": "Lavash Sirli", "price": 32000, "image": os.path.join(IMG_DIR, "lavash.jpeg")},
        {"id": "l4", "name": "Tandir Lavash", "price": 35000, "image": os.path.join(IMG_DIR, "lavash.jpeg")},
        {"id": "l5", "name": "Adana Lavash", "price": 38000, "image": os.path.join(IMG_DIR, "lavash.jpeg")},
        {"id": "l6", "name": "Diyor's Lavash", "price": 35000, "image": os.path.join(IMG_DIR, "lavash.jpeg")},
        {"id": "l7", "name": "Lavash Chicken", "price": 28000, "image": os.path.join(IMG_DIR, "lavash.jpeg")},
    ],
    "KFC & Tovuq": [
        {"id": "k1", "name": "KFC (Achchiq) 250 gr", "price": 30000, "image": None},
        {"id": "k2", "name": "KFC (File) 120 gr", "price": 20000, "image": None},
        {"id": "k3", "name": "KFC (File) 180 gr", "price": 30000, "image": None},
    ],
    "Hot-Doglar": [
        {"id": "h1", "name": "Hot-Dog", "price": 10000, "image": os.path.join(IMG_DIR, "hotdog.jpeg")},
        {"id": "h2", "name": "Hot-Dog 2X", "price": 13000, "image": os.path.join(IMG_DIR, "hotdog.jpeg")},
        {"id": "h3", "name": "Hot-Dog Canada", "price": 15000, "image": os.path.join(IMG_DIR, "hotdog.jpeg")},
        {"id": "h4", "name": "Hot-Dog Canada 2X", "price": 18000, "image": os.path.join(IMG_DIR, "hotdog.jpeg")},
        {"id": "h5", "name": "Hot-Dog Qazili", "price": 25000, "image": os.path.join(IMG_DIR, "hotdog.jpeg")},
        {"id": "h6", "name": "Hot-Dog Kebab", "price": 25000, "image": os.path.join(IMG_DIR, "hotdog.jpeg")},
        {"id": "h7", "name": "Hot-Dog Chicken", "price": 17000, "image": os.path.join(IMG_DIR, "hotdog.jpeg")},
        {"id": "h8", "name": "Hot-Dog Go'shtli", "price": 18000, "image": os.path.join(IMG_DIR, "hotdog.jpeg")},
    ],
    "Burgerlar": [
        {"id": "b1", "name": "Gamburger", "price": 25000, "image": os.path.join(IMG_DIR, "gammburger.jpeg")},
        {"id": "b2", "name": "Chizburger", "price": 28000, "image": os.path.join(IMG_DIR, "chizburger.jpeg")},
        {"id": "b3", "name": "Chicken Burger", "price": 25000, "image": os.path.join(IMG_DIR, "gammburger.jpeg")},
        {"id": "b4", "name": "Double Burger", "price": 35000, "image": os.path.join(IMG_DIR, "gammburger.jpeg")},
    ],
    "Doner & Garnir": [
        {"id": "dn1", "name": "Doner", "price": 27000, "image": None},
        {"id": "g1", "name": "Fri (Kartoshka)", "price": 16000, "image": None},
        {"id": "g2", "name": "Derevenskiy", "price": 20000, "image": None},
    ],
    "Qo'shimchalar & Souslar": [
        {"id": "ad1", "name": "Xalapeno", "price": 2000, "image": None},
        {"id": "ad2", "name": "Bulochka", "price": 2000, "image": None},
        {"id": "ad3", "name": "Sir (Сыр)", "price": 4000, "image": None},
        {"id": "s1", "name": "Chesnochniy (Oq)", "price": 3000, "image": None},
        {"id": "s2", "name": "Tomatniy (Qizil)", "price": 3000, "image": None},
        {"id": "s3", "name": "Sirniy Sous", "price": 4000, "image": None},
    ]
}

user_carts = {}

class OrderStates(StatesGroup):
    waiting_for_phone = State()
    waiting_for_address = State()

def get_item_count(user_id, item_id):
    cart = user_carts.get(user_id, [])
    return sum(1 for item in cart if item['id'] == item_id)

def get_total_cart_count(user_id):
    return len(user_carts.get(user_id, []))

@router.message(CommandStart())
async def cmd_start(message: types.Message):
    if message.from_user.id not in user_carts: user_carts[message.from_user.id] = []
    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(text="Menyuni ko'rish 📜", callback_data="show_categories"))
    builder.row(types.InlineKeyboardButton(text="Savatcha 🛒", callback_data="show_cart"))
    await message.answer(f"Assalomu alaykum, {message.from_user.full_name}! \nFastFood botiga xush kelibsiz. Nima buyurtma qilamiz?", reply_markup=builder.as_markup())

@router.callback_query(F.data == "show_categories")
async def show_categories(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    cart_count = get_total_cart_count(user_id)
    builder = InlineKeyboardBuilder()
    for cat in MENU.keys(): builder.row(types.InlineKeyboardButton(text=cat, callback_data=f"cat_{cat}"))
    if cart_count > 0: builder.row(types.InlineKeyboardButton(text=f"Savatchaga o'tish 🛒 ({cart_count})", callback_data="show_cart"))
    builder.row(types.InlineKeyboardButton(text="⬅️ Orqaga", callback_data="start_over"))
    if callback.message.photo:
        await callback.message.delete()
        await callback.message.answer("Kategoriyani tanlang:", reply_markup=builder.as_markup())
    else:
        await callback.message.edit_text("Kategoriyani tanlang:", reply_markup=builder.as_markup())

@router.callback_query(F.data.startswith("cat_"))
async def show_items(callback: types.CallbackQuery):
    category = callback.data.split("_")[1]
    items, user_id = MENU.get(category, []), callback.from_user.id
    cart_count = get_total_cart_count(user_id)
    builder = InlineKeyboardBuilder()
    for item in items:
        count = get_item_count(user_id, item['id'])
        text = f"{item['name']} - {item['price']} so'm"
        if count > 0: text = f"✅ {item['name']} ({count})"
        builder.row(types.InlineKeyboardButton(text=text, callback_data=f"view_{item['id']}"))
    if cart_count > 0: builder.row(types.InlineKeyboardButton(text=f"Savatchaga o'tish 🛒 ({cart_count})", callback_data="show_cart"))
    builder.row(types.InlineKeyboardButton(text="⬅️ Kategoriyalar", callback_data="show_categories"))
    text = f"{category} menyusi. Mahsulotni tanlang:"
    if callback.message.photo:
        await callback.message.delete()
        await callback.message.answer(text, reply_markup=builder.as_markup())
    else:
        await callback.message.edit_text(text, reply_markup=builder.as_markup())

@router.callback_query(F.data.startswith("view_"))
async def view_item(callback: types.CallbackQuery):
    item_id, user_id = callback.data.split("_")[1], callback.from_user.id
    found_item, category_name = None, ""
    for cat, items in MENU.items():
        for item in items:
            if item['id'] == item_id: found_item, category_name = item, cat; break
    if not found_item: return await callback.answer("Xatolik!")
    count, cart_count = get_item_count(user_id, item_id), get_total_cart_count(user_id)
    btn_text = f"Savatga qo'shish 📥" if count == 0 else f"Yana qo'shish ({count}) 📥"
    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(text=btn_text, callback_data=f"add_{item_id}"))
    if cart_count > 0: builder.row(types.InlineKeyboardButton(text=f"Savatchaga o'tish 🛒 ({cart_count})", callback_data="show_cart"))
    builder.row(types.InlineKeyboardButton(text="⬅️ Orqaga", callback_data=f"cat_{category_name}"))
    caption = f"🍴 *{found_item['name']}*\n💰 Narxi: {found_item['price']} so'm"
    await callback.message.delete()
    if found_item.get("image") and os.path.exists(found_item["image"]):
        await callback.message.answer_photo(photo=FSInputFile(found_item["image"]), caption=caption, reply_markup=builder.as_markup(), parse_mode="Markdown")
    else:
        await callback.message.answer(caption, reply_markup=builder.as_markup(), parse_mode="Markdown")

@router.callback_query(F.data.startswith("add_"))
async def add_to_cart(callback: types.CallbackQuery):
    item_id, user_id = callback.data.split("_")[1], callback.from_user.id
    if user_id not in user_carts: user_carts[user_id] = []
    found_item = None
    for cat in MENU.values():
        for item in cat:
            if item['id'] == item_id: found_item = item; break
    if found_item:
        user_carts[user_id].append(found_item)
        count, cart_count = get_item_count(user_id, item_id), get_total_cart_count(user_id)
        await callback.answer(f"{found_item['name']} savatga qo'shildi!")
        builder = InlineKeyboardBuilder()
        builder.row(types.InlineKeyboardButton(text=f"Yana qo'shish ({count}) 📥", callback_data=f"add_{item_id}"))
        builder.row(types.InlineKeyboardButton(text=f"Savatchaga o'tish 🛒 ({cart_count})", callback_data="show_cart"))
        category_name = ""
        for cat, items in MENU.items():
            if any(i['id'] == item_id for i in items): category_name = cat; break
        builder.row(types.InlineKeyboardButton(text="⬅️ Orqaga", callback_data=f"cat_{category_name}"))
        await callback.message.edit_reply_markup(reply_markup=builder.as_markup())
    else:
        await callback.answer("Xatolik!")

@router.callback_query(F.data == "show_cart")
async def show_cart(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    cart = user_carts.get(user_id, [])
    if not cart: return await callback.answer("Savatchangiz bo'sh!", show_alert=True)
    text = "🛒 *Sizning savatchangiz:*\n\n"
    total = sum(item['price'] for item in cart)
    counts = Counter(item['id'] for item in cart)
    unique_items = {item['id']: item for item in cart}
    
    builder = InlineKeyboardBuilder()
    for item_id, count in counts.items():
        item = unique_items[item_id]
        text += f"✅ {item['name']} x{count} - {item['price']*count} so'm\n"
        # Control buttons for each item
        builder.row(
            types.InlineKeyboardButton(text="-", callback_data=f"rem_{item_id}"),
            types.InlineKeyboardButton(text=f"{count} ta", callback_data="none"),
            types.InlineKeyboardButton(text="+", callback_data=f"addcart_{item_id}")
        )
    
    text += f"\n*Jami: {total} so'm*"
    builder.row(types.InlineKeyboardButton(text="Buyurtma berish ✅", callback_data="checkout"))
    builder.row(types.InlineKeyboardButton(text="Savatni tozalash 🗑", callback_data="clear_cart"))
    builder.row(types.InlineKeyboardButton(text="⬅️ Menyu", callback_data="show_categories"))
    
    if callback.message.photo:
        await callback.message.delete()
        await callback.message.answer(text, reply_markup=builder.as_markup(), parse_mode="Markdown")
    else:
        try:
            await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="Markdown")
        except:
            await callback.message.delete()
            await callback.message.answer(text, reply_markup=builder.as_markup(), parse_mode="Markdown")

@router.callback_query(F.data.startswith("rem_"))
async def remove_one_from_cart(callback: types.CallbackQuery):
    item_id, user_id = callback.data.split("_")[1], callback.from_user.id
    cart = user_carts.get(user_id, [])
    for i, item in enumerate(cart):
        if item['id'] == item_id:
            cart.pop(i)
            break
    await show_cart(callback)

@router.callback_query(F.data.startswith("addcart_"))
async def add_one_from_cart(callback: types.CallbackQuery):
    item_id, user_id = callback.data.split("_")[1], callback.from_user.id
    found_item = None
    for cat in MENU.values():
        for item in cat:
            if item['id'] == item_id: found_item = item; break
    if found_item: user_carts[user_id].append(found_item)
    await show_cart(callback)

@router.callback_query(F.data == "clear_cart")
async def clear_cart(callback: types.CallbackQuery):
    user_carts[callback.from_user.id] = []
    await callback.answer("Savat tozalandi")
    await start_over(callback)

@router.callback_query(F.data == "checkout")
async def checkout_step1(callback: types.CallbackQuery, state: FSMContext):
    await state.set_state(OrderStates.waiting_for_phone)
    builder = ReplyKeyboardBuilder()
    builder.row(types.KeyboardButton(text="Telefon raqamni yuborish 📱", request_contact=True))
    await callback.message.answer("Iltimos, telefon raqamingizni yuboring:", reply_markup=builder.as_markup(resize_keyboard=True, one_time_keyboard=True))
    await callback.answer()

@router.message(OrderStates.waiting_for_phone, F.contact)
async def checkout_step2(message: types.Message, state: FSMContext):
    await state.update_data(phone=message.contact.phone_number)
    await state.set_state(OrderStates.waiting_for_address)
    builder = ReplyKeyboardBuilder()
    builder.row(types.KeyboardButton(text="Joylashuvni yuborish 📍", request_location=True))
    await message.answer("Endi yetkazib berish manzilini yoki joylashuvingizni yuboring:", reply_markup=builder.as_markup(resize_keyboard=True, one_time_keyboard=True))

@router.message(OrderStates.waiting_for_address)
async def checkout_final(message: types.Message, state: FSMContext):
    data = await state.get_data()
    phone, user_id = data.get('phone'), message.from_user.id
    address = f"Location: {message.location.latitude}, {message.location.longitude}" if message.location else message.text
    cart = user_carts.get(user_id, [])
    total, order_summary = sum(item['price'] for item in cart), f"Yangi buyurtma! 🔥\nMijoz: {message.from_user.full_name}\nTel: {phone}\nManzil: {address}\n\nMahsulotlar:\n"
    counts = Counter(item['id'] for item in cart)
    unique_items = {item['id']: item for item in cart}
    for item_id, count in counts.items(): order_summary += f"- {unique_items[item_id]['name']} x{count}\n"
    order_summary += f"\nJami: {total} so'm"
    logging.info(f"ORDER RECEIVED: {order_summary}")
    await message.answer("Rahmat! Buyurtmangiz qabul qilindi. ✅", reply_markup=types.ReplyKeyboardRemove())
    user_carts[user_id] = []
    await state.clear()

@router.callback_query(F.data == "start_over")
async def start_over(callback: types.CallbackQuery):
    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(text="Menyuni ko'rish 📜", callback_data="show_categories"))
    builder.row(types.InlineKeyboardButton(text="Savatcha 🛒", callback_data="show_cart"))
    if callback.message.photo:
        await callback.message.delete()
        await callback.message.answer("Nima buyurtma qilamiz?", reply_markup=builder.as_markup())
    else:
        await callback.message.edit_text("Nima buyurtma qilamiz?", reply_markup=builder.as_markup())
