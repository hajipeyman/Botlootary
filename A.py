#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import random
from datetime import datetime
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import json
import os
import jdatetime

# =============== تنظیمات اصلی =============== #
BOT_TOKEN = '7971636046:AAFa69cXCPGQuflL7Zpqf3U5otz7gejX2OM'
SUPER_ADMIN_ID = 6479704151
MANAGER_NAME = "مهدی"
MANAGER_USERNAME = "@Mahdi9193a"

# =============== تنظیمات فایل‌ها =============== #
ADMINS_FILE = 'admins.json'
MANAGERS_FILE = 'managers.json'
LOTTERY_HISTORY_FILE = 'lottery_history.json'
CONFIG_FILE = 'config.json'
HOSTS_FILE = 'hosts.json'
CHALLENGES_FILE = 'challenges.json'

# =============== توابع کمکی =============== #
def load_data(filename, default=[]):
    if os.path.exists(filename):
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return default.copy()
    return default.copy()

def save_data(data, filename):
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"خطا در ذخیره‌سازی {filename}: {e}")
        return False

def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            pass
    return {
        "manager_name": MANAGER_NAME,
        "manager_username": MANAGER_USERNAME,
        "super_admin_id": SUPER_ADMIN_ID
    }

def save_config(config):
    return save_data(config, CONFIG_FILE)

def load_lottery_history():
    return load_data(LOTTERY_HISTORY_FILE, {})

def save_lottery_history():
    global lottery_history
    return save_data(lottery_history, LOTTERY_HISTORY_FILE)

def load_hosts():
    return load_data(HOSTS_FILE, [])

def save_hosts(hosts):
    return save_data(hosts, HOSTS_FILE)

def load_challenges():
    return load_data(CHALLENGES_FILE, [])

def save_challenges(challenges):
    return save_data(challenges, CHALLENGES_FILE)

def format_number(num):
    return f"{num:,}".replace(',', '،')

def get_jalali_date():
    now = jdatetime.datetime.now()
    weekdays = {
        0: "شنبه",
        1: "یکشنبه",
        2: "دوشنبه",
        3: "سه‌شنبه",
        4: "چهارشنبه",
        5: "پنجشنبه",
        6: "جمعه"
    }
    weekday = weekdays[now.weekday()]
    return f"{weekday} {now.year}/{now.month}/{now.day} - {now.hour}:{now.minute}:{now.second}"

# =============== بارگذاری اولیه داده‌ها =============== #
config = load_config()
admin_list = load_data(ADMINS_FILE, [config["super_admin_id"]])
manager_list = load_data(MANAGERS_FILE, [])
hosts_list = load_hosts()
challenges_list = load_challenges()
user_sessions = {}
lottery_history = load_lottery_history()

# =============== توابع دسترسی =============== #
def is_admin(user_id):
    return user_id in admin_list or is_manager(user_id) or is_super_admin(user_id)

def is_manager(user_id):
    return user_id in manager_list

def is_super_admin(user_id):
    return user_id == config["super_admin_id"]

# =============== کیبوردها =============== #
def get_admin_keyboard(user_id):
    keyboard = [
        [KeyboardButton("🎲 اجرای قرعه کشی")],
        [KeyboardButton("📋 تاریخچه قرعه‌کشی‌ها")]
    ]
    
    if is_super_admin(user_id) or is_manager(user_id):
        keyboard.append([KeyboardButton("👥 مدیریت ادمین‌ها")])
        keyboard.append([KeyboardButton("👤 مدیریت معاونین")])
        keyboard.append([KeyboardButton("🎮 مدیریت بازی‌ها")])
    
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def get_user_keyboard():
    return ReplyKeyboardMarkup([
        [KeyboardButton("📋 مشاهده نتایج")]
    ], resize_keyboard=True)

def get_manager_management_keyboard():
    return ReplyKeyboardMarkup([
        [KeyboardButton("➕ اضافه کردن معاون")],
        [KeyboardButton("➖ حذف معاون")],
        [KeyboardButton("📄 لیست معاونین")],
        [KeyboardButton("🔙 بازگشت")]
    ], resize_keyboard=True)

def get_admin_management_keyboard():
    return ReplyKeyboardMarkup([
        [KeyboardButton("➕ اضافه کردن ادمین")],
        [KeyboardButton("➖ حذف ادمین")],
        [KeyboardButton("📄 لیست ادمین‌ها")],
        [KeyboardButton("🔙 بازگشت")]
    ], resize_keyboard=True)

def get_games_management_keyboard():
    return ReplyKeyboardMarkup([
        [KeyboardButton("👤 ثبت گرداننده جدید")],
        [KeyboardButton("📋 لیست گرداننده‌ها")],
        [KeyboardButton("🗑️ حذف گرداننده")],
        [KeyboardButton("🎯 ثبت چالش جدید")],
        [KeyboardButton("📜 لیست چالش‌ها")],
        [KeyboardButton("❌ حذف چالش")],
        [KeyboardButton("📊 گزارش‌ها")],
        [KeyboardButton("🔙 بازگشت")]
    ], resize_keyboard=True)

def get_back_keyboard():
    return ReplyKeyboardMarkup([
        [KeyboardButton("🔙 بازگشت")]
    ], resize_keyboard=True)

def get_finish_list_keyboard():
    return ReplyKeyboardMarkup([
        [KeyboardButton("✅ اتمام لیست")],
        [KeyboardButton("✏️ ویرایش لیست")],
        [KeyboardButton("🔙 بازگشت")]
    ], resize_keyboard=True)

def get_ready_keyboard():
    return ReplyKeyboardMarkup([
        [KeyboardButton("🎲 اجرای قرعه کشی")],
        [KeyboardButton("🔙 بازگشت")]
    ], resize_keyboard=True)

def get_history_keyboard():
    all_lotteries = []
    for admin_id in lottery_history:
        for lottery in lottery_history[admin_id]:
            all_lotteries.append(lottery)
    
    if not all_lotteries:
        return get_back_keyboard()
    
    all_lotteries.sort(key=lambda x: x.get('date', ''), reverse=True)
    
    keyboard = []
    for lottery in all_lotteries[:20]:
        lottery_name = lottery.get('name', 'بدون نام')
        keyboard.append([KeyboardButton(f"📋 {lottery_name}")])
    
    keyboard.append([KeyboardButton("🔙 بازگشت")])
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def get_selection_keyboard(items, selected_items, selection_type):
    keyboard = []
    
    # ایجاد دکمه‌ها برای آیتم‌ها
    for item in items:
        status = "✅ " if item in selected_items else "◻️ "
        keyboard.append([KeyboardButton(f"{status}{item}")])
    
    # دکمه‌های عملیاتی
    keyboard.append([KeyboardButton("➕ افزودن موارد بیشتر" if selection_type == "challenges" else "➕ افزودن گردانندگان بیشتر")])
    keyboard.append([KeyboardButton("✅ تأیید و ادامه")])
    keyboard.append([KeyboardButton("🔙 بازگشت")])
    
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

