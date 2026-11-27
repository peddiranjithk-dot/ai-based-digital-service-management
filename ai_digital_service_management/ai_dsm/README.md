# AI-Based Digital Service Management

A simple base project: users submit service requests (help-desk tickets); an AI engine
automatically **classifies the category**, **detects sentiment**, **predicts priority**,
**assigns a team** and **suggests a reply**. Admins manage tickets from a dashboard.

## Tech
Python, Flask, SQLite, scikit-learn (TF-IDF + Logistic Regression), HTML/CSS.

## Run
```
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

- Submit request: `/`    - Track ticket: `/track`
- Admin dashboard: `/login` (admin / admin123)
- JSON API: `POST /api/analyze` with `{"title": "...", "description": "..."}`

## Structure
```
app.py            Flask routes
ai_engine.py      AI: category model, sentiment, priority, routing
database.py       SQLite setup
data/training_data.csv   Training samples (add more rows to improve accuracy)
templates/ static/       UI
```

## Ideas for extension
Email notifications, user login, SLA timers, chatbot, larger dataset / transformer model, charts.
