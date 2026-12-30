from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from random import sample
from collections import Counter
from datetime import date, timedelta

from backend import (
    MoodInput,
    MoodCategory,
    MoodEntry,
    MoodTracker,
    BreathingSuggestion,
    TriggerSuggestion,
    SongSuggestion,
    QuoteSuggestion,
    MoodReport
)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)

mood_input = MoodInput()
tracker = MoodTracker()

breathing = BreathingSuggestion()
trigger_suggestion = TriggerSuggestion()
songs = SongSuggestion()
quotes = QuoteSuggestion()

frontend_moods = {
    "Excited": "Happy",
    "Cozy": "Calm",
    "Sleepy": "Tired",
    "Sad": "Sad",
    "Calm": "Calm"
}

mood_descriptions = {
    "Happy": "A bright and lively mood, full of energy and sparkle.",
    "Calm": "A peaceful and content mood, filled with warmth and comfort.",
    "Tired": "A slow and quiet mood, ready for a little rest.",
    "Sad": "A tender and heavy mood. Be gentle with yourself.",
    "Stressed": "Things may feel overwhelming. Take one step at a time.",
    "Angry": "Give yourself some space and time to settle.",
    "Mixed": "You may be experiencing more than one emotion."
}


class MoodRequest(BaseModel):
    thought: str = ""
    selected_mood: str = "Cozy"


@app.get("/")
def home():
    return {"message": "MochaMood Backend is running!"}


@app.post("/analyze")
def analyze_mood(data: MoodRequest):

    selected = frontend_moods.get(
        data.selected_mood, "Calm"
    )

    detected_mood, secondary = mood_input.text_input(
        data.thought
    )

    if detected_mood == "Unknown":
        detected_mood = selected

    intensity = 3
    trigger = "None"

    entry = MoodEntry(
        detected_mood,
        data.thought,
        intensity,
        trigger
    )

    tracker.add_entry(entry)

    breathing_text = breathing.get_exercise(
        detected_mood, intensity
    )

    trigger_text = trigger_suggestion.get_suggestion(
        trigger
    )

    song_list = songs.songs.get(detected_mood, [])
    selected_songs = sample(
        song_list, min(3, len(song_list))
    )

    quote = quotes.get_quote(
        detected_mood, intensity
    )

    return {
        "mood": detected_mood,
        "emoji": MoodCategory.emojis.get(
            detected_mood, "❔"
        ),
        "secondary": secondary,
        "about": mood_descriptions.get(
            detected_mood, "Take a moment for yourself."
        ),
        "breathing": breathing_text,
        "trigger_suggestion": trigger_text,
        "music": [
            {"name": name, "link": link}
            for name, link in selected_songs
        ],
        "quote": quote,
        "reminder": (
            f"It's okay to feel {detected_mood.lower()}. "
            "Take your time and be kind to yourself. ♡"
        )
    }


# Data for the graphs on Page 5 (uses MoodReport from backend.py)
@app.get("/report")
def mood_report():
    report = MoodReport(tracker.history)
    today = date.today()

    current = report.get_week_records(today - timedelta(days=6), today)
    previous = report.get_week_records(today - timedelta(days=13), today - timedelta(days=7))

    this_week = Counter(item["mood"] for item in current)
    last_week = Counter(item["mood"] for item in previous)
    all_moods = Counter(item["mood"] for item in tracker.history)
    triggers = Counter(item["trigger"] for item in tracker.history if item["trigger"] != "None")

    # Backend moods, plus any other saved mood such as "Mixed"
    moods = list(MoodCategory.get_moods())
    moods += [mood for mood in all_moods if mood not in moods]

    intensity = {
        mood: round(sum(i["intensity"] for i in current if i["mood"] == mood) / total, 1)
        for mood, total in this_week.items()
    }

    return {
        "total": len(tracker.history),
        "this_week": len(current),
        "last_week": len(previous),
        "most_common": all_moods.most_common(1)[0][0] if all_moods else None,
        "common_trigger": triggers.most_common(1)[0][0] if triggers else None,
        "comparison": [
            {"mood": mood, "current": this_week[mood], "previous": last_week[mood]}
            for mood in moods
        ],
        "distribution": dict(all_moods),
        "intensity": intensity
    }


# Saved moods for Page 4 (MoodTracker from backend.py)
@app.get("/history")
def get_history():
    return tracker.history


@app.delete("/history/{index}")
def delete_history(index: int):
    if 0 <= index < len(tracker.history):
        tracker.delete_entry(index)
    return tracker.history