# =============== دستورات اصلی =============== #
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_name = update.effective_user.first_name or "کاربر"
    
    if user_id not in user_sessions:
        user_sessions[user_id] = {
            'state': 'main',
            'names': [],
            'count': 0,
            'lottery_name': '',
            'total_prize': 0,
            'prize_per_person': 0,
            'temp_user_id': None,
            'selected_hosts': [],
            'selected_challenges': []
        }
    
    if is_admin(user_id) and user_id not in lottery_history:
        lottery_history[user_id] = []
        save_lottery_history()
    
    if is_super_admin(user_id):
        role = "مدیر اصلی 👑"
    elif is_manager(user_id):
        role = "معاون 🔰"
    elif is_admin(user_id):
        role = "ادمین ✅"
    else:
        role = "کاربر 👤"
    
    welcome_text = (
        f"🎯 سلام {user_name}!\n\n"
        f"نقش شما: {role}\n\n"
        "برای استفاده از امکانات ربات از دکمه‌های زیر استفاده کنید."
    )
    
    if is_admin(user_id):
        keyboard = get_admin_keyboard(user_id)
    else:
        welcome_text += "\n\nℹ️ برای ارتقا به ادمین با مدیر تماس بگیرید: " + config["manager_username"]
        keyboard = get_user_keyboard()
    
    await update.message.reply_text(welcome_text, reply_markup=keyboard)

async def get_user_id_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_name = update.effective_user.first_name or "کاربر"
    
    if is_super_admin(user_id):
        role = "مدیر اصلی 👑"
    elif is_manager(user_id):
        role = "معاون 🔰"
    elif is_admin(user_id):
        role = "ادمین ✅"
    else:
        role = "کاربر 👤"
    
    await update.message.reply_text(
        f"🆔 اطلاعات حساب شما:\n\n"
        f"• نام: {user_name}\n"
        f"• شناسه کاربری: `{user_id}`\n"
        f"• نقش: {role}\n\n"
        f"🔐 از این شناسه برای مدیریت دسترسی‌ها استفاده می‌شود.",
        parse_mode='Markdown',
        reply_markup=get_back_keyboard() if is_admin(user_id) else None
    )

# =============== مدیریت معاونین =============== #
async def handle_manager_management(update: Update, user_id: int):
    if not is_super_admin(user_id):
        await update.message.reply_text(
            "❌ فقط مدیر اصلی می‌تواند معاونین را مدیریت کند!",
            reply_markup=get_admin_keyboard(user_id)
        )
        return
    
    await update.message.reply_text(
        "👤 مدیریت معاونین:\n\n"
        "معاونین می‌توانند تمام امکانات مدیر اصلی را داشته باشند به جز:\n"
        "• تغییر اطلاعات مدیر اصلی\n"
        "• حذف خودشان\n\n"
        "لطفا گزینه مورد نظر را انتخاب کنید:",
        reply_markup=get_manager_management_keyboard()
    )

async def handle_add_manager_request(update: Update, user_id: int, session: dict):
    if not is_super_admin(user_id):
        await update.message.reply_text(
            "❌ فقط مدیر اصلی می‌تواند معاون اضافه کند!",
            reply_markup=get_admin_keyboard(user_id))
        return
    
    session['state'] = 'adding_manager'
    await update.message.reply_text(
        "➕ اضافه کردن معاون جدید:\n\n"
        "لطفاً شناسه کاربری فرد مورد نظر را ارسال کنید.\n\n"
        "💡 کاربر می‌تواند با دستور /myid شناسه خود را دریافت کند.\n\n"
        "👇 شناسه کاربری را وارد کنید:",
        reply_markup=get_back_keyboard()
    )

async def handle_add_manager(update: Update, user_id: int, session: dict, text: str):
    try:
        new_manager_id = int(text.strip())
        
        if new_manager_id in manager_list:
            await update.message.reply_text(
                f"⚠️ کاربر {new_manager_id} قبلاً معاون است!",
                reply_markup=get_manager_management_keyboard()
            )
        else:
            manager_list.append(new_manager_id)
            if save_data(manager_list, MANAGERS_FILE):
                if new_manager_id not in lottery_history:
                    lottery_history[new_manager_id] = []
                    save_lottery_history()
                
                await update.message.reply_text(
                    f"✅ کاربر {new_manager_id} با موفقیت به عنوان معاون اضافه شد!\n\n"
                    f"🔢 تعداد کل معاونین: {len(manager_list)}",
                    reply_markup=get_manager_management_keyboard()
                )
            else:
                await update.message.reply_text(
                    "❌ خطا در ذخیره اطلاعات! لطفاً دوباره تلاش کنید.",
                    reply_markup=get_manager_management_keyboard()
                )
        
        session['state'] = 'main'
        
    except ValueError:
        await update.message.reply_text(
            "❌ شناسه کاربری نامعتبر!\n"
            "لطفاً یک عدد معتبر وارد کنید.\n\n"
            "مثال: 123456789"
        )

async def handle_remove_manager_request(update: Update, user_id: int):
    if not is_super_admin(user_id):
        await update.message.reply_text(
            "❌ فقط مدیر اصلی می‌تواند معاون حذف کند!",
            reply_markup=get_admin_keyboard(user_id))
        return
    
    removable_managers = [m for m in manager_list if m != user_id]
    
    if not removable_managers:
        await update.message.reply_text(
            "⚠️ هیچ معاون قابل حذفی وجود ندارد!",
            reply_markup=get_manager_management_keyboard()
        )
        return
    
    text = "➖ حذف معاون:\n\nشناسه کاربری معاونی که می‌خواهید حذف کنید را وارد کنید:\n\n"
    text += "📋 معاونین قابل حذف:\n"
    for manager_id in removable_managers:
        text += f"• {manager_id}\n"
    
    user_sessions[user_id]['state'] = 'removing_manager'
    
    await update.message.reply_text(text, reply_markup=get_back_keyboard())

async def handle_remove_manager(update: Update, user_id: int, text: str):
    try:
        manager_to_remove = int(text.strip())
        
        if manager_to_remove not in manager_list:
            await update.message.reply_text(
                f"❌ کاربر {manager_to_remove} در لیست معاونین وجود ندارد!",
                reply_markup=get_manager_management_keyboard()
            )
        elif manager_to_remove == user_id:
            await update.message.reply_text(
                "❌ نمی‌توانید خودتان را حذف کنید!",
                reply_markup=get_manager_management_keyboard()
            )
        else:
            manager_list.remove(manager_to_remove)
            if save_data(manager_list, MANAGERS_FILE):
                await update.message.reply_text(
                    f"✅ کاربر {manager_to_remove} با موفقیت از لیست معاونین حذف شد!\n\n"
                    f"🔢 تعداد کل معاونین: {len(manager_list)}",
                    reply_markup=get_manager_management_keyboard()
                )
            else:
                await update.message.reply_text(
                    "❌ خطا در ذخیره اطلاعات! لطفاً دوباره تلاش کنید.",
                    reply_markup=get_manager_management_keyboard()
                )
        
        user_sessions[user_id]['state'] = 'main'
        
    except ValueError:
        await update.message.reply_text(
            "❌ شناسه کاربری نامعتبر!\n"
            "لطفاً یک عدد معتبر وارد کنید."
        )

