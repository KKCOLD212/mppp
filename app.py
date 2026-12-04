from flask import Flask, render_template_string, request, redirect, url_for
import json
import os
from datetime import datetime

app = Flask(__name__)
DATA_FILE = "data.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"orders": [], "reviews": []}

def save_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

# --- ГЛАВНАЯ СТРАНИЦА (ДЛЯ КЛИЕНТОВ) ---
HTML_MAIN = """
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <title>МПП - Услуги</title>
    <style>
        body { background-color: #0f1319; color: #fff; font-family: Arial, sans-serif; margin: 0; padding: 20px; }
        h1, h2 { color: #00ffcc; text-align: center; }
        .container { max-width: 800px; margin: 0 auto; }
        .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 30px; }
        .card { background: #1a202c; padding: 20px; border-radius: 10px; border: 1px solid #2d3748; cursor: pointer; transition: 0.3s; text-align: center; }
        .card:hover { border-color: #00ffcc; box-shadow: 0 0 10px rgba(0, 255, 204, 0.5); }
        .card h3 { margin: 0; color: #00ffcc; }
        .info-box { background: #1a202c; padding: 20px; border-radius: 10px; margin-bottom: 30px; border-left: 4px solid #b000ff; }
        .form-group { margin-bottom: 15px; }
        input, textarea { width: 100%; padding: 10px; background: #2d3748; border: 1px solid #4a5568; color: white; border-radius: 5px; box-sizing: border-box; }
        button { background: #00ffcc; color: #000; border: none; padding: 10px 20px; font-weight: bold; border-radius: 5px; cursor: pointer; width: 100%; }
        button:hover { background: #00ccaa; }
        .review { background: #1a202c; padding: 15px; border-radius: 5px; margin-bottom: 10px; border: 1px solid #2d3748; }
        .review .date { font-size: 12px; color: #a0aec0; float: right; }
        .hidden { display: none; }
        .admin-link { text-align: right; margin-bottom: 10px; }
        .admin-link a { color: #a0aec0; text-decoration: none; font-size: 14px; }
        .admin-link a:hover { color: #00ffcc; }
    </style>
</head>
<body>
    <div class="container">
        <div class="admin-link"><a href="/admin">👤 Панель администратора</a></div>
        
<div style="text-align: center; margin-bottom: 20px;">
            <img src="/logo.png" alt="МПП Логотип" style="max-width: 100%; width: 400px; border-radius: 15px; box-shadow: 0 0 20px rgba(0, 255, 204, 0.3);">
        </div>
        <h1>МПП</h1>
        <p style="text-align: center; color: #a0aec0; font-size: 18px;">Молодое Продвижение Программистов<br><b>Будущее за нами</b></p>
        <h2>Наши услуги</h2>
        <div class="grid">
            <div class="card" onclick="selectTariff('Сайт для компаний')"><h3>Сайт для компаний🖥️</h3></div>
            <div class="card" onclick="selectTariff('Сайт для самозанятого')"><h3>Сайт для самозанятого💵</h3></div>
            <div class="card" onclick="selectTariff('Реклама А4')"><h3>Реклама в виде бумаги А4📋</h3></div>
            <div class="card" onclick="selectTariff('Другое')"><h3>Другое</h3></div>
        </div>

        <div id="form-section" class="hidden">
            <h2 id="form-title">Опишите подробно</h2>
            <form method="POST" action="/order">
                <input type="hidden" name="tariff" id="tariff-input">
                <div class="form-group"><label>Ваше имя:</label><input type="text" name="name" required></div>
                <div class="form-group"><label>Ваш номер телефона:</label><input type="text" name="phone" required placeholder="+7..."></div>
                <div class="form-group"><label>Что бы вы хотели?</label><textarea name="text" rows="4" required></textarea></div>
                <button type="submit">Отправить заявку</button>
            </form>
        </div>

        <div class="info-box">
            <h2>Информация</h2>
            <p><b>1. РАЗРАБОТЧИКИ</b> работают пока что над этим два пацана и по этому если вы хотите работать с нами напишите в разделе «Другое»</p>
            <p><b>2. КАК ЭТО РАБОТАЕТ?</b> Делается это все через Python так как это удобно и довольно популярно в наше время</p>
            <p><b>3. КАК ОПЛАЧИВАТЬ?</b> Все довольно легко можно наличными и можно переводить деньги на телефон обязательно предоплата для того чтобы нас никто не обманул извините но это в целях безопасности с временем мы над этим подумаем.</p>
            <p><b>4. А ЕСЛИ МНЕ НЕ ПОНРАВИТСЯ?</b> Очень слабо верится ведь дается сразу 3 образца и даже если вам не понравится все 3 мы переделаем.</p>
            <p><b>5. А ЗАЧЕМ ВЫ ЭТО ДЕЛАЕТЕ?</b> Одна из причин является тем что не хочется просить у родителей денег и чтобы они нами гордились.</p>
        </div>

        <h2>Отзывы клиентов</h2>
        <div style="margin-bottom: 20px;">
            {% for r in reviews %}
            <div class="review">
                <b>{{ r.name }}</b> <span class="date">{{ r.date }}</span>
                <p style="margin-top: 5px;">{{ r.text }}</p>
            </div>
            {% else %}
            <p style="color: #a0aec0;">Пока нет отзывов. Будьте первым!</p>
            {% endfor %}
        </div>

        <form method="POST" action="/review" style="margin-bottom: 50px;">
            <h3>Оставить отзыв</h3>
            <div class="form-group"><input type="text" name="name" placeholder="Ваше имя" required></div>
            <div class="form-group"><textarea name="text" rows="2" placeholder="Ваш отзыв" required></textarea></div>
            <button type="submit">Отправить отзыв</button>
        </form>
    </div>

    <script>
        function selectTariff(tariff) {
            document.getElementById('form-section').classList.remove('hidden');
            document.getElementById('form-title').innerText = 'Заявка на: ' + tariff;
            document.getElementById('tariff-input').value = tariff;
            window.scrollTo(0, document.getElementById('form-section').offsetTop);
        }
    </script>
</body>
</html>
"""

