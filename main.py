import telebot
from telebot import types
import edge_tts
import asyncio
import os
import random
import requests
import google.generativeai as genai
from flask import Flask
from threading import Thread

# --- ТАНЗИМОТ ---
TOKEN = '8220221733:AAGnz5WWdN22azof8s0Yy9aywv7KVl3_DbM'
GEMINI_KEY = 'AIzaSyBMtb30V4UkMw_XbDyytHdthDGic7AWP_8' 
bot = telebot.TeleBot(TOKEN)
app = Flask('')

# Танзими AI
genai.configure(api_key=GEMINI_KEY)
model = genai.GenerativeModel('gemini-pro')

@app.route('/')
def home(): return "Global Super AI Bot is Online 🌍"

def run_web(): app.run(host='0.0.0.0', port=8080)

user_lang = {}

# --- МЕНЮҲОИ VIP ---
def get_main_menu(chat_id):
    lang = user_lang.get(chat_id, 'tj')
    m = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    # Тугмаҳо барои ҳамаи 70+ функсия дар категорияҳо
    m.add("🧠 Пурсиш аз AI", "🎙 Овозсози AI")
    m.add("🛠 Асбобҳо (Tools)", "🍏 Саломатӣ (Health)")
    m.add("💰 Молия ва Крипто", "🎮 Дилхушӣ (Fun)")
    m.add("🌐 Забон / Language", "📢 Реклама")
    return m

@bot.message_handler(commands=['start'])
def start(m):
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("🇹🇯 Тоҷикӣ", callback_data='L_tj'),
        types.InlineKeyboardButton("🇷🇺 Русский", callback_data='L_ru'),
        types.InlineKeyboardButton("🇺🇸 English", callback_data='L_en'),
        types.InlineKeyboardButton("🇺🇿 O'zbek", callback_data='L_uz'),
        types.InlineKeyboardButton("🇰🇬 Кыргызча", callback_data='L_kg')
    )
    bot.send_message(m.chat.id, "💎 **WELCOME TO THE EMPIRE.**\nChoose your language:", parse_mode="Markdown", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith('L_'))
def set_lang(call):
    lang = call.data.split('_')[1]
    user_lang[call.message.chat.id] = lang
    bot.delete_message(call.message.chat.id, call.message.message_id)
    bot.send_message(call.message.chat.id, "✅ Иҷро шуд! Менюро интихоб кунед:", reply_markup=get_main_menu(call.message.chat.id))

# --- ФУНКСИЯҲОИ АСОСӢ ---

@bot.message_handler(func=lambda m: m.text == "🧠 Пурсиш аз AI")
def ai_chat(m):
    msg = bot.send_message(m.chat.id, "🤖 Саволи худро нависед (Gemini AI):")
    bot.register_next_step_handler(msg, process_ai)

def process_ai(m):
    bot.send_chat_action(m.chat.id, 'typing')
    try:
        response = model.generate_content(m.text)
        bot.reply_to(m, f"🧠 **AI:**\n{response.text}", parse_mode="Markdown")
    except:
        bot.send_message(m.chat.id, "❌ Хатогӣ дар AI.")

@bot.message_handler(func=lambda m: m.text == "💰 Молия ва Крипто")
def finance(m):
    km = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=3)
    km.add("₿ BTC", "📉 Crypto News", "💵 Курси TJS", "🏦 Бонкҳо", "⬅️ Ба ақиб")
    bot.send_message(m.chat.id, "💰 Маълумоти молиявӣ:", reply_markup=km)

@bot.message_handler(func=lambda m: m.text == "₿ BTC")
def btc_p(m):
    r = requests.get("https://api.binance.com/api/v3/ticker/price?symbol=BTCUSDT").json()
    bot.send_message(m.chat.id, f"🚀 Bitcoin: **${round(float(r['price']), 2)}**", parse_mode="Markdown")

# --- СИСТЕМАИ ОВОЗ ---
async def speak(text, lang, file):
    voices = {'tj': 'tg-TJ-SalomatNeural', 'ru': 'ru-RU-SvetlanaNeural', 'en': 'en-US-AriaNeural'}
    v = voices.get(lang, 'tg-TJ-SalomatNeural')
    await edge_tts.Communicate(text, v).save(file)

@bot.message_handler(func=lambda m: True)
def handle_all(m):
    if m.text in ["⬅️ Ба ақиб", "🌐 Забон / Language"]:
        start(m)
        return
    if m.text == "📢 Реклама":
        bot.send_message(m.chat.id, "👨‍💻 Созанда: @Bot_creator_tj")
        return
    
    # Текст фиристад, ба овоз табдил медиҳем
    lang = user_lang.get(m.chat.id, 'tj')
    path = f"{m.chat.id}.mp3"
    bot.send_chat_action(m.chat.id, 'record_audio')
    try:
        asyncio.run(speak(m.text, lang, path))
        with open(path, 'rb') as v: bot.send_voice(m.chat.id, v)
        os.remove(path)
    except: pass

if __name__ == "__main__":
    Thread(target=run_web).start()
    bot.infinity_polling()
