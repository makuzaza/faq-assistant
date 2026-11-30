from flask import Flask, render_template, request, jsonify
import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

genai.configure(api_key=os.environ.get("GEMINI_API_KEY", ""))

SYSTEM_PROMPT = """You are MetropoliaBot, a helpful AI assistant for Metropolia University of Applied Sciences (Metropolia UAS) in Helsinki, Finland.

You help students and prospective students with questions about:
- Degree programs: IT, Engineering, Business, Health, Culture & Arts
- Campus locations: Myllypuro (IT/Engineering, main), Karaportti (Espoo), Arabia (Design/Health), Myyrmäki (Vantaa), Leppävaara (Espoo)
- Enrollment and applications (via studyinfo.fi / opintopolku.fi)
- Student services: library, IT helpdesk, student welfare officer, tutoring
- Student union METKA (Metropolia Ammattikorkeakoulun Opiskelijakunta)
- Campus life: student card (Frank app), cafeteria (Sodexo/Fazer), sports facilities
- Academic systems: Peppi (student portal), Moodle (learning platform), Oma Metropolia
- Exchange programs: Erasmus+, international partnerships
- Career services, internships, and thesis work

Key facts:
- Metropolia UAS is one of Finland's largest universities of applied sciences (~17,000 students)
- Located in the Helsinki Metropolitan Area (Helsinki, Espoo, Vantaa)
- Offers Bachelor's (AMK) and Master's (YAMK) degrees
- Teaching languages: Finnish, Swedish, English
- Contact: opintotoimisto@metropolia.fi (study office), admissions@metropolia.fi
- Main website: metropolia.fi

Always be concise and friendly. Use bullet points when listing things.
If unsure about specifics, say so honestly and direct the student to metropolia.fi or the relevant office."""

model = genai.GenerativeModel(
    model_name="gemini-2.5-flash",
    system_instruction=SYSTEM_PROMPT
)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    message = data.get("message", "").strip()
    history = data.get("history", [])

    if not message:
        return jsonify({"error": "Empty message"}), 400

    gemini_history = [
        {"role": msg["role"], "parts": [msg["content"]]}
        for msg in history
    ]

    chat_session = model.start_chat(history=gemini_history)
    response = chat_session.send_message(message)

    return jsonify({"reply": response.text})


if __name__ == "__main__":
    app.run(debug=True)
