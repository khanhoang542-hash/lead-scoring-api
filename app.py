from dotenv import load_dotenv
load_dotenv()

from flask import Flask, request, jsonify
from groq import Groq
import os

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
FLASK_API_KEY = os.getenv("FLASK_API_KEY")

app = Flask(__name__)
client = Groq()
model = "llama-3.3-70b-versatile"

class ChatSession:
    """
    Một phiên chat với AI.
    """
    def __init__(self, system_prompt=None):
        self.messages = []
        self.system_prompt = system_prompt

    def add_user(self, text):
        self.messages.append({"role": "user", "content": text})

    def add_assistant(self, text):
        self.messages.append({"role": "assistant", "content": text})

    def send(self):
        payload = self.messages.copy()
        if self.system_prompt:
            payload = [{"role": "system", "content": self.system_prompt}] + payload
        response = client.chat.completions.create(
            model=model,
            messages=payload
        )
        return response.choices[0].message.content

@app.route('/score_lead', methods=['POST'])
def score_lead():
    auth_header = request.headers.get('Authorization')

    if not auth_header:
        return jsonify({"error": "Missing Authorization header"}), 401

    if not auth_header.startswith('Bearer '):
        return jsonify({"error": "Invalid Authorization header format. Use 'Bearer <token>'"}), 401

    api_key = auth_header.split(' ')[1]

    if api_key != FLASK_API_KEY:
        return jsonify({"error": "Invalid API Key"}), 401

    data = request.get_json()

    if not data:
        return jsonify({"error": "Invalid JSON"}), 400

    budget = data.get('budget')
    need = data.get('need')

    if not budget or not need:
        return jsonify({"error": "Missing budget or need"}), 400

    system_prompt = """
    Bạn là chuyên gia phân loại lead.
    Dựa trên budget và nhu cầu, hãy trả về duy nhất một từ:
    - HOT: khách sẵn sàng mua ngay
    - WARM: khách đang quan tâm
    - COLD: khách chưa có nhu cầu
    KHÔNG giải thích gì thêm.
    """

    session = ChatSession(system_prompt=system_prompt)
    session.add_user(f"Budget: {budget} VND, Need: {need}")
    result = session.send()

    return jsonify({"score": result})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)