async def handle_list_managers(update: Update, user_id: int):
    if not is_super_admin(user_id):
        await update.message.reply_text(
            "❌ فقط مدیر اصلی می‌تواند لیست معاونین را مشاهده کند!",
            reply_markup=get_admin_keyboard(user_id))
        return
    
    text = f"📄 لیست معاونین:\n\n🔢 تعداد کل: {len(manager_list)}\n\n"
    
    for i, manager_id in enumerate(manager_list, 1):
        text += f"{i}. {manager_id} (معاون) 🔰\n"
    
    await update.message.reply_text(text, reply_markup=get_manager_management_keyboard())

# =============== مدیریت ادمین‌ها =============== #
async def handle_admin_management(update: Update, user_id: int):
    if not (is_super_admin(user_id) or is_manager(user_id)):
        await update.message.reply_text(
            "❌ فقط مدیر اصلی و معاونین می‌توانند ادمین‌ها را مدیریت کنند!",
            reply_markup=get_admin_keyboard(user_id))
        return
    
    await update.message.reply_text(
        "👥 مدیریت ادمین‌ها:\n\n"
        "شما می‌توانید ادمین‌های جدید اضافه یا حذف کنید.\n\n"
        "لطفا گزینه مورد نظر را انتخاب کنید:",
        reply_markup=get_admin_management_keyboard()
    )

async def handle_add_admin_request(update: Update, user_id: int, session: dict):
    if not (is_super_admin(user_id) or is_manager(user_id)):
        await update.message.reply_text(
            "❌ فقط مدیر اصلی و معاونین می‌توانند ادمین اضافه کنند!",
            reply_markup=get_admin_keyboard(user_id))
        return
    
    session['state'] = 'adding_admin'
    await update.message.reply_text(
        "➕ اضافه کردن ادمین جدید:\n\n"
        "لطفاً شناسه کاربری فرد مورد نظر را ارسال کنید.\n\n"
        "💡 کاربر می‌تواند با دستور /myid شناسه خود را دریافت کند.\n\n"
        "👇 شناسه کاربری را وارد کنید:",
        reply_markup=get_back_keyboard()
    )

async def handle_add_admin(update: Update, user_id: int, session: dict, text: str):
    try:
        new_admin_id = int(text.strip())
        
        if new_admin_id in admin_list:
            await update.message.reply_text(
                f"⚠️ کاربر {new_admin_id} قبلاً ادمین است!",
                reply_markup=get_admin_management_keyboard()
            )
        else:
            admin_list.append(new_admin_id)
            if save_data(admin_list, ADMINS_FILE):
                if new_admin_id not in lottery_history:
                    lottery_history[new_admin_id] = []
                    save_lottery_history()
                
                await update.message.reply_text(
                    f"✅ کاربر {new_admin_id} با موفقیت به عنوان ادمین اضافه شد!\n\n"
                    f"🔢 تعداد کل ادمین‌ها: {len(admin_list)}",
                    reply_markup=get_admin_management_keyboard()
                )
            else:
                await update.message.reply_text(
                    "❌ خطا در ذخیره اطلاعات! لطفاً دوباره تلاش کنید.",
                    reply_markup=get_admin_management_keyboard()
                )
        
        session['state'] = 'main'
        
    except ValueError:
        await update.message.reply_text(
            "❌ شناسه کاربری نامعتبر!\n"
            "لطفاً یک عدد معتبر وارد کنید.\n\n"
            "مثال: 123456789"
        )

async def handle_remove_admin_request(update: Update, user_id: int):
    if not (is_super_admin(user_id) or is_manager(user_id)):
        await update.message.reply_text(
            "❌ فقط مدیر اصلی و معاونین می‌توانند ادمین حذف کنند!",
            reply_markup=get_admin_keyboard(user_id))
        return
    
    removable_admins = [admin for admin in admin_list 
                       if admin != config["super_admin_id"] 
                       and admin not in manager_list]
    
    if not removable_admins:
        await update.message.reply_text(
            "⚠️ هیچ ادمین قابل حذفی وجود ندارد!",
            reply_markup=get_admin_management_keyboard()
        )
        return
    
    text = "➖ حذف ادمین:\n\nشناسه کاربری ادمینی که می‌خواهید حذف کنید را وارد کنید:\n\n"
    text += "📋 ادمین‌های قابل حذف:\n"
    for admin_id in removable_admins:
        text += f"• {admin_id}\n"
    
    user_sessions[user_id]['state'] = 'removing_admin'
    
    await update.message.reply_text(text, reply_markup=get_back_keyboard())

async def handle_remove_admin(update: Update, user_id: int, text: str):
    try:
        admin_to_remove = int(text.strip())
        
        if admin_to_remove == config["super_admin_id"]:
            await update.message.reply_text(
                "❌ نمی‌توان مدیر اصلی را حذف کرد!",
                reply_markup=get_admin_management_keyboard()
            )
        elif admin_to_remove in manager_list:
            await update.message.reply_text(
                "❌ معاونین فقط توسط مدیر اصلی قابل حذف هستند!",
                reply_markup=get_admin_management_keyboard()
            )
        elif admin_to_remove not in admin_list:
            await update.message.reply_text(
                f"❌ کاربر {admin_to_remove} در لیست ادمین‌ها وجود ندارد!",
                reply_markup=get_admin_management_keyboard()
            )
        else:
            admin_list.remove(admin_to_remove)
            if save_data(admin_list, ADMINS_FILE):
                await update.message.reply_text(
                    f"✅ کاربر {admin_to_remove} با موفقیت از لیست ادمین‌ها حذف شد!\n\n"
                    f"🔢 تعداد کل ادمین‌ها: {len(admin_list)}",
                    reply_markup=get_admin_management_keyboard()
                )
            else:
                await update.message.reply_text(
                    "❌ خطا در ذخیره اطلاعات! لطفاً دوباره تلاش کنید.",
                    reply_markup=get_admin_management_keyboard()
                )
        
        user_sessions[user_id]['state'] = 'main'
        
    except ValueError:
        await update.message.reply_text(
            "❌ شناسه کاربری نامعتبر!\n"
            "لطفاً یک عدد معتبر وارد کنید."
        )

async def handle_list_admins(update: Update, user_id: int):
    if not (is_super_admin(user_id) or is_manager(user_id)):
        await update.message.reply_text(
            "❌ فقط مدیر اصلی و معاونین می‌توانند لیست ادمین‌ها را مشاهده کنند!",
            reply_markup=get_admin_keyboard(user_id))
        return
    
    text = f"📄 لیست ادمین‌ها:\n\n🔢 تعداد کل: {len(admin_list)}\n\n"
    
    for i, admin_id in enumerate(admin_list, 1):
        if admin_id == config["super_admin_id"]:
            text += f"{i}. {admin_id} (مدیر اصلی) 👑\n"
        elif admin_id in manager_list:
            text += f"{i}. {admin_id} (معاون) 🔰\n"
        else:
            text += f"{i}. {admin_id} (ادمین) ✅\n"
    
    await update.message.reply_text(text, reply_markup=get_admin_management_keyboard())

