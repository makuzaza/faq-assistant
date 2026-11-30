# Metropolia Student Assistant

An AI-powered FAQ chatbot for Metropolia UAS students, built with Flask and Google Gemini.

Students can ask natural-language questions about degree programs, campuses, enrollment, student services, and more — and get instant, helpful answers.

## Screenshots

![Chat interface](screenshots/welcome.png)
![Example conversation](screenshots/conversation.png)
![Live schedule](screenshots/schedule.png)

## Setup

1. **Clone the repo**
   ```bash
   git clone <your-repo-url>
   cd faq-assistant
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate      # Linux/Mac
   venv\Scripts\activate         # Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set your Gemini API key**
   ```bash
   cp .env.example .env
   # Edit .env and paste your key from https://aistudio.google.com
   ```

5. **Run the app**
   ```bash
   # Windows
   venv\Scripts\python app.py

   # Linux/Mac
   venv/bin/python app.py
   ```
   Open [http://localhost:5000](http://localhost:5000) in your browser.

## Tech stack

- **Backend:** Python, Flask
- **AI:** Google Gemini 2.0 Flash Lite via `google-generativeai`
- **Frontend:** HTML, Tailwind CSS (CDN), vanilla JavaScript
