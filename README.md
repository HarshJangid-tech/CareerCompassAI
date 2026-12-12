# CareerCompass AI

A student career-planning web application built with **Python, Flask, SQLite, HTML, CSS and JavaScript**.

## Features
- Student profile and career-goal setup
- Career skill-match comparison
- Personal learning roadmap with progress tracking
- Resume text checklist with practical suggestions
- Career guidance assistant with starter responses
- SQLite database and a health-check API

## Run on Windows
1. Install Python 3.10 or newer.
2. Open CMD or PowerShell inside this project folder.
3. Create a virtual environment:
   ```bash
   py -m venv .venv
   ```
4. Activate it:
   - CMD: `.venv\Scripts\activate`
   - PowerShell: `.\.venv\Scripts\Activate.ps1`
5. Install packages:
   ```bash
   python -m pip install -r requirements.txt
   ```
6. Start the application:
   ```bash
   python app.py
   ```
7. Open `http://127.0.0.1:5000` in Chrome.

The SQLite database is created automatically when the app starts.

## Demo flow
1. Create a student profile and choose a target career.
2. Mark roadmap milestones complete on the dashboard.
3. Enter comma-separated skills in Career Match.
4. Paste sample, non-sensitive resume text into Resume Review.
5. Ask the Career Assistant a question.

## Transparency
The career matching uses a simple skills-overlap score. Resume Review uses a rule-based checklist. The Career Assistant uses predefined guidance responses; these features do **not** call an external AI model. Do not paste sensitive personal information into a public demo.

## Project structure
```text
CareerCompassAI/
├── app.py
├── requirements.txt
├── README.md
├── templates/
│   ├── base.html
│   ├── setup.html
│   ├── dashboard.html
│   ├── career_match.html
│   ├── resume_review.html
│   └── assistant.html
└── static/
    ├── style.css
    └── app.js
```