# =============== مدیریت بازی‌ها =============== #
async def handle_games_management(update: Update, user_id: int):
    if not (is_super_admin(user_id) or is_manager(user_id)):
        await update.message.reply_text(
            "❌ فقط مدیر اصلی و معاونین می‌توانند بازی‌ها را مدیریت کنند!",
            reply_markup=get_admin_keyboard(user_id))
        return
    
    await update.message.reply_text(
        "🎮 مدیریت بازی‌ها و چالش‌ها:\n\n"
        "از گزینه‌های زیر برای مدیریت گرداننده‌ها و چالش‌ها استفاده کنید:",
        reply_markup=get_games_management_keyboard()
    )

async def handle_add_host_request(update: Update, user_id: int, session: dict):
    session['state'] = 'adding_host'
    await update.message.reply_text(
        "👤 افزودن گرداننده جدید:\n\n"
        "لطفاً نام کامل گرداننده را وارد کنید:",
        reply_markup=get_back_keyboard()
    )

async def handle_add_host(update: Update, user_id: int, session: dict, text: str):
    hosts = load_hosts()
    if text.strip() in hosts:
        await update.message.reply_text(
            f"⚠️ گرداننده '{text.strip()}' قبلاً ثبت شده است!",
            reply_markup=get_games_management_keyboard()
        )
    else:
        hosts.append(text.strip())
        if save_hosts(hosts):
            await update.message.reply_text(
                f"✅ گرداننده '{text.strip()}' با موفقیت ثبت شد!",
                reply_markup=get_games_management_keyboard()
            )
        else:
            await update.message.reply_text(
                "❌ خطا در ذخیره اطلاعات!",
                reply_markup=get_games_management_keyboard()
            )
    session['state'] = 'main'

async def handle_add_challenge_request(update: Update, user_id: int, session: dict):
    session['state'] = 'adding_challenge'
    await update.message.reply_text(
        "🎯 افزودن چالش جدید:\n\n"
        "لطفاً نام چالش را وارد کنید:",
        reply_markup=get_back_keyboard()
    )

async def handle_add_challenge(update: Update, user_id: int, session: dict, text: str):
    challenges = load_challenges()
    if text.strip() in challenges:
        await update.message.reply_text(
            f"⚠️ چالش '{text.strip()}' قبلاً ثبت شده است!",
            reply_markup=get_games_management_keyboard()
        )
    else:
        challenges.append(text.strip())
        if save_challenges(challenges):
            await update.message.reply_text(
                f"✅ چالش '{text.strip()}' با موفقیت ثبت شد!",
                reply_markup=get_games_management_keyboard()
            )
        else:
            await update.message.reply_text(
                "❌ خطا در ذخیره اطلاعات!",
                reply_markup=get_games_management_keyboard()
            )
    session['state'] = 'main'

async def handle_list_hosts(update: Update, user_id: int):
    hosts = load_hosts()
    if not hosts:
        text = "📭 لیست گرداننده‌ها خالی است!"
    else:
        text = "📋 لیست گرداننده‌ها:\n\n" + "\n".join(f"• {host}" for host in hosts)
    await update.message.reply_text(text, reply_markup=get_games_management_keyboard())

async def handle_list_challenges(update: Update, user_id: int):
    challenges = load_challenges()
    if not challenges:
        text = "📭 لیست چالش‌ها خالی است!"
    else:
        text = "📜 لیست چالش‌ها:\n\n" + "\n".join(f"• {challenge}" for challenge in challenges)
    await update.message.reply_text(text, reply_markup=get_games_management_keyboard())

async def handle_remove_host_request(update: Update, user_id: int, session: dict):
    hosts = load_hosts()
    if not hosts:
        await update.message.reply_text(
            "⚠️ لیست گرداننده‌ها خالی است!",
            reply_markup=get_games_management_keyboard()
        )
        return
    
    session['state'] = 'removing_host'
    text = "🗑️ حذف گرداننده:\n\nلطفاً نام گرداننده را انتخاب کنید:\n\n"
    text += "\n".join(f"• {host}" for host in hosts)
    await update.message.reply_text(text, reply_markup=get_back_keyboard())

async def handle_remove_host(update: Update, user_id: int, session: dict, text: str):
    hosts = load_hosts()
    if text.strip() in hosts:
        hosts.remove(text.strip())
        save_hosts(hosts)
        await update.message.reply_text(
            f"✅ گرداننده '{text.strip()}' با موفقیت حذف شد!",
            reply_markup=get_games_management_keyboard()
        )
    else:
        await update.message.reply_text(
            f"❌ گرداننده '{text.strip()}' یافت نشد!",
            reply_markup=get_games_management_keyboard()
        )
    session['state'] = 'main'

async def handle_remove_challenge_request(update: Update, user_id: int, session: dict):
    challenges = load_challenges()
    if not challenges:
        await update.message.reply_text(
            "⚠️ لیست چالش‌ها خالی است!",
            reply_markup=get_games_management_keyboard()
        )
        return
    
    session['state'] = 'removing_challenge'
    text = "❌ حذف چالش:\n\nلطفاً نام چالش را انتخاب کنید:\n\n"
    text += "\n".join(f"• {challenge}" for challenge in challenges)
    await update.message.reply_text(text, reply_markup=get_back_keyboard())

async def handle_remove_challenge(update: Update, user_id: int, session: dict, text: str):
    challenges = load_challenges()
    if text.strip() in challenges:
        challenges.remove(text.strip())
        save_challenges(challenges)
        await update.message.reply_text(
            f"✅ چالش '{text.strip()}' با موفقیت حذف شد!",
            reply_markup=get_games_management_keyboard()
        )
    else:
        await update.message.reply_text(
            f"❌ چالش '{text.strip()}' یافت نشد!",
            reply_markup=get_games_management_keyboard()
        )
    session['state'] = 'main'

async def handle_reports(update: Update, user_id: int):
    await update.message.reply_text(
        "📊 گزارش‌ها در دست توسعه...\nبه زودی قابلیت‌های گزارش‌گیری کامل اضافه خواهد شد.",
        reply_markup=get_games_management_keyboard()
    )

