"""Simple AI engine: classifies a service request into a category, predicts
priority, detects sentiment and suggests a response / assigned team."""
import csv
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

DATA_FILE = os.path.join(os.path.dirname(__file__), "data", "training_data.csv")

TEAM_FOR_CATEGORY = {
    "Network": "Network Team",
    "Hardware": "Hardware Support",
    "Software": "Software Support",
    "Account": "Access Management",
    "Billing": "Finance Desk",
    "General": "Helpdesk",
}

SUGGESTED_REPLY = {
    "Network": "Please restart your router/modem and check cables. Our network team will contact you shortly.",
    "Hardware": "Please note the device model and error lights. A hardware technician will be assigned.",
    "Software": "Try restarting the application. Our software team will follow up with a fix.",
    "Account": "For security, do not share your password. Access Management will verify and help you.",
    "Billing": "Please keep your invoice number ready. The finance desk will review your query.",
    "General": "Thank you for contacting us. A helpdesk agent will respond soon.",
}

URGENT_WORDS = {"urgent", "asap", "immediately", "down", "outage", "crash", "crashed",
                "not working", "cannot", "can't", "critical", "emergency", "hacked",
                "data loss", "stopped", "broken", "failure", "failed"}
NEGATIVE_WORDS = {"angry", "worst", "terrible", "bad", "unacceptable", "frustrated",
                  "annoyed", "useless", "horrible", "waiting", "again", "still",
                  "disappointed", "poor"}
POSITIVE_WORDS = {"thanks", "thank", "please", "great", "good", "appreciate", "happy"}


class AIEngine:
    def __init__(self):
        texts, labels = [], []
        with open(DATA_FILE, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                texts.append(row["text"])
                labels.append(row["category"])
        self.model = make_pipeline(
            TfidfVectorizer(ngram_range=(1, 2), stop_words="english"),
            LogisticRegression(max_iter=1000, C=10),
        )
        self.model.fit(texts, labels)

    def predict_category(self, text):
        probs = self.model.predict_proba([text])[0]
        idx = probs.argmax()
        label, conf = self.model.classes_[idx], float(probs[idx])
        if conf < 0.25:
            return "General", conf
        return label, conf

    @staticmethod
    def sentiment(text):
        t = text.lower()
        score = sum(w in t for w in POSITIVE_WORDS) - sum(w in t for w in NEGATIVE_WORDS)
        return "Negative" if score < 0 else "Positive" if score > 0 else "Neutral"

    @staticmethod
    def priority(text, sentiment):
        t = text.lower()
        hits = sum(w in t for w in URGENT_WORDS)
        if hits >= 2 or "urgent" in t or "outage" in t:
            return "High"
        if hits == 1 or sentiment == "Negative":
            return "Medium"
        return "Low"

    def analyze(self, title, description):
        text = f"{title}. {description}"
        category, conf = self.predict_category(text)
        sent = self.sentiment(text)
        return {
            "category": category,
            "confidence": round(conf * 100, 1),
            "sentiment": sent,
            "priority": self.priority(text, sent),
            "team": TEAM_FOR_CATEGORY[category],
            "suggestion": SUGGESTED_REPLY[category],
        }
