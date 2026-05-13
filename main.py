import os
import subprocess
import telebot
from flask import Flask
from threading import Thread

# --- ⚙️ CONFIG ---
# TOKEN ကို Render ရဲ့ Environment Variables ထဲမှာ ထည့်မှာဖြစ်လို့ ဒီမှာ os.getenv သုံးထားပါတယ်
TOKEN = os.getenv('BOT_TOKEN', '8960855504:AAGhONIle14nXLcjhumvQCYy23Y7i7PrVFc')
ADMIN_IDS = [8338131451] 
bot = telebot.TeleBot(TOKEN)

app = Flask('')

@app.route('/')
def home():
    return "TITAN HOSTING IS ONLINE"

def run_server():
    # Render က ပေးတဲ့ PORT ကို သုံးဖို့အတွက် ဖြစ်ပါတယ်
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port)

def keep_alive():
    t = Thread(target=run_server)
    t.daemon = True
    t.start()

active_bots = {}

# --- 📥 FILE HOSTING LOGIC ---
@bot.message_handler(content_types=['document'])
def handle_document(message):
    user_id = message.from_user.id
    file_name = message.document.file_name
    
    if not (file_name.endswith('.py') or file_name.endswith('.js')):
        bot.reply_to(message, "❌ .py သို့မဟုတ် .js ဖိုင်ပဲ လက်ခံပါတယ်။")
        return

    bot.reply_to(message, f"🚀 <b>{file_name}</b> ကို Deploy လုပ်နေပါတယ်။", parse_mode='HTML')

    file_info = bot.get_file(message.document.file_id)
    downloaded_file = bot.download_file(file_info.file_path)
    
    local_file_name = f"{user_id}_{file_name}"
    with open(local_file_name, 'wb') as new_file:
        new_file.write(downloaded_file)

    if local_file_name in active_bots:
        active_bots[local_file_name].terminate()
        del active_bots[local_file_name]

    try:
        # လိုအပ်တဲ့ libraries တွေကို auto သွင်းပေးမယ်
        if file_name.endswith('.py'):
            subprocess.run(['pip', 'install', 'requests', 'pyTelegramBotAPI', 'beautifulsoup4'])

        cmd = 'node' if file_name.endswith('.js') else 'python'
        
        log_file_path = f"{local_file_name}.log"
        with open(log_file_path, "w") as log_f:
            process = subprocess.Popen([cmd, local_file_name], stdout=log_f, stderr=log_f)
            active_bots[local_file_name] = process
            
        bot.reply_to(message, f"✅ <b>{file_name}</b> အောင်မြင်စွာ Online ရောက်သွားပါပြီ။\nစာမလာရင် /check_log ရိုက်ကြည့်ပါ။", parse_mode='HTML')
    except Exception as e:
        bot.reply_to(message, f"❌ Error: {str(e)}")

@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.from_user.id
    msg = "👑 <b>TITAN ADMIN</b>" if user_id in ADMIN_IDS else "🛠 <b>TITAN PUBLIC HOSTING</b>"
    bot.send_message(message.chat.id, msg, parse_mode='HTML')

@bot.message_handler(commands=['check_log'])
def check_log(message):
    user_id = message.from_user.id
    log_files = [f for f in os.listdir('.') if f.startswith(str(user_id)) and f.endswith('.log')]
    
    if log_files:
        with open(log_files[-1], 'r') as f:
            content = f.read()[-1000:]
            safe_content = content.replace('<', '&lt;').replace('>', '&gt;')
            bot.reply_to(message, f"📋 <b>Bot Logs:</b>\n<pre>{safe_content}</pre>", parse_mode='HTML')
    else:
        bot.reply_to(message, "❌ Log မရှိသေးပါ။")

if __name__ == "__main__":
    keep_alive()
    bot.infinity_polling()
                     
