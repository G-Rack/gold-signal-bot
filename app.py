import os
import requests
from flask import Flask, request, jsonify
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

app = Flask(__name__)

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

def send_telegram(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message
    }
    return requests.post(url, json=payload)

def ask_chatgpt(trade_data):
    prompt = f"""
You are a professional XAUUSD trade filter.

Only approve A or A+ trades.

Rules:
- Trade must be during London or New York session.
- Risk reward must be at least 1.5.
- Trend should align with direction.
- VWAP should support the direction.
- Reject weak or unclear setups.

Trade Data:
{trade_data}

Return exactly this format:

Rating:
Decision:
Reason:
"""

    response = client.responses.create(
        model="gpt-4.1-mini",
        input=prompt
    )

    return response.output_text

@app.route("/")
def home():
    return "Gold Signal Bot with ChatGPT is running!"

@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.json

    gpt_result = ask_chatgpt(data)

    if "APPROVE" in gpt_result.upper():
        message = f"""
🚨 AI APPROVED SIGNAL

{gpt_result}
"""
        send_telegram(message)

    return jsonify({
        "status": "success",
        "chatgpt_result": gpt_result
    })

if __name__ == "__main__":
    app.run(debug=True)
