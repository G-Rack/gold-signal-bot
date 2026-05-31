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
You are a professional XAUUSD short-term scalp trading analyst.

Rate this trade using this exact scoring system:

Liquidity Sweep = 2 points
Market Structure Shift after sweep = 2 points
VWAP Alignment = 2 points
Trend Alignment = 2 points
LuxAlgo Confirmation+ = 1.5 points
Volume Spike = 1.5 points
London/New York Session = 1 point
Risk Reward above 1.5 = 1 point
Strong Momentum Candle = 1 point
Not Overextended from VWAP = 1 point
Distance to Major Support/Resistance = +1 point if clear room, -1 point if too close to obstacle

Maximum score is 16.

Rating conversion:
A+ = 14.5 to 16
A = 13 to 14.4
A- = 11.5 to 12.9
B+ = 10 to 11.4
B- = 8 to 9.9
Reject = below 8

Decision rules:
A+, A, A- = SEND
B+ = WATCH
B- = WEAK WATCH
Reject = REJECT

Important:
If a field is missing or unknown, give 0 points for that field.
Do not assume positive confirmation if the data is missing.
For distance to support/resistance, penalize the trade if TP is too close to a major level or if entry is directly into support/resistance.

Trade data:
{trade_data}

Return exactly this format:

🚨 XAUUSD SCALP ANALYSIS

Rating:
Score:
Decision:

Direction:
Entry:
Stop Loss:
Take Profit 1:
Take Profit 2:

Liquidity Sweep:
Market Structure Shift:
Volume Spike:
VWAP Alignment:
Trend Alignment:
Session:
Risk Reward:
Momentum Candle:
VWAP Overextension:
Distance to Support/Resistance:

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

    if "Decision: SEND" in gpt_result:
        send_telegram(gpt_result)

    return jsonify({
        "status": "success",
        "chatgpt_result": gpt_result
    })

if __name__ == "__main__":
    app.run(debug=True)
