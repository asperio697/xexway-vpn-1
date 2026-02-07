import telebot
import sqlite3
import threading
import os
from flask import Flask, request, jsonify

# ======================
# НАСТРОЙКИ
# ======================
BOT_TOKEN = "8232353403:AAFJiq6cX-zWgDICtk3Wf4IJY_LIrqf43Z8"
DB_NAME = "vpn_bot.db"
ADMIN_PASSWORD = "2231231"

# ======================
# БАЗА ДАННЫХ
# ======================
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            expire_date TEXT
        )
    """)
    conn.commit()
    conn.close()

def user_exists(user_id):
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM users WHERE user_id = ?", (user_id,))
        result = cursor.fetchone()
        conn.close()
        return result is not None
    except: return False

def get_all_users():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT user_id, expire_date FROM users")
    users = cursor.fetchall()
    conn.close()
    return users

def update_user_date(user_id, new_date):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET expire_date = ? WHERE user_id = ?", (new_date, user_id))
    conn.commit()
    conn.close()

# ======================
# ТЕЛЕГРАМ БОТ
# ======================
bot = telebot.TeleBot(BOT_TOKEN)

@bot.message_handler(commands=["start"])
def start(message):
    uid = message.from_user.id
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT OR IGNORE INTO users (user_id, expire_date) VALUES (?, ?)", 
                   (uid, "Нет активной подписки"))
    conn.commit()
    conn.close()
    bot.reply_to(message, f"✅ Ты в базе!\n\nТвой ID для входа:\n`{uid}`", parse_mode="Markdown")

def run_bot():
    bot.infinity_polling()

# ======================
# САЙТ (FLASK)
# ======================
app = Flask(__name__)

@app.route("/check_id", methods=["POST"])
def check_id_endpoint():
    data = request.json
    user_id = data.get("user_id")
    if user_id and user_exists(user_id):
        return jsonify({"success": True})
    return jsonify({"success": False})

@app.route("/")
def index():
    return """
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>XexWayVpn — Premium Access</title>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.2/gsap.min.js"></script>
    <style>
        :root { --bg-color: #020202; --card-bg: rgba(15, 15, 15, 0.8); --accent: #007AFF; --text-main: #ffffff; --text-dim: #86868b; --border: rgba(255, 255, 255, 0.1); }
        * { user-select: none; box-sizing: border-box; outline: none; }
        body, html { margin: 0; padding: 0; height: 100%; font-family: -apple-system, sans-serif; background: var(--bg-color); color: var(--text-main); display: flex; justify-content: center; align-items: center; overflow: hidden; }
        .orb { position: absolute; border-radius: 50%; filter: blur(100px); z-index: -1; opacity: 0.15; animation: move 20s infinite alternate; }
        .orb-1 { width: 400px; height: 400px; background: var(--accent); top: -10%; left: -5%; }
        @keyframes move { from { transform: translate(0, 0); } to { transform: translate(40px, 30px); } }
        #notification { position: fixed; top: -100px; left: 50%; transform: translateX(-50%); width: 90%; max-width: 350px; background: rgba(28, 28, 30, 0.9); backdrop-filter: blur(25px); border: 1px solid var(--border); padding: 12px; border-radius: 20px; z-index: 2000; display: flex; align-items: center; gap: 12px; }
        .container { width: 100%; max-width: 420px; padding: 20px; opacity: 0; transform: scale(0.98); }
        .logo-text { font-size: 42px; font-weight: 800; text-align: center; margin-bottom: 30px; background: linear-gradient(180deg, #fff 0%, #888 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
        .glass-card { background: var(--card-bg); backdrop-filter: blur(40px); border-radius: 35px; padding: 35px 25px; border: 1px solid var(--border); min-height: 420px; display: flex; flex-direction: column; }
        .btn { width: 100%; padding: 20px; border: none; border-radius: 22px; background: var(--accent); color: #fff; font-size: 17px; font-weight: 700; cursor: pointer; transition: 0.3s; text-decoration: none; display: flex; justify-content: center; }
        input { width: 100%; padding: 20px; border-radius: 20px; border: 1px solid var(--border); background: rgba(255,255,255,0.06); color: #fff; text-align: center; margin-bottom: 15px; }
        .section { display: none; opacity: 0; flex-direction: column; align-items: center; flex-grow: 1; }
        .active-section { display: flex; opacity: 1; }
        .slide-text { font-size: 18px; text-align: center; line-height: 1.4; margin-bottom: 20px; flex-grow: 1; display: flex; align-items: center; }
        .tariff-card { width: 100%; background: rgba(255,255,255,0.03); border: 1px solid var(--border); padding: 20px; border-radius: 24px; margin-bottom: 12px; display: flex; justify-content: space-between; cursor: pointer; }
        #welcome-overlay { position: fixed; inset: 0; background: #000; z-index: 1000; display: flex; justify-content: center; align-items: center; }
        .char { display: inline-block; opacity: 0; font-size: 32px; font-weight: 700; filter: blur(5px); }
    </style>
</head>
<body>
    <div id="notification"><div style="background:var(--accent);width:30px;height:30px;border-radius:7px;"></div><div id="notif-text"></div></div>
    <div id="welcome-overlay"><div id="welcome-text"></div></div>
    <div class="orb orb-1"></div>
    <div class="container" id="main-container">
        <div class="logo-text">XexWay</div>
        <div class="glass-card">
            <div id="login-section" class="section active-section">
                <p style="color:var(--text-dim); margin-bottom: 20px;">Введите ваш ID из бота</p>
                <input type="text" id="user-id-input" placeholder="ID">
                <a href="https://t.me/XexWay_bot" target="_blank" style="color:var(--text-dim); font-size: 12px; margin-bottom: 20px; text-decoration:none;">Нет ID? Получить в боте</a>
                <button class="btn" onclick="checkID()">Войти</button>
            </div>
            <div id="nick-section" class="section">
                <p style="color:var(--text-dim); margin-bottom: 20px;">Придумайте никнейм (EN)</p>
                <input type="text" id="nick-input" placeholder="Nickname">
                <button class="btn" onclick="saveNick()">Далее</button>
            </div>
            <div id="slide-section" class="section">
                <div id="slide-content" class="slide-text"></div>
                <button class="btn" onclick="nextSlide()">Далее</button>
            </div>
            <div id="tariff-section" class="section">
                <p id="hello-user" style="margin-bottom: 20px; font-weight: bold;"></p>
                <div class="tariff-card" onclick="selectTariff('85')"><span>Standard (1 мес)</span><b>85₽</b></div>
                <div class="tariff-card" onclick="selectTariff('430')"><span>Premium (6 мес)</span><b>430₽</b></div>
            </div>
            <div id="pay-section" class="section">
                <h2 id="final-price" style="font-size: 48px; margin: 20px 0;"></h2>
                <a class="btn" href="https://t.me/XexWay_bot" target="_blank">Оплатить в боте</a>
                <p onclick="location.reload()" style="margin-top:20px; cursor:pointer; color:var(--text-dim)">← Назад</p>
            </div>
        </div>
    </div>
    <script>
        const slides = [
            "Этот VPN сделали два зумера, работая по 10 часов каждый день, чтобы у тебя всё летало.",
            "Название XexWay пришло нам в голову от балды, но звучит же круто?",
            "Мы сделали лучший сервис для Инсты и ТикТока. Никаких лагов!"
        ];
        let curSlide = 0;
        window.onload = () => {
            const wrapper = document.getElementById('welcome-text');
            "Привет, это XexWay".split('').forEach(c => { const s = document.createElement('span'); s.textContent = c; s.className = 'char'; wrapper.appendChild(s); });
            const tl = gsap.timeline();
            tl.to(".char", { opacity: 1, filter: "blur(0px)", stagger: 0.05, duration: 0.6 })
              .to("#welcome-overlay", { opacity: 0, duration: 0.8, delay: 0.5, onComplete: () => document.getElementById('welcome-overlay').style.display='none' })
              .to("#main-container", { opacity: 1, scale: 1, duration: 0.6 });
        };
        function showNotif(m) { document.getElementById('notif-text').innerText = m; gsap.to("#notification", { top: 20 }); setTimeout(() => gsap.to("#notification", { top: -100 }), 3000); }
        function sw(id) { document.querySelector('.active-section').classList.remove('active-section'); const n = document.getElementById(id); n.style.display = 'flex'; setTimeout(() => n.classList.add('active-section'), 10); }
        async function checkID() {
            const v = document.getElementById('user-id-input').value;
            const r = await fetch('/check_id', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({user_id: v}) });
            const d = await r.json();
            if(d.success) sw('nick-section'); else showNotif("ID не найден!");
        }
        function saveNick() {
            const n = document.getElementById('nick-input').value;
            if(!/^[a-zA-Z0-9]+$/.test(n)) return showNotif("Только англ. буквы!");
            document.getElementById('hello-user').innerText = "Йоу, " + n + "!";
            document.getElementById('slide-content').innerText = slides[0];
            sw('slide-section');
        }
        function nextSlide() {
            curSlide++;
            if(curSlide < slides.length) { document.getElementById('slide-content').innerText = slides[curSlide]; }
            else sw('tariff-section');
        }
        function selectTariff(p) { document.getElementById('final-price').innerText = p + " ₽"; sw('pay-section'); }
    </script>
</body>
</html>
    """

@app.route("/admin_panel", methods=["GET", "POST"])
def admin_panel():
    if request.args.get("pass") != ADMIN_PASSWORD:
        return "<h1>Доступ запрещен</h1>", 403
    if request.method == "POST":
        update_user_date(request.form.get("user_id"), request.form.get("expire_date"))
    users = get_all_users()
    rows = "".join([f"<tr><td>{u[0]}</td><td>{u[1]}</td><td><form method='POST'><input type='hidden' name='user_id' value='{u[0]}'><input name='expire_date' placeholder='Дата'><button>ОК</button></form></td></tr>" for u in users])
    return f"<h2>Админка XexWay</h2><table border='1'><tr><th>ID</th><th>Подписка</th><th>Изменить</th></tr>{rows}</table>"

if __name__ == "__main__":
    init_db()
    threading.Thread(target=run_bot, daemon=True).start()
    # 0.0.0.0 нужен для того, чтобы сайт работал в интернете
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)