# =============== مدیریت پیام‌ها =============== #
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text
    
    if user_id not in user_sessions:
        user_sessions[user_id] = {
            'state': 'main',
            'names': [],
            'count': 0,
            'lottery_name': '',
            'total_prize': 0,
            'prize_per_person': 0,
            'temp_user_id': None,
            'selected_hosts': [],
            'selected_challenges': []
        }
    
    session = user_sessions[user_id]
    
    # تشخیص دستورات اصلی
    if text == "🎲 اجرای قرعه کشی":
        await handle_start_lottery(update, user_id, session)
    elif text in ["📋 تاریخچه قرعه‌کشی‌ها", "📋 مشاهده نتایج"]:
        await handle_view_history(update, user_id)
    elif text == "👥 مدیریت ادمین‌ها":
        await handle_admin_management(update, user_id)
    elif text == "👤 مدیریت معاونین":
        await handle_manager_management(update, user_id)
    elif text == "🎮 مدیریت بازی‌ها":
        await handle_games_management(update, user_id)
    elif text == "➕ اضافه کردن ادمین":
        await handle_add_admin_request(update, user_id, session)
    elif text == "➕ اضافه کردن معاون":
        await handle_add_manager_request(update, user_id, session)
    elif text == "➖ حذف ادمین":
        await handle_remove_admin_request(update, user_id)
    elif text == "➖ حذف معاون":
        await handle_remove_manager_request(update, user_id)
    elif text == "📄 لیست ادمین‌ها":
        await handle_list_admins(update, user_id)
    elif text == "📄 لیست معاونین":
        await handle_list_managers(update, user_id)
    elif text == "👤 ثبت گرداننده جدید":
        await handle_add_host_request(update, user_id, session)
    elif text == "🎯 ثبت چالش جدید":
        await handle_add_challenge_request(update, user_id, session)
    elif text == "📋 لیست گرداننده‌ها":
        await handle_list_hosts(update, user_id)
    elif text == "📜 لیست چالش‌ها":
        await handle_list_challenges(update, user_id)
    elif text == "🗑️ حذف گرداننده":
        await handle_remove_host_request(update, user_id, session)
    elif text == "❌ حذف چالش":
        await handle_remove_challenge_request(update, user_id, session)
    elif text == "📊 گزارش‌ها":
        await handle_reports(update, user_id)
    elif text in ["🔙 بازگشت", "🔙 بازگشت به منوی اصلی"]:
        await handle_back_to_main(update, user_id, session)
    elif text == "✅ اتمام لیست":
        await handle_finish_list(update, user_id, session)
    elif text == "✏️ ویرایش لیست":
        await handle_edit_list(update, user_id, session)
    else:
        # مدیریت state ها
        if session['state'] == 'getting_lottery_name':
            await handle_lottery_name(update, user_id, session, text)
        elif session['state'] == 'selecting_challenges':
            await handle_select_challenges(update, user_id, session, text)
        elif session['state'] == 'selecting_hosts':
            await handle_select_hosts(update, user_id, session, text)
        elif session['state'] == 'getting_total_prize':
            await handle_total_prize(update, user_id, session, text)
        elif session['state'] == 'collecting_names':
            await handle_collecting_names(update, user_id, session, text)
        elif session['state'] == 'getting_count':
            await handle_getting_count(update, user_id, session, text)
        elif session['state'] == 'getting_prize_per_person':
            await handle_prize_per_person(update, user_id, session, text)
        elif session['state'] == 'ready_to_draw' and text == "🎲 اجرای قرعه کشی":
            await execute_lottery(update, user_id, session)
        elif session['state'] == 'adding_admin':
            await handle_add_admin(update, user_id, session, text)
        elif session['state'] == 'adding_manager':
            await handle_add_manager(update, user_id, session, text)
        elif session['state'] == 'adding_host':
            await handle_add_host(update, user_id, session, text)
        elif session['state'] == 'adding_challenge':
            await handle_add_challenge(update, user_id, session, text)
        elif session['state'] == 'removing_admin':
            await handle_remove_admin(update, user_id, text)
        elif session['state'] == 'removing_manager':
            await handle_remove_manager(update, user_id, text)
        elif session['state'] == 'removing_host':
            await handle_remove_host(update, user_id, session, text)
        elif session['state'] == 'removing_challenge':
            await handle_remove_challenge(update, user_id, session, text)
        else:
            await handle_lottery_selection(update, user_id, text)

# =============== توابع قرعه‌کشی =============== #
async def handle_start_lottery(update: Update, user_id: int, session: dict):
    if session['state'] == 'ready_to_draw':
        await execute_lottery(update, user_id, session)
    else:
        session['state'] = 'getting_lottery_name'
        session['names'] = []
        session['lottery_name'] = ''
        session['total_prize'] = 0
        session['prize_per_person'] = 0
        session['selected_hosts'] = []
        session['selected_challenges'] = []
        
        await update.message.reply_text(
            "🏷️ ابتدا یک نام برای این قرعه‌کشی وارد کنید:\n\n"
            "مثال: قرعه‌کشی جایزه، انتخاب تیم، قرعه هدیه و...\n\n"
            "👇 نام قرعه‌کشی را بنویسید:",
            reply_markup=get_back_keyboard()
        )

async def handle_lottery_name(update: Update, user_id: int, session: dict, text: str):
    if not text.strip():
        await update.message.reply_text(
            "❌ نام نامعتبر!\n"
            "لطفاً یک نام معتبر برای قرعه‌کشی وارد کنید."
        )
        return

    session['lottery_name'] = text.strip()
    session['state'] = 'selecting_challenges'
    
    challenges = load_challenges()
    if not challenges:
        await update.message.reply_text(
            "⚠️ هیچ چالشی ثبت نشده است! ابتدا از منوی مدیریت بازی‌ها چالش اضافه کنید.",
            reply_markup=get_back_keyboard()
        )
        return
    
    keyboard = get_selection_keyboard(challenges, session['selected_challenges'], "challenges")
    await update.message.reply_text(
        "🎯 چالش‌های مرتبط را انتخاب کنید:\n\n"
        "• برای انتخاب/لغو انتخاب روی نام چالش کلیک کنید\n"
        "• برای افزودن چالش‌های بیشتر از دکمه پایین استفاده کنید\n"
        "• پس از اتمام، 'تأیید و ادامه' را بزنید",
        reply_markup=keyboard
    )

async def handle_select_challenges(update: Update, user_id: int, session: dict, text: str):
    challenges = load_challenges()
    
    if text == "➕ افزودن موارد بیشتر":
        session['state'] = 'adding_challenge'
        await update.message.reply_text(
            "🎯 افزودن چالش جدید:\n\n"
            "لطفاً نام چالش جدید را وارد کنید:",
            reply_markup=get_back_keyboard()
        )
        return
    
    if text == "✅ تأیید و ادامه":
        if not session['selected_challenges']:
            await update.message.reply_text(
                "❌ حداقل یک چالش باید انتخاب کنید!",
                reply_markup=get_back_keyboard()
            )
            return
        
        session['state'] = 'selecting_hosts'
        hosts = load_hosts()
        
        if not hosts:
            await update.message.reply_text(
                "⚠️ هیچ گرداننده‌ای ثبت نشده است! ابتدا از منوی مدیریت بازی‌ها گرداننده اضافه کنید.",
                reply_markup=get_back_keyboard()
            )
            return
        
        keyboard = get_selection_keyboard(hosts, session['selected_hosts'], "hosts")
        await update.message.reply_text(
            "👥 گرداننده‌های مرتبط را انتخاب کنید:\n\n"
            "• برای انتخاب/لغو انتخاب روی نام گرداننده کلیک کنید\n"
            "• برای افزودن گردانندگان بیشتر از دکمه پایین استفاده کنید\n"
            "• پس از اتمام، 'تأیید و ادامه' را بزنید",
            reply_markup=keyboard
        )
        return
    
    if text == "🔙 بازگشت":
        session['state'] = 'main'
        await update.message.reply_text(
            "🏠 به منوی اصلی بازگشتید",
            reply_markup=get_admin_keyboard(user_id)
        )
        return
    
    # انتخاب چالش
    selected_challenge = text.replace("✅ ", "").replace("◻️ ", "")
    
    if selected_challenge in challenges:
        if selected_challenge in session['selected_challenges']:
            session['selected_challenges'].remove(selected_challenge)
            action = "حذف"
        else:
            session['selected_challenges'].append(selected_challenge)
            action = "اضافه"
        
        keyboard = get_selection_keyboard(challenges, session['selected_challenges'], "challenges")
        await update.message.reply_text(
            f"✅ چالش '{selected_challenge}' با موفقیت {action} شد!\n"
            f"تعداد چالش‌های انتخاب شده: {len(session['selected_challenges'])}",
            reply_markup=keyboard
        )
    else:
        await update.message.reply_text(
            f"❌ چالش '{selected_challenge}' یافت نشد!",
            reply_markup=get_back_keyboard()
        )

