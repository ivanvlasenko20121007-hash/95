from flask import Flask, request, jsonify
from openai import OpenAI
from dotenv import load_dotenv
import os
import stripe
import requests

load_dotenv()

app = Flask(__name__)

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

stripe.api_key = os.getenv("STRIPE_SECRET_KEY")


# 🌐 HTML САЙТ ВНУТРИ PYTHON
HTML = """
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>AI SaaS</title>

<style>
body{margin:0;font-family:Arial;background:#0a0f1c;color:white;text-align:center}
.section{padding:40px}
input{padding:10px;margin:5px;width:250px}
button{padding:12px 18px;background:#22c55e;border:none;color:white;border-radius:8px;cursor:pointer}
</style>
</head>

<body>

<h1>AI Business Assistant</h1>
<p>Автоматизация бизнеса 24/7</p>

<button onclick="buy()">💳 Купить $10/мес</button>

<div class="section">

<h2>AI Demo</h2>
<input id="msg" placeholder="Сообщение">
<button onclick="send()">Отправить</button>
<div id="out"></div>

</div>

<div class="section">

<h2>Заявка</h2>
<input id="name" placeholder="Имя"><br>
<input id="biz" placeholder="Бизнес"><br>
<input id="contact" placeholder="Контакт"><br>
<button onclick="lead()">Отправить заявку</button>

</div>

<script>
async function send(){
let msg=document.getElementById("msg").value;

let res=await fetch("/chat",{
method:"POST",
headers:{"Content-Type":"application/json"},
body:JSON.stringify({message:msg})
});

let data=await res.json();
document.getElementById("out").innerHTML+="<p>"+data.answer+"</p>";
}

async function buy(){
let res=await fetch("/buy",{method:"POST"});
let data=await res.json();
window.location.href=data.url;
}

async function lead(){
let name=document.getElementById("name").value;
let biz=document.getElementById("biz").value;
let contact=document.getElementById("contact").value;

await fetch("/lead",{
method:"POST",
headers:{"Content-Type":"application/json"},
body:JSON.stringify({name,business:biz,contact})
});

alert("Отправлено!");
}
</script>

</body>
</html>
"""


@app.route("/")
def home():
    return HTML


# 🤖 AI
@app.route("/chat", methods=["POST"])
def chat():
    msg = request.json["message"]

    res = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role":"user","content":msg}]
    )

    return jsonify({"answer": res.choices[0].message.content})


# 💳 STRIPE
@app.route("/buy", methods=["POST"])
def buy():
    session = stripe.checkout.Session.create(
        mode="subscription",
        payment_method_types=["card"],
        line_items=[{
            "price_data":{
                "currency":"usd",
                "product_data":{"name":"AI Assistant"},
                "unit_amount":1000,
                "recurring":{"interval":"month"}
            },
            "quantity":1
        }],
        success_url="http://localhost:5000",
        cancel_url="http://localhost:5000"
    )

    return jsonify({"url": session.url})


# 📩 LEADS → TELEGRAM
@app.route("/lead", methods=["POST"])
def lead():
    data = request.json

    text = f"""
🔥 NEW LEAD
Name: {data['name']}
Business: {data['business']}
Contact: {data['contact']}
"""

    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")

    requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data={"chat_id": chat_id, "text": text}
    )

    return {"ok": True}


if __name__ == "__main__":
    app.run(debug=True)
    if __name__ == "__main__":
        app.run(debug=True)