# --- АДМИН ПАНЕЛЬ (ТОЛЬКО ДЛЯ ТЕБЯ) ---
HTML_ADMIN = """
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <title>МПП - Админ Панель</title>
    <style>
        body { background-color: #0f1319; color: #fff; font-family: Arial, sans-serif; margin: 0; padding: 20px; }
        h1, h2 { color: #00ffcc; }
        .container { max-width: 900px; margin: 0 auto; }
        .box { background: #1a202c; padding: 20px; border-radius: 10px; margin-bottom: 20px; border: 1px solid #2d3748; }
        .order { border-bottom: 1px solid #4a5568; padding: 10px 0; }
        .order:last-child { border-bottom: none; }
        .date { color: #a0aec0; font-size: 12px; float: right; }
        .phone { color: #00ffcc; font-weight: bold; font-size: 18px; }
        .btn { display: inline-block; padding: 10px 20px; background: #b000ff; color: white; text-decoration: none; border-radius: 5px; margin-bottom: 20px; }
    </style>
</head>
<body>
    <div class="container">
        <a href="/" class="btn">← Вернуться на сайт</a>
        <h1>Панель администратора</h1>
        
        <div class="box">
            <h2>📩 Заявки ({{ orders|length }})</h2>
            {% for o in orders|reverse %}
            <div class="order">
                <span class="date">{{ o.date }}</span>
                <b>Тариф:</b> {{ o.tariff }}<br>
                <b>Имя:</b> {{ o.name }} <br>
                <b>Телефон:</b> <span class="phone">{{ o.phone }}</span><br>
                <b>Текст:</b> {{ o.text }}
            </div>
            {% else %}
            <p>Заявок пока нет.</p>
            {% endfor %}
        </div>

        <div class="box">
            <h2>💬 Отзывы ({{ reviews|length }})</h2>
            {% for r in reviews|reverse %}
            <div class="order">
                <span class="date">{{ r.date }}</span>
                <b>{{ r.name }}</b>
                <p>{{ r.text }}</p>
            </div>
            {% else %}
            <p>Отзывов пока нет.</p>
            {% endfor %}
        </div>
    </div>
</body>
</html>
"""

@app.route('/')
def index():
    data = load_data()
    return render_template_string(HTML_MAIN, reviews=data['reviews'])

@app.route('/admin')
def admin():
    data = load_data()
    return render_template_string(HTML_ADMIN, orders=data['orders'], reviews=data['reviews'])

@app.route('/order', methods=['POST'])
def order():
    data = load_data()
    order_data = {
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "tariff": request.form['tariff'],
        "name": request.form['name'],
        "phone": request.form['phone'],
        "text": request.form['text']
    }
    data['orders'].append(order_data)
    save_data(data)
    return "<body style='background:#0f1319; color:white; text-align:center; padding-top:50px; font-family:Arial;'><h1>Заявка отправлена!</h1><p>Мы свяжемся с вами.</p><a href='/' style='color:#00ffcc;'>Вернуться на главную</a></body>"

@app.route('/review', methods=['POST'])
def review():
    data = load_data()
    review_data = {
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "name": request.form['name'],
        "text": request.form['text']
    }
    data['reviews'].append(review_data)
    save_data(data)
    return redirect(url_for('index'))

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