async def handle_select_hosts(update: Update, user_id: int, session: dict, text: str):
    hosts = load_hosts()
    
    if text == "➕ افزودن گردانندگان بیشتر":
        session['state'] = 'adding_host'
        await update.message.reply_text(
            "👤 افزودن گرداننده جدید:\n\n"
            "لطفاً نام گرداننده جدید را وارد کنید:",
            reply_markup=get_back_keyboard()
        )
        return
    
    if text == "✅ تأیید و ادامه":
        if not session['selected_hosts']:
            await update.message.reply_text(
                "❌ حداقل یک گرداننده باید انتخاب کنید!",
                reply_markup=get_back_keyboard()
            )
            return
        
        session['state'] = 'getting_total_prize'
        await update.message.reply_text(
            f"✅ چالش‌ها: {', '.join(session['selected_challenges'])}\n"
            f"✅ گرداننده‌ها: {', '.join(session['selected_hosts'])}\n\n"
            "💰 حالا مبلغ کل اسپانسری (جایزه) را وارد کنید:\n\n"
            "مثال: 500000 (برای ۵۰۰،۰۰۰ تومان)\n\n"
            "👇 مبلغ کل را بنویسید:",
            reply_markup=get_back_keyboard()
        )
        return
    
    if text == "🔙 بازگشت":
        session['state'] = 'selecting_challenges'
        challenges = load_challenges()
        
        keyboard = get_selection_keyboard(challenges, session['selected_challenges'], "challenges")
        await update.message.reply_text(
            "🎯 چالش‌های مرتبط را انتخاب کنید:",
            reply_markup=keyboard
        )
        return
    
    # انتخاب گرداننده
    selected_host = text.replace("✅ ", "").replace("◻️ ", "")
    
    if selected_host in hosts:
        if selected_host in session['selected_hosts']:
            session['selected_hosts'].remove(selected_host)
            action = "حذف"
        else:
            session['selected_hosts'].append(selected_host)
            action = "اضافه"
        
        keyboard = get_selection_keyboard(hosts, session['selected_hosts'], "hosts")
        await update.message.reply_text(
            f"✅ گرداننده '{selected_host}' با موفقیت {action} شد!\n"
            f"تعداد گردانندگان انتخاب شده: {len(session['selected_hosts'])}",
            reply_markup=keyboard
        )
    else:
        await update.message.reply_text(
            f"❌ گرداننده '{selected_host}' یافت نشد!",
            reply_markup=get_back_keyboard()
        )

async def handle_total_prize(update: Update, user_id: int, session: dict, text: str):
    try:
        total_prize = int(text.strip())
        if total_prize <= 0:
            raise ValueError()
            
        session['total_prize'] = total_prize
        session['state'] = 'collecting_names'
        
        await update.message.reply_text(
            f"✅ نام قرعه‌کشی: \"{session['lottery_name']}\"\n"
            f"💰 مبلغ کل اسپانسری: {format_number(total_prize)} تومان\n\n"
            "📝 حالا لطفاً لیست اسامی را وارد کنید:\n\n"
            "• هر اسم را در یک خط جداگانه بنویسید\n"
            "• می‌توانید تا هزاران اسم وارد کنید\n"
            "• پس از تمام شدن، روی \"اتمام لیست\" کلیک کنید\n"
            "• برای ویرایش اسامی از \"ویرایش لیست\" استفاده کنید\n\n"
            "👇 شروع کنید:",
            reply_markup=get_finish_list_keyboard()
        )
        
    except ValueError:
        await update.message.reply_text(
            "❌ مبلغ نامعتبر!\n"
            "لطفاً یک عدد معتبر وارد کنید.\n\n"
            "مثال: 500000"
        )

async def handle_collecting_names(update: Update, user_id: int, session: dict, text: str):
    if text.strip() == "پاک کردن همه":
        session['names'] = []
        await update.message.reply_text(
            "🗑️ همه اسامی پاک شدند!\n"
            "حالا می‌توانید اسامی جدید وارد کنید.",
            reply_markup=get_finish_list_keyboard()
        )
        return
    
    if text.strip().startswith("حذف "):
        name_to_remove = text.strip()[4:].strip()
        if name_to_remove in session['names']:
            session['names'].remove(name_to_remove)
            await update.message.reply_text(
                f"✅ نام \"{name_to_remove}\" از لیست حذف شد!\n"
                f"📊 تعداد باقی‌مانده: {len(session['names'])} اسم",
                reply_markup=get_finish_list_keyboard()
            )
        else:
            await update.message.reply_text(
                f"❌ نام \"{name_to_remove}\" در لیست یافت نشد!",
                reply_markup=get_finish_list_keyboard()
            )
        return

    new_names = [name.strip() for name in text.split('\n') if name.strip()]
    
    if new_names:
        session['names'].extend(new_names)
        
        recent_names = '\n'.join(f"• {name}" for name in new_names[-5:])
        
        await update.message.reply_text(
            f"✅ {len(new_names)} اسم اضافه شد\n"
            f"📊 مجموع: {len(session['names'])} اسم\n\n"
            f"آخرین اسامی اضافه شده:\n{recent_names}\n\n"
            "ادامه دهید، \"اتمام لیست\" یا \"ویرایش لیست\" را انتخاب کنید...",
            reply_markup=get_finish_list_keyboard()
        )
    else:
        await update.message.reply_text(
            "❌ اسم معتبری وارد نشد. لطفاً دوباره تلاش کنید.",
            reply_markup=get_finish_list_keyboard()
        )

async def handle_edit_list(update: Update, user_id: int, session: dict):
    if session['state'] == 'collecting_names' and session['names']:
        if len(session['names']) > 20:
            names_text = '\n'.join(f"{i+1}. {name}" for i, name in enumerate(session['names'][:20]))
            names_text += f"\n... و {len(session['names']) - 20} اسم دیگر"
        else:
            names_text = '\n'.join(f"{i+1}. {name}" for i, name in enumerate(session['names']))
        
        await update.message.reply_text(
            f"✏️ ویرایش لیست اسامی:\n\n"
            f"📋 لیست فعلی ({len(session['names'])} اسم):\n{names_text}\n\n"
            f"برای ویرایش:\n"
            f"• برای پاک کردن همه: \"پاک کردن همه\" بنویسید\n"
            f"• برای حذف اسم خاص: \"حذف نام_فرد\" بنویسید\n"
            f"• یا اسامی جدید اضافه کنید\n\n"
            f"👇 دستور خود را وارد کنید:",
            reply_markup=get_finish_list_keyboard()
        )
    else:
        await update.message.reply_text(
            "❌ لیستی برای ویرایش وجود ندارد!\n"
            "ابتدا اسامی را وارد کنید.",
            reply_markup=get_finish_list_keyboard()
        )

async def handle_finish_list(update: Update, user_id: int, session: dict):
    if session['state'] == 'collecting_names':
        if not session['names']:
            await update.message.reply_text(
                "❌ هیچ اسمی وارد نشده است!\n"
                "لطفاً ابتدا اسامی را وارد کنید.",
                reply_markup=get_finish_list_keyboard()
            )
            return

        session['state'] = 'getting_count'
        
        names_preview = session['names'][:10]
        preview_text = '\n'.join(f"{i+1}. {name}" for i, name in enumerate(names_preview))
        if len(session['names']) > 10:
            preview_text += f"\n... و {len(session['names']) - 10} اسم دیگر"
        
        await update.message.reply_text(
            f"✅ تعداد {len(session['names'])} اسم دریافت شد!\n\n"
            f"📊 اسامی دریافت شده:\n{preview_text}\n\n"
            f"🔢 تعداد برندگان را مشخص کنید:\n"
            f"(عدد بین 1 تا {len(session['names'])})",
            reply_markup=get_back_keyboard()
        )
    else:
        await update.message.reply_text(
            "❌ ابتدا روی \"اجرای قرعه کشی\" کلیک کنید.",
            reply_markup=get_admin_keyboard(user_id)
        )

async def handle_getting_count(update: Update, user_id: int, session: dict, text: str):
    try:
        count = int(text)
    except ValueError:
        await update.message.reply_text(
            f"❌ عدد نامعتبر!\n"
            f"لطفاً عددی بین 1 تا {len(session['names'])} وارد کنید.",
            reply_markup=get_back_keyboard()
        )
        return

    if count < 1 or count > len(session['names']):
        await update.message.reply_text(
            f"❌ عدد نامعتبر!\n"
            f"لطفاً عددی بین 1 تا {len(session['names'])} وارد کنید.",
            reply_markup=get_back_keyboard()
        )
        return

    session['count'] = count
    session['state'] = 'getting_prize_per_person'

    await update.message.reply_text(
        f"🎯 آماده تنظیم جایزه!\n\n"
        f"📋 تعداد کل اسامی: {len(session['names'])}\n"
        f"🎲 تعداد برندگان: {count}\n"
        f"💰 مبلغ کل: {format_number(session['total_prize'])} تومان\n\n"
        f"💵 حالا مبلغ جایزه هر نفر را وارد کنید:\n"
        f"(مثال: {format_number(session['total_prize'] // count)} تومان)\n\n"
        f"👇 مبلغ جایزه هر نفر:",
        reply_markup=get_back_keyboard()
    )

async def handle_prize_per_person(update: Update, user_id: int, session: dict, text: str):
    try:
        prize_per_person = int(text.strip())
        if prize_per_person <= 0:
            raise ValueError()
            
        session['prize_per_person'] = prize_per_person
        session['state'] = 'ready_to_draw'
        
        total_distributed = prize_per_person * session['count']
        
        await update.message.reply_text(
            f"🎯 همه چیز آماده قرعه‌کشی!\n\n"
            f"📋 خلاصه اطلاعات:\n"
            f"• نام: {session['lottery_name']}\n"
            f"• چالش‌ها: {', '.join(session['selected_challenges'])}\n"
            f"• گرداننده‌ها: {', '.join(session['selected_hosts'])}\n"
            f"• مبلغ کل اسپانسری: {format_number(session['total_prize'])} تومان\n"
            f"• تعداد شرکت‌کنندگان: {len(session['names'])} نفر\n"
            f"• تعداد برندگان: {session['count']} نفر\n"
            f"• جایزه هر نفر: {format_number(prize_per_person)} تومان\n"
            f"• مجموع توزیع شده: {format_number(total_distributed)} تومان\n\n"
            "برای اجرای قرعه‌کشی روی دکمه زیر کلیک کنید:",
            reply_markup=get_ready_keyboard()
        )
        
    except ValueError:
        await update.message.reply_text(
            "❌ مبلغ نامعتبر!\n"
            "لطفاً یک عدد معتبر وارد کنید.",
            reply_markup=get_back_keyboard()
        )

async def execute_lottery(update: Update, user_id: int, session: dict):
    shuffled_names = session['names'].copy()
    random.shuffle(shuffled_names)
    winners = shuffled_names[:session['count']]
    
    jalali_date = get_jalali_date()
    
    lottery_data = {
        'name': session['lottery_name'],
        'all_names': session['names'].copy(),
        'winners': winners.copy(),
        'date': jalali_date,
        'total_count': len(session['names']),
        'selected_count': session['count'],
        'total_prize': session['total_prize'],
        'prize_per_person': session['prize_per_person'],
        'admin_id': user_id,
        'admin_name': update.effective_user.full_name,
        'challenges': session['selected_challenges'].copy(),
        'hosts': session['selected_hosts'].copy()
    }
    
    if user_id not in lottery_history:
        lottery_history[user_id] = []
    lottery_history[user_id].append(lottery_data)
    save_lottery_history()
    
    winners_text = '\n'.join(f"{i+1}. {name}" for i, name in enumerate(winners))
    
    result_message = (
        f"🎉 نتایج قرعه‌کشی: \"{session['lottery_name']}\"\n\n"
        f"🎯 چالش‌ها: {', '.join(session['selected_challenges'])}\n"
        f"👥 گرداننده‌ها: {', '.join(session['selected_hosts'])}\n"
        f"💰 مبلغ کل اسپانسری: {format_number(session['total_prize'])} تومان\n\n"
        f"🏆 اسامی اعلام شده برندگان خوش‌شانس مبلغ {format_number(session['prize_per_person'])} تومان شده‌اند:\n\n"
        f"{winners_text}\n\n"
        f"📊 از مجموع {len(session['names'])} شرکت‌کننده\n"
        f"⏰ زمان قرعه‌کشی: {jalali_date}\n\n"
        f"📢 تمامی کاربران از اعلام قرعه‌کشی موظف هستند به مدت 12 ساعت به مالک محترم گپ از نام قرعه‌کشی و مبلغ جایزه برای دریافت اطلاع دهند.\n\n"
        f"👤 مدیریت: {config['manager_name']} {config['manager_username']}\n\n"
        f"💾 این قرعه‌کشی در تاریخچه ذخیره شد."
    )

    await update.message.reply_text(result_message, reply_markup=get_admin_keyboard(user_id))

    # ریست جلسه
    session['state'] = 'main'
    session['names'] = []
    session['count'] = 0
    session['lottery_name'] = ''
    session['total_prize'] = 0
    session['prize_per_person'] = 0
    session['selected_hosts'] = []
    session['selected_challenges'] = []

async def show_lottery_details(update: Update, user_id: int, lottery_data: dict):
    winners_text = '\n'.join(f"{i+1}. {name}" for i, name in enumerate(lottery_data['winners']))
    
    admin_info = f"👤 ادمین ایجادکننده: {lottery_data.get('admin_name', 'نامشخص')}"
    
    if is_admin(user_id):
        if len(lottery_data['all_names']) > 50:
            all_names_text = '\n'.join(
                f"{i+1}. {name}" for i, name in enumerate(lottery_data['all_names'][:50])
            )
            all_names_text += f"\n... و {len(lottery_data['all_names']) - 50} اسم دیگر"
        else:
            all_names_text = '\n'.join(
                f"{i+1}. {name}" for i, name in enumerate(lottery_data['all_names'])
            )

        history_message = (
            f"📋 جزئیات قرعه‌کشی: \"{lottery_data['name']}\"\n\n"
            f"📅 تاریخ: {lottery_data['date']}\n"
            f"🎯 چالش‌ها: {', '.join(lottery_data.get('challenges', []))}\n"
            f"👥 گرداننده‌ها: {', '.join(lottery_data.get('hosts', []))}\n"
            f"💰 مبلغ کل اسپانسری: {format_number(lottery_data.get('total_prize', 0))} تومان\n"
            f"👥 تعداد کل شرکت‌کنندگان: {lottery_data['total_count']}\n"
            f"🏆 تعداد برندگان: {lottery_data['selected_count']}\n"
            f"💵 جایزه هر نفر: {format_number(lottery_data.get('prize_per_person', 0))} تومان\n"
            f"{admin_info}\n\n"
            f"🏆 اسامی اعلام شده برندگان خوش‌شانس مبلغ {format_number(lottery_data.get('prize_per_person', 0))} تومان شده‌اند:\n{winners_text}\n\n"
            f"📢 تمامی کاربران از اعلام قرعه‌کشی موظف هستند به مدت 12 ساعت به مالک محترم گپ از نام قرعه‌کشی و مبلغ جایزه برای دریافت اطلاع دهند.\n\n"
            f"👤 مدیریت: {config['manager_name']} {config['manager_username']}\n\n"
            f"👥 تمام شرکت‌کنندگان:\n{all_names_text}"
        )
    else:
        history_message = (
            f"📋 نتایج قرعه‌کشی: \"{lottery_data['name']}\"\n\n"
            f"📅 تاریخ: {lottery_data['date']}\n"
            f"🎯 چالش‌ها: {', '.join(lottery_data.get('challenges', []))}\n"
            f"👥 گرداننده‌ها: {', '.join(lottery_data.get('hosts', []))}\n"
            f"💰 مبلغ کل اسپانسری: {format_number(lottery_data.get('total_prize', 0))} تومان\n"
            f"👥 تعداد کل شرکت‌کنندگان: {lottery_data['total_count']}\n"
            f"🏆 تعداد برندگان: {lottery_data['selected_count']}\n\n"
            f"🏆 اسامی اعلام شده برندگان خوش‌شانس مبلغ {format_number(lottery_data.get('prize_per_person', 0))} تومان شده‌اند:\n{winners_text}\n\n"
            f"📢 تمامی کاربران از اعلام قرعه‌کشی موظف هستند به مدت 12 ساعت به مالک محترم گپ از نام قرعه‌کشی و مبلغ جایزه برای دریافت اطلاع دهند.\n\n"
            f"👤 مدیریت: {config['manager_name']} {config['manager_username']}\n\n"
            f"ℹ️ برای مشاهده لیست کامل شرکت‌کنندگان با ادمین تماس بگیرید."
        )

    if is_admin(user_id):
        keyboard = get_admin_keyboard(user_id)
    else:
        keyboard = get_user_keyboard()
    
    await update.message.reply_text(history_message, reply_markup=keyboard)

async def handle_view_history(update: Update, user_id: int):
    total_lotteries = 0
    for admin_id in lottery_history:
        total_lotteries += len(lottery_history[admin_id])
    
    if total_lotteries == 0:
        if is_admin(user_id):
            text = "📋 هیچ قرعه‌کشی قبلی یافت نشد!\nابتدا یک قرعه‌کشی انجام دهید."
            keyboard = get_admin_keyboard(user_id)
        else:
            text = "📋 هیچ قرعه‌کشی قبلی یافت نشد!"
            keyboard = get_user_keyboard()
    else:
        text = f"📋 قرعه‌کشی‌های موجود:\n\n" \
               f"🗂️ تعداد کل: {total_lotteries} قرعه‌کشی\n\n" \
               "برای مشاهده جزئیات هر قرعه‌کشی، روی نام آن کلیک کنید:"
        keyboard = get_history_keyboard()
    
    await update.message.reply_text(text, reply_markup=keyboard)

async def handle_back_to_main(update: Update, user_id: int, session: dict):
    session['state'] = 'main'
    session['names'] = []
    session['count'] = 0
    session['lottery_name'] = ''
    session['total_prize'] = 0
    session['prize_per_person'] = 0
    session['temp_user_id'] = None
    session['selected_hosts'] = []
    session['selected_challenges'] = []
    
    if is_admin(user_id):
        text = "🏠 به منوی اصلی بازگشتید"
        keyboard = get_admin_keyboard(user_id)
    else:
        text = "🏠 به منوی اصلی بازگشتید"
        keyboard = get_user_keyboard()
    
    await update.message.reply_text(text, reply_markup=keyboard)

async def handle_lottery_selection(update: Update, user_id: int, text: str):
    lottery_name = text.replace("📋 ", "").strip()
    
    selected_lottery = None
    for admin_id in lottery_history:
        for lottery in lottery_history[admin_id]:
            if lottery.get('name', '') == lottery_name:
                selected_lottery = lottery
                break
        if selected_lottery:
            break
    
    if selected_lottery:
        await show_lottery_details(update, user_id, selected_lottery)
    else:
        if is_admin(user_id):
            keyboard = get_admin_keyboard(user_id)
        else:
            keyboard = get_user_keyboard()
        
        await update.message.reply_text(
            "❓ دستور نامعتبر!\n"
            "لطفاً از دکمه‌های موجود استفاده کنید.",
            reply_markup=keyboard
        )

# =============== تابع مدیریت خطا =============== #
async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    error = context.error
    print(f"خطای سیستم: {error}")
    
    if update.effective_message:
        await update.effective_message.reply_text(
            "⚠️ خطایی در پردازش درخواست شما رخ داده است. لطفاً دوباره تلاش کنید.",
            reply_markup=get_back_keyboard()
        )

# =============== تابع اصلی =============== #
def main():
    if len(BOT_TOKEN) != 46 or ':' not in BOT_TOKEN:
        print("❌ توکن ربات نامعتبر است! لطفاً توکن صحیح را وارد کنید.")
        return
    
    application = Application.builder().token(BOT_TOKEN).build()
    
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("myid", get_user_id_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    application.add_error_handler(error_handler)
    
    print("🤖 ربات قرعه‌کشی با سیستم مدیریت معاونین آماده اجرا است!")
    print(f"👑 مدیر اصلی: {config['manager_name']} ({config['manager_username']})")
    print(f"🔢 تعداد معاونین: {len(manager_list)}")
    print(f"🔢 تعداد ادمین‌ها: {len(admin_list)}")
    print(f"📊 تعداد قرعه‌کشی‌های ذخیره شده: {sum(len(v) for v in lottery_history.values())}")
    print(f"👥 تعداد گرداننده‌ها: {len(hosts_list)}")
    print(f"🎯 تعداد چالش‌ها: {len(challenges_list)}")
    
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
