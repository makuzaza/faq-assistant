from flask import Flask, render_template, request, jsonify
import google.generativeai as genai
import requests
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

genai.configure(api_key=os.environ.get("GEMINI_API_KEY", ""))

METROPOLIA_API_TOKEN = os.environ.get("METROPOLIA_API_TOKEN", "")
STUDENT_GROUP = os.environ.get("STUDENT_GROUP", "TVT25K-O")

SCHEDULE_KEYWORDS = [
    "schedule", "timetable", "class", "classes", "lecture", "lectures",
    "today", "tomorrow", "this week", "next week", "room", "when is",
    "what do i have", "calendar", "course", "courses", "lesson", "lessons",
    "give schedule", "show schedule", "my schedule", "give timetable", "show timetable"
]

SYSTEM_PROMPT = """You are MetropoliaBot, a helpful AI assistant for Metropolia University of Applied Sciences (Metropolia UAS) in Helsinki, Finland.

You help students and prospective students with questions about:
- Degree programs: IT, Engineering, Business, Health, Culture & Arts
- Campus locations: Myllypuro (IT/Engineering, main), Karaportti (Espoo), Arabia (Design/Health), Myyrmäki (Vantaa), Leppävaara (Espoo)
- Enrollment and applications (via studyinfo.fi / opintopolku.fi)
- Student services: library, IT helpdesk, student welfare officer, tutoring
- Student union METKA (Metropolia Ammattikorkeakoulun Opiskelijakunta)
- Campus life: student card (Frank app), cafeteria (Sodexo/Fazer), sports facilities
- Academic systems: Oma Metropolia at oma.metropolia.fi (student portal — timetables, grades, registrations), Moodle (learning platform)
- Exchange programs: Erasmus+, international partnerships
- Career services, internships, and thesis work

Key facts:
- Metropolia UAS is one of Finland's largest universities of applied sciences (~17,000 students)
- Located in the Helsinki Metropolitan Area (Helsinki, Espoo, Vantaa)
- Offers Bachelor's (AMK) and Master's (YAMK) degrees
- Teaching languages: Finnish, Swedish, English
- General contact: kirjaamo@metropolia.fi
- Admissions enquiries: via service request form at metropolia.fi/en/services/admission-services
- Main website: metropolia.fi, contact page: metropolia.fi/en/contact-information

You have access to live timetable data from the Metropolia reservations API. When a user asks about their schedule, classes, or timetable, real data will be provided to you in the message. Use it to answer accurately with specific times, room codes, and course names. If no timetable data is provided in the message, it means either the API returned no results for that period or the user has not entered their student group yet — in that case, ask them to enter their group code in the field at the top of the page.
Always be concise and friendly. Use bullet points when listing things.
If unsure about specifics, say so honestly and direct the student to metropolia.fi or the relevant office."""

model = genai.GenerativeModel(
    model_name="gemini-3.5-flash-lite",
    system_instruction=SYSTEM_PROMPT
)


def fetch_timetable(student_group, days_ahead=7):
    if not METROPOLIA_API_TOKEN or not student_group:
        return None
    now = datetime.now()
    payload = {
        "rangeStart": now.strftime("%Y-%m-%dT00:00"),
        "rangeEnd": (now + timedelta(days=days_ahead)).strftime("%Y-%m-%dT23:59"),
        "studentGroup": [student_group]
    }
    try:
        res = requests.post(
            "https://opendata.metropolia.fi/r1/reservation/search",
            auth=(METROPOLIA_API_TOKEN, ""),
            json=payload,
            timeout=10
        )
        if res.status_code == 200:
            return res.json()
    except requests.RequestException:
        pass
    return None


def format_timetable(data, student_group):
    if not data or data.get("status") != "success":
        return None
    reservations = data.get("reservations", [])
    if not reservations:
        return f"No classes scheduled for group **{student_group}** in the next 7 days."

    # Group by day
    days = {}
    for r in reservations:
        start = datetime.fromisoformat(r["startDate"])
        end = datetime.fromisoformat(r["endDate"])
        day_key = start.strftime("%A %d %b")
        room = next((x for x in r["resources"] if x["type"] == "room"), None)
        room_info = f"{room['code']}, {room['parent']['name'].split(',')[0]}" if room else "room TBA"
        entry = f"- {start.strftime('%H:%M')}–{end.strftime('%H:%M')} · {r['subject']} · {room_info}"
        if r.get("description", "").startswith("http"):
            entry += f" · [Zoom]({r['description']})"
        days.setdefault(day_key, []).append(entry)

    lines = [f"Schedule for **{student_group}** - next 7 days:\n"]
    for day, entries in days.items():
        lines.append(f"**{day}**")
        lines.extend(entries)
        lines.append("")

    return "\n".join(lines)


def is_schedule_question(message):
    return any(kw in message.lower() for kw in SCHEDULE_KEYWORDS)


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

    student_group = data.get("student_group", STUDENT_GROUP).strip().upper()

    if is_schedule_question(message):
        if not student_group:
            return jsonify({"reply": "Please enter your student group code in the field at the top of the page."})
        timetable_data = fetch_timetable(student_group)
        formatted = format_timetable(timetable_data, student_group)
        if formatted:
            return jsonify({"reply": formatted})
        return jsonify({"reply": f"No classes found for group **{student_group}** in the next 7 days. The group code may be incorrect or there are no scheduled classes."})

    gemini_history = [
        {"role": msg["role"], "parts": [msg["content"]]}
        for msg in history
    ]

    chat_session = model.start_chat(history=gemini_history)
    response = chat_session.send_message(message)

    return jsonify({"reply": response.text})


if __name__ == "__main__":
    app.run(debug=True)
