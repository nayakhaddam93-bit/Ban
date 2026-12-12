import telebot
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import os

BOT_TOKEN = "9054862360:AAGn2hcvM_clgR0szvVGuYZqrU1lj1rc-SE"
bot = telebot.TeleBot(BOT_TOKEN)

# خادم ويب بسيط لكي لا يوقف Render البوت (Health Check)
class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is running")

def run_health_server():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), HealthHandler)
    server.serve_forever()

# 1. طرد أي عضو جديد ينضم للمجموعة وإلغاء حظره فوراً ليبقى قادراً على التعليق
@bot.message_handler(content_types=['new_chat_members'])
def kick_new_member(message):
    chat_id = message.chat.id
    
    # حذف رسالة النظام "انضم فلان إلى المجموعة"
    try:
        bot.delete_message(chat_id, message.message_id)
    except Exception:
        pass

    bot_id = bot.get_me().id
    for member in message.new_chat_members:
        if member.id == bot_id:
            continue
        try:
            bot.ban_chat_member(chat_id, member.id)
            bot.unban_chat_member(chat_id, member.id, only_if_banned=True)
        except Exception as e:
            print(f"Error kicking {member.id}: {e}")

# 2. حذف رسالة النظام "قام البوت بطرد فلان"
@bot.message_handler(content_types=['left_chat_member'])
def clean_left_message(message):
    try:
        bot.delete_message(message.chat.id, message.message_id)
    except Exception:
        pass

if __name__ == "__main__":
    threading.Thread(target=run_health_server, daemon=True).start()
    print("Bot is running...")
    bot.infinity_polling(allowed_updates=["message"])
