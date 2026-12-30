import re
import json
import calendar
from datetime import datetime, date, timedelta
import matplotlib.pyplot as plt
import random
from IPython.display import display, HTML
from html import escape
from IPython.display import display, HTML
from html import escape

# 1. MOOD CATEGORY
class MoodCategory:
    moods = {
        "Happy": [
            "happy", "joyful", "excited", "glad",
            "cheerful", "delighted", "amazing",
            "wonderful", "great", "pleased"
        ],
        "Sad": [
            "sad", "unhappy", "lonely", "upset",
            "down", "disappointed", "hurt",
            "miserable", "crying"
        ],
        "Stressed": [
            "stressed", "worried", "anxious",
            "pressure", "tense", "nervous",
            "overwhelmed"
        ],
        "Angry": [
            "angry", "annoyed", "irritated",
            "furious", "mad", "frustrated"
        ],
        "Tired": [
            "tired", "exhausted", "sleepy",
            "weak", "drained", "fatigued"
        ],
        "Calm": [
            "calm", "relaxed", "peaceful",
            "comfortable", "fine", "chill",
            "content"
        ]
    }

    emojis = {
        "Happy": "😊",
        "Sad": "😢",
        "Stressed": "😰",
        "Angry": "😡",
        "Tired": "😴",
        "Calm": "😌",
        "Mixed": "😶",
        "Unknown": "❔"
    }

    @staticmethod
    def get_moods():
        return list(MoodCategory.moods.keys())


# 2. BASE ANALYZER
class BaseAnalyzer:
    def clean_text(self, text):
        text = text.lower()
        words = re.findall(r"[a-z]+", text)
        return words


# 3. TEXT ANALYZER
class TextAnalyzer(BaseAnalyzer):
    phrases = {
        "Happy": ["on cloud nine", "over the moon"],
        "Sad": ["feeling blue", "down in the dumps"],
        "Stressed": ["under pressure", "too much work"],
        "Angry": ["fed up", "lost my temper"],
        "Tired": ["worn out", "no energy"],
        "Calm": ["at peace", "at ease"]
    }

    def analyze(self, text):
        words = self.clean_text(text)
        scores = {}
        negations = [
            "not", "never", "no", "dont",
            "cant", "wont", "hardly"
        ]

        # Count keyword matches
        for mood, keywords in MoodCategory.moods.items():
            count = 0
            for i, word in enumerate(words):
                if word in keywords:
                    previous = words[max(0, i-3):i]
                    if any(w in negations for w in previous):
                        continue
                    count += 1

            # Check phrases
            for phrase in self.phrases[mood]:
                if phrase in text.lower():
                    count += 2

            scores[mood] = count

        highest = max(scores.values())

        if highest == 0:
            return "Unknown", []

        detected = [
            mood for mood, score in scores.items()
            if score == highest
        ]

        if len(detected) > 1:
            return "Mixed", detected

        return detected[0], []


# 4. MOOD DETECTOR
class MoodDetector:
    def __init__(self):
        self.analyzer = TextAnalyzer()

    def detect_mood(self, text):
        return self.analyzer.analyze(text)


# 5. MOOD INPUT
class MoodInput:
    def __init__(self):
        self.detector = MoodDetector()

    def button_input(self, mood):
        if mood in MoodCategory.get_moods():
            return mood
        return "Invalid"

    def text_input(self, text):
        if not text.strip():
            return "Unknown", []
        return self.detector.detect_mood(text)


# 6. MOOD ENTRY
class MoodEntry:
    def __init__(self, mood, text, intensity, trigger):
        self.mood = mood
        self.text = text
        self.intensity = intensity
        self.trigger = trigger
        self.date = date.today().isoformat()
        self.time = datetime.now().strftime("%H:%M:%S")

    def display_entry(self):
        emoji = MoodCategory.emojis.get(self.mood, "❔")
        print("\nDate:", self.date)
        print("Time:", self.time)
        print("Mood:", emoji, self.mood)
        print("Intensity:", self.intensity, "/5")
        print("Trigger:", self.trigger)
        print("Text:", self.text)

    def to_dict(self):
        return {
            "mood": self.mood,
            "text": self.text,
            "intensity": self.intensity,
            "trigger": self.trigger,
            "date": self.date,
            "time": self.time
        }


# 7. DATA MANAGER
class DataManager:
    def __init__(self):
        self.history_file = "mood_history.json"
        self.journal_file = "mood_journal.json"

    def save_data(self, filename, data):
        with open(filename, "w") as file:
            json.dump(data, file, indent=4)

    def load_data(self, filename):
        try:
            with open(filename, "r") as file:
                return json.load(file)
        except FileNotFoundError:
            return []
        except json.JSONDecodeError:
            print("File is empty or invalid.")
            return []


# 8. MOOD TRACKER
class MoodTracker:
    def __init__(self):
        self.manager = DataManager()
        self.history = self.manager.load_data(self.manager.history_file)

    def add_entry(self, entry):
        self.history.append(entry.to_dict())
        self.manager.save_data(self.manager.history_file, self.history)
        print("Mood saved successfully!")

    def show_history(self):
        if not self.history:
            print("No history available.")
            return
        for item in self.history:
            emoji = MoodCategory.emojis.get(item["mood"], "❔")
            print(item["date"], emoji, item["mood"], "Intensity:", item["intensity"])

    def search_mood(self, mood):
        for item in self.history:
            if item["mood"].lower() == mood.lower():
                print(item)

    def delete_entry(self, index):
        if 0 <= index < len(self.history):
            self.history.pop(index)
            self.manager.save_data(self.manager.history_file, self.history)
            print("Record deleted!")
        else:
            print("Invalid record number.")


# 9. MOOD CALENDAR
class MoodCalendar:
    def show_calendar(self, history, year, month):
        print("\nMONTHLY MOOD CALENDAR")
        mood_dates = {}
        for item in history:
            entry_date = date.fromisoformat(item["date"])
            if entry_date.year == year and entry_date.month == month:
                mood_dates[entry_date.day] = item["mood"]

        print(calendar.month_name[month], year)
        print("Mo   Tu   We   Th   Fr   Sa   Su")
        weeks = calendar.monthcalendar(year, month)

        for week in weeks:
            line = ""
            for day in week:
                if day == 0:
                    line += "     "
                else:
                    mood = mood_dates.get(day)
                    emoji = MoodCategory.emojis.get(mood, "·")
                    line += str(day) + emoji + " "
            print(line)


# 10. SUGGESTION ENGINE
# 1. BREATHING SUGGESTION

class BreathingSuggestion:

    def get_exercise(self, mood, intensity):

        if mood in ["Stressed", "Angry"]:
            return (
                "Breathing Exercise:\n"
                "1. Sit comfortably.\n"
                "2. Breathe in gently for 3 seconds.\n"
                "3. Breathe out slowly for 4 seconds.\n"
                "4. Repeat comfortably for one minute."
            )

        elif mood == "Sad":
            return (
                "Relaxing Breathing:\n"
                "1. Sit in a comfortable position.\n"
                "2. Take a gentle breath in.\n"
                "3. Slowly breathe out.\n"
                "4. Repeat for a few comfortable breaths."
            )

        elif intensity >= 4:
            return (
                "Relaxation Exercise:\n"
                "Take a short break, relax your shoulders "
                "and breathe naturally and slowly."
            )

        else:
            return (
                "Mindful Breathing:\n"
                "Take a few slow, comfortable breaths "
                "and focus on the present moment."
            )


# 2. TRIGGER SUGGESTION

class TriggerSuggestion:

    suggestions = {

        "family": (
            "Family: Try expressing your feelings calmly. "
            "Choose a peaceful time to talk."
        ),

        "studies": (
            "Studies: Divide your work into small tasks. "
            "Start with one easy topic."
        ),

        "workload": (
            "Workload: Make a priority list and complete "
            "one task at a time."
        ),

        "friends": (
            "Friends: Communicate honestly and give yourself "
            "time to think before reacting."
        ),

        "sleep": (
            "Sleep: Maintain a comfortable bedtime routine "
            "and reduce distractions before sleeping."
        ),

        "personal": (
            "Personal: Write your thoughts in your daily "
            "reflection journal."
        )
    }

    def get_suggestion(self, trigger):

        trigger = trigger.strip().lower()

        return self.suggestions.get(
            trigger,
            "Take a little time for yourself and identify "
            "what might help you feel comfortable."
        )


# 3. SONG SUGGESTION


# 3. SONG SUGGESTION

class SongSuggestion:

    songs = {

        "Happy": [
            ("Happy - Pharrell Williams", "https://www.youtube.com/results?search_query=Happy+Pharrell+Williams"),
            ("Can't Stop the Feeling", "https://www.youtube.com/results?search_query=Cant+Stop+the+Feeling"),
            ("Levitating - Dua Lipa", "https://www.youtube.com/results?search_query=Levitating+Dua+Lipa")
        ],

        "Sad": [
            ("Someone You Loved - Lewis Capaldi", "https://www.youtube.com/results?search_query=Someone+You+Loved"),
            ("Let Her Go - Passenger", "https://www.youtube.com/results?search_query=Let+Her+Go+Passenger"),
            ("Another Love - Tom Odell", "https://www.youtube.com/results?search_query=Another+Love+Tom+Odell")
        ],

        "Stressed": [
            ("Weightless - Marconi Union", "https://www.youtube.com/results?search_query=Weightless+Marconi+Union"),
            ("River Flows in You", "https://www.youtube.com/results?search_query=River+Flows+in+You"),
            ("Experience - Ludovico Einaudi", "https://www.youtube.com/results?search_query=Experience+Ludovico+Einaudi")
        ],

        "Angry": [
            ("Fix You - Coldplay", "https://www.youtube.com/results?search_query=Fix+You+Coldplay"),
            ("The Night We Met", "https://www.youtube.com/results?search_query=The+Night+We+Met"),
            ("Lovely - Billie Eilish", "https://www.youtube.com/results?search_query=Lovely+Billie+Eilish")
        ],

        "Tired": [
            ("Until I Found You", "https://www.youtube.com/results?search_query=Until+I+Found+You"),
            ("Yellow - Coldplay", "https://www.youtube.com/results?search_query=Yellow+Coldplay"),
            ("Perfect - Ed Sheeran", "https://www.youtube.com/results?search_query=Perfect+Ed+Sheeran")
        ],

        "Calm": [
            ("Snowfall - Øneheart", "https://www.youtube.com/results?search_query=Snowfall+Oneheart"),
            ("A Thousand Years", "https://www.youtube.com/results?search_query=A+Thousand+Years"),
            ("Ocean Eyes - Billie Eilish", "https://www.youtube.com/results?search_query=Ocean+Eyes+Billie+Eilish")
        ],

        "Mixed": [
            ("Daylight - David Kushner", "https://www.youtube.com/results?search_query=Daylight+David+Kushner"),
            ("Until I Found You", "https://www.youtube.com/results?search_query=Until+I+Found+You"),
            ("Golden Hour - JVKE", "https://www.youtube.com/results?search_query=Golden+Hour+JVKE")
        ]
    }

    def get_suggestion(self, mood):

        return self.songs.get(
            mood,
            self.songs["Calm"]
        )


# 4. MAIN SUGGESTION ENGINE

class SuggestionEngine:

    def __init__(self):

        self.breathing = BreathingSuggestion()
        self.trigger = TriggerSuggestion()
        self.songs = SongSuggestion()

    def get_suggestion(self, mood, intensity, trigger):

        result = "\n========== YOUR PERSONAL SUGGESTIONS ==========\n"

        result += "\n1. BREATHING EXERCISE\n"
        result += self.breathing.get_exercise(mood, intensity)

        result += "\n\n2. BASED ON YOUR TRIGGER\n"
        result += self.trigger.get_suggestion(trigger)

        result += "\n\n3. MUSIC RECOMMENDATION\n"
        result += self.songs.get_suggestion(mood)

        result += "\n===============================================\n"

        return result# 1. BREATHING SUGGESTION

class BreathingSuggestion:

    def get_exercise(self, mood, intensity):

        if mood in ["Stressed", "Angry"]:
            return (
                "Breathing Exercise:\n"
                "1. Sit comfortably.\n"
                "2. Breathe in gently for 3 seconds.\n"
                "3. Breathe out slowly for 4 seconds.\n"
                "4. Repeat comfortably for one minute."
            )

        elif mood == "Sad":
            return (
                "Relaxing Breathing:\n"
                "1. Sit in a comfortable position.\n"
                "2. Take a gentle breath in.\n"
                "3. Slowly breathe out.\n"
                "4. Repeat for a few comfortable breaths."
            )

        elif intensity >= 4:
            return (
                "Relaxation Exercise:\n"
                "Take a short break, relax your shoulders "
                "and breathe naturally and slowly."
            )

        else:
            return (
                "Mindful Breathing:\n"
                "Take a few slow, comfortable breaths "
                "and focus on the present moment."
            )


# 2. TRIGGER SUGGESTION

class TriggerSuggestion:

    suggestions = {

        "family": (
            "Family: Try expressing your feelings calmly. "
            "Choose a peaceful time to talk."
        ),

        "studies": (
            "Studies: Divide your work into small tasks. "
            "Start with one easy topic."
        ),

        "workload": (
            "Workload: Make a priority list and complete "
            "one task at a time."
        ),

        "friends": (
            "Friends: Communicate honestly and give yourself "
            "time to think before reacting."
        ),

        "sleep": (
            "Sleep: Maintain a comfortable bedtime routine "
            "and reduce distractions before sleeping."
        ),

        "personal": (
            "Personal: Write your thoughts in your daily "
            "reflection journal."
        )
    }

    def get_suggestion(self, trigger):

        trigger = trigger.strip().lower()

        return self.suggestions.get(
            trigger,
            "Take a little time for yourself and identify "
            "what might help you feel comfortable."
        )

# 3. SONG SUGGESTION

class SongSuggestion:

    songs = {

        "Happy": [
            ("Levitating by Dua Lipa", "https://youtu.be/TUVcZfQe-Kw?si=vgEs8eXIHvaqrobG"),
            ("Shape of you by Ed Sheran", "https://youtu.be/liTfD88dbCo?si=rKuGvxbMyJmBdc3c"),
            ("Who says by Selena Gomez", "https://youtu.be/THhlYyd6hoA?si=YKtsHP-7-O3E21vE"),
            ("Shake it off by Taylor Swift", "https://youtu.be/Z4A9ZZo_rAE?si=0NFD-ix7AxZSODWi"),
            ("Love me again by V", "https://youtu.be/pkZYQVkb2Po?si=EtyLEd5k_ceIVkTM")
        ],

        "Sad": [
            ("We don't talk anymore by Charlie Puth", "https://youtu.be/A3TKxux17ZA?si=dbbrWauDSUFd7ReX"),
            ("Alif OST", "https://youtu.be/S_gD8I5-4mg?si=y3VEVF-eSGh7FpuN"),
            ("Jo tu na mila mujhe by Asim Azhar", "https://youtu.be/6DtPF9W3ejI?si=vs5YPld-vjWBwfCl"),
            ("Same old love by Selena Gomez", "https://youtu.be/9h30Bx4Klxg?si=NcEUyUyl3-_aU2E3"),
            ("Dandelions by Ruth B.", "https://youtu.be/5gg17XXXiNo?si=QF7LwtHBFTFEUGbT")
        ],

        "Stressed": [
            ("Hum Kahan Ky Sache The OST", "https://youtu.be/k1FutayH0i8?si=lfLUM2zbakVZJbJN"),
            ("Ishqiya by Asim Azhar", "https://youtu.be/bcwVCEk7BH0?si=PdsUBHFIeBGkXVyu"),
            ("Khamoshiyan by Arijit Singh", "https://youtu.be/LmnpgSc1tKo?si=iy7vXbEu5Gv7PzEf"),
            ("Kahani Suno 2.0", "https://youtu.be/_XBVWlI8TsQ?si=Xgl9TA4B0xg5Xcco"),
            ("Parizaad OST", "https://youtu.be/H5dmwkBiJds?si=pKv7k3Xo8VOzDjGh")
        ],

        "Angry": [
            ("Kar Har Maidaan Fateh", "https://youtu.be/9iIX4PBplAY?si=Kfr5lQk8YsvQqjTq"),
            ("Run BTS", "https://youtu.be/aqW4xXUgmno?si=Agi6kMaxCHvWaA6G"),
            ("Believer", "https://youtu.be/W0DM5lcj6mw?si=OsicQSU1fk-29kQ9"),
            ("Cheap Thrills by Sean Paul", "https://youtu.be/mY9fNwGE7YA?si=tikpiWY57kcIcTpT"),
            ("Zinda", "https://youtu.be/TBP5kFOsqO8?si=ebaWm-wTG6kb07up")
        ],

        "Calm": [
            ("Tu Hai Kahan", "https://youtu.be/AX6OrbgS8lI?si=9BArjPkkHDe--885"),
            ("Alag Aasmaan", "https://youtu.be/vA86QFrXoho?si=2XBTYZyvAWjIvvaG"),
            ("Night Changes", "https://youtu.be/I3IcQsfC7jA?si=Cet9HBqywpUwmGCi"),
            ("Husn", "https://youtu.be/0IIJxkDtkHY?si=dSpZf8T73k9yuHEk"),
            ("Tu Thori Dair by Farhan Saeed", "https://youtu.be/wDekaKWeEIk?si=-G0F6uKMFonwwyd0")
        ],

        "Tired": [
            ("Friends by V", "https://youtu.be/62peQdQv4uo?si=93yIh_aK8erJGs8P"),
            ("Zeher", "https://youtu.be/I-E17ozAQ7k?si=Z77dBFLEX85SLxKT"),
            ("Hum Safar Ost", "https://youtu.be/2OCjfBPfFgs?si=vGXBzoOgzf4TJpBq"),
            ("Mera Naam Yousaf Hai Ost", "https://youtu.be/eiDN3dcxvTs?si=79Eor13Usds9-5GC"),
            ("Hari Hari Ost", "https://youtu.be/vRgGhts_k9g?si=3LKwQ3AFvjBgVNM_")
        ],

        "Mixed": [
            ("Kho Gaye Hum Kahan", "https://youtu.be/vt4jX0iRgCg?si=msLkHVbSI18aT5Ve"),
            ("Aankhon Se Batana", "https://youtu.be/2vKMY75kvjI?si=ulNvKAND4ahwNgVw"),
            ("Tere liye by Atif Aslam", "https://youtu.be/oQaWXlsSW2c?si=UFtTVEl3LWguHlNX"),
            ("Aadat by Atif Aslam", "https://youtu.be/AKUk1v3rBvc?si=EGlC0VRGNSvI3fVR"),
            ("Dooron Dooron", "https://youtu.be/J1gkaSA5jb8?si=Xq3qrlM-1VYrMt3N")
        ]
    }

    def get_suggestion(self, mood):

        return "Here are some songs selected for your mood!"

    def show_songs(self, mood):

        song_list = self.songs.get(mood, [])

        if not song_list:
            print("No songs available for this mood.")
            return

        selected_songs = random.sample(
            song_list, min(3, len(song_list))
        )

        print("\n🎵 MUSIC RECOMMENDATIONS FOR YOU\n")

        for song, link in selected_songs:

            display(HTML(
                f'<p>🎧 <b>{escape(song)}</b> '
                f'<a href="{escape(link, quote=True)}" target="_blank">'
                f'▶ Listen on YouTube</a></p>'
            ))
  # 5. INTELLIGENT QUOTE SUGGESTION

import random

class QuoteSuggestion:

    quotes = {

        "Happy": {
            "Low": [
                "Appreciate the little things in life.",
                "Happiness lives in simple moments."
            ],
            "Moderate": [
                "Keep shining and spreading positivity.",
                "Enjoy every beautiful moment of life."
            ],
            "High": [
                "Let your happiness inspire the world.",
                "Your positive energy can brighten every day."
            ]
        },

        "Sad": {
            "Low": [
                "Be gentle with yourself today.",
                "Every feeling deserves understanding."
            ],
            "Moderate": [
                "Small steps are still progress.",
                "Give yourself time to feel better."
            ],
            "High": [
                "You don't have to face everything at once.",
                "Even difficult days deserve your patience and kindness."
            ]
        },

        "Stressed": {
            "Low": [
                "Take things one step at a time.",
                "A little pause can make a difference."
            ],
            "Moderate": [
                "Progress matters more than perfection.",
                "Focus on what you can control."
            ],
            "High": [
                "You don't have to figure everything out today.",
                "Pause, breathe and give yourself some space."
            ]
        },

        "Angry": {
            "Low": [
                "Choose peace whenever you can.",
                "A calm mind brings clarity."
            ],
            "Moderate": [
                "Pause before reacting.",
                "Understanding is stronger than reacting."
            ],
            "High": [
                "Give yourself space before making decisions.",
                "You can acknowledge your feelings without acting on them."
            ]
        },

        "Calm": {
            "Low": [
                "Enjoy the beauty of this moment.",
                "Peace begins with being present."
            ],
            "Moderate": [
                "Protect your peace and appreciate today.",
                "A peaceful mind is a beautiful strength."
            ],
            "High": [
                "Carry your inner peace through every moment.",
                "Let calmness guide your thoughts and actions."
            ]
        },

        "Tired": {
            "Low": [
                "Rest is also a part of progress.",
                "Take a moment to recharge."
            ],
            "Moderate": [
                "You deserve time for yourself.",
                "Go at your own comfortable pace."
            ],
            "High": [
                "You don't have to do everything at once.",
                "Give yourself permission to pause and rest."
            ]
        },

        "Mixed": {
            "Low": [
                "Every feeling has its own meaning.",
                "It's okay to feel different emotions."
            ],
            "Moderate": [
                "Understand your feelings one step at a time.",
                "Be patient with your changing emotions."
            ],
            "High": [
                "You don't need to understand everything immediately.",
                "Give yourself time and space to process your feelings."
            ]
        }
    }

    def __init__(self):
        self.last_quotes = {}

    def get_quote(self, mood, intensity):

        mood = mood.strip().title()

        if mood not in self.quotes:
            return "Be kind to yourself. Every day is a new beginning."

        if intensity not in range(1, 6):
            return "Please enter intensity between 1 and 5."

        if intensity <= 2:
            level = "Low"
        elif intensity == 3:
            level = "Moderate"
        else:
            level = "High"

        key = (mood, level)

        quote_list = self.quotes[mood][level]

        available_quotes = [
            q for q in quote_list
            if q != self.last_quotes.get(key)
        ]

        selected_quote = random.choice(available_quotes)

        self.last_quotes[key] = selected_quote

        return selected_quote

    def show_quote(self, mood, intensity):

        quote = self.get_quote(mood, intensity)

        display(HTML(f"""
        <div style="
            background: linear-gradient(135deg, #fff0f5, #f5eaff);
            padding: 25px;
            border-radius: 18px;
            border: 1px solid #ead5ee;
            text-align: center;
            margin: 15px 0;
        ">

            <div style="
                font-size: 17px;
                color: #a16b91;
                font-weight: bold;
                letter-spacing: 2px;
                margin-bottom: 18px;
            ">
                ✨ A LITTLE REMINDER FOR YOU ✨
            </div>

            <div style="
                font-family: Georgia, serif;
                font-size: 23px;
                font-weight: 900;
                color: #704568;
                line-height: 1.6;
                font-style: italic;
            ">
                ❝ {escape(quote)} ❞
            </div>

            <div style="
                font-size: 17px;
                margin-top: 18px;
            ">
                ♡ &nbsp; Take care of yourself &nbsp; ♡
            </div>

        </div>
        """))
  # 4. MAIN SUGGESTION ENGINE

class SuggestionEngine:

    def __init__(self):

        self.breathing = BreathingSuggestion()
        self.trigger = TriggerSuggestion()
        self.songs = SongSuggestion()
        self.quotes=QuoteSuggestion()

    def show_suggestions(self, mood, intensity, trigger):

        print("\n========== YOUR PERSONAL SUGGESTIONS ==========")

        # 1. Breathing Suggestion
        print("\n1. BREATHING EXERCISE\n")
        print(self.breathing.get_exercise(mood, intensity))

        # 2. Trigger Suggestion
        print("\n2. BASED ON YOUR TRIGGER\n")
        print(self.trigger.get_suggestion(trigger))

        # 3. Song Suggestion
        print("\n3. MUSIC RECOMMENDATIONS\n")
        self.songs.show_songs(mood)
        #Quote Suggestion
        print("\n4. DAILY QUOTE\n")
        self.quotes.show_quote(mood,intensity)

        print("\n===============================================")

# 11. MOOD JOURNAL
class MoodJournal:
    def __init__(self):
        self.manager = DataManager()
        self.notes = self.manager.load_data(self.manager.journal_file)

    def add_note(self, note):
        entry = {
            "date": date.today().isoformat(),
            "time": datetime.now().strftime("%H:%M:%S"),
            "note": note
        }
        self.notes.append(entry)
        self.manager.save_data(self.manager.journal_file, self.notes)
        print("Journal saved!")

    def show_notes(self):
        for item in self.notes:
            print("\nDate:", item["date"])
            print("Note:", item["note"])


# 12. MOOD REPORT
class MoodReport:

    def __init__(self, history):
        self.history = history

        # Soft Pastel Colors
        self.pastel_colors = [
            "#F4A7C3",  # Soft Pink
            "#A7D8F0",  # Sky Blue
            "#C8B6E8",  # Lavender
            "#FFD6A5",  # Peach
            "#B8E0D2",  # Mint Green
            "#F6C6D6"   # Baby Pink
        ]

        self.bg_color = "#FFF8FC"
        self.text_color = "#8E6B91"

    def get_week_records(self, start_date, end_date):
        records = []

        for item in self.history:
            entry_date = date.fromisoformat(item["date"])

            if start_date <= entry_date <= end_date:
                records.append(item)

        return records

    def weekly_comparison(self):

        today = date.today()
        this_start = today - timedelta(days=6)
        previous_start = today - timedelta(days=13)
        previous_end = today - timedelta(days=7)

        current = self.get_week_records(this_start, today)
        previous = self.get_week_records(previous_start, previous_end)

        moods = MoodCategory.get_moods()

        current_counts = []
        previous_counts = []

        for mood in moods:
            current_count = sum(
                1 for item in current if item["mood"] == mood
            )

            previous_count = sum(
                1 for item in previous if item["mood"] == mood
            )

            current_counts.append(current_count)
            previous_counts.append(previous_count)

        print("\nTHIS WEEK:", len(current))
        print("LAST WEEK:", len(previous))

        for i, mood in enumerate(moods):
            print(
                mood,
                "This week:", current_counts[i],
                "Previous week:", previous_counts[i]
            )

        x = range(len(moods))
        width = 0.35

        fig, ax = plt.subplots(figsize=(10, 5))

        fig.patch.set_facecolor(self.bg_color)
        ax.set_facecolor(self.bg_color)

        ax.bar(
            [i - width/2 for i in x],
            current_counts,
            width,
            label="This Week",
            color="#F4A7C3",
            edgecolor="white",
            linewidth=1.5
        )

        ax.bar(
            [i + width/2 for i in x],
            previous_counts,
            width,
            label="Previous Week",
            color="#A7D8F0",
            edgecolor="white",
            linewidth=1.5
        )

        ax.set_xticks(list(x))
        ax.set_xticklabels(moods, color=self.text_color)

        ax.set_ylabel(
            "Number of mood entries",
            color=self.text_color
        )

        ax.set_title(
            "Weekly Mood Comparison",
            color=self.text_color,
            fontsize=15,
            fontweight="bold",
            pad=15
        )

        ax.legend(frameon=False)

        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

        ax.spines["left"].set_color("#E8D8E8")
        ax.spines["bottom"].set_color("#E8D8E8")

        ax.tick_params(colors=self.text_color)

        ax.grid(axis="y", alpha=0.15)

        plt.tight_layout()
        plt.show()

    def mood_distribution(self):

        counts = {}

        for mood in MoodCategory.get_moods():
            counts[mood] = sum(
                1 for item in self.history
                if item["mood"] == mood
            )

        labels = []
        values = []

        for mood, count in counts.items():
            if count > 0:
                labels.append(mood)
                values.append(count)

        if not values:
            print("No mood records for chart.")
            return

        fig, ax = plt.subplots(figsize=(7, 7))

        fig.patch.set_facecolor(self.bg_color)
        ax.set_facecolor(self.bg_color)

        ax.pie(
            values,
            labels=labels,
            autopct="%1.1f%%",
            startangle=90,
            colors=self.pastel_colors[:len(values)],
            pctdistance=0.78,
            wedgeprops={
                "width": 0.4,
                "edgecolor": "white",
                "linewidth": 2
            },
            textprops={
                "color": self.text_color,
                "fontsize": 10
            }
        )

        ax.set_title(
            "Mood Distribution",
            color=self.text_color,
            fontsize=15,
            fontweight="bold",
            pad=15
        )

        plt.tight_layout()
        plt.show()

    def intensity_graph(self):

        today = date.today()
        start = today - timedelta(days=6)

        records = self.get_week_records(start, today)

        if not records:
            print("No weekly records available.")
            return

        averages = {}

        for item in records:
            mood = item["mood"]

            if mood not in averages:
                averages[mood] = []

            averages[mood].append(item["intensity"])

        labels = list(averages.keys())

        values = [
            sum(averages[mood]) / len(averages[mood])
            for mood in labels
        ]

        fig, ax = plt.subplots(figsize=(8, 5))

        fig.patch.set_facecolor(self.bg_color)
        ax.set_facecolor(self.bg_color)

        ax.bar(
            labels,
            values,
            color=self.pastel_colors[:len(labels)],
            edgecolor="white",
            linewidth=1.5,
            width=0.6
        )

        ax.set_ylim(0, 5)

        ax.set_ylabel(
            "Average intensity (1-5)",
            color=self.text_color
        )

        ax.set_title(
            "Weekly Mood Intensity",
            color=self.text_color,
            fontsize=15,
            fontweight="bold",
            pad=15
        )

        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

        ax.spines["left"].set_color("#E8D8E8")
        ax.spines["bottom"].set_color("#E8D8E8")

        ax.tick_params(colors=self.text_color)

        ax.grid(axis="y", alpha=0.15)

        plt.tight_layout()
        plt.show()

# 13. MOOD INSIGHT
class MoodInsight:
    def __init__(self, history):
        self.history = history

    def generate_insights(self):
        if not self.history:
            print("No records for insights.")
            return

        mood_counts = {}
        trigger_counts = {}

        for item in self.history:
            mood = item["mood"]
            trigger = item["trigger"]
            mood_counts[mood] = mood_counts.get(mood, 0) + 1
            if trigger != "None":
                trigger_counts[trigger] = trigger_counts.get(trigger, 0) + 1

        most_common = max(mood_counts, key=mood_counts.get)

        print("\nYOUR MOOD INSIGHTS")
        print("Most recorded mood:", most_common)
        print("Total check-ins:", len(self.history))

        if trigger_counts:
            common_trigger = max(trigger_counts, key=trigger_counts.get)
            print("Most selected trigger:", common_trigger)


# MAIN PROGRAM
if False:
    mood_input = MoodInput()
    tracker = MoodTracker()
    journal = MoodJournal()
    suggestion = SuggestionEngine()

    print("\nWELCOME TO MochaMOOD")
    print("1. Select mood using button")
    print("2. Enter feelings using text")

    choice = input("Choose option: ")
    text = ""

    if choice == "1":
        print(MoodCategory.get_moods())
        selected = input("Select mood: ").title()
        mood = mood_input.button_input(selected)
        secondary = []
    elif choice == "2":
        text = input("How are you feeling? ")
        mood, secondary = mood_input.text_input(text)
    else:
        mood = "Invalid"
        secondary = []

    if mood in MoodCategory.get_moods() or mood == "Mixed":
        print("\nDetected Mood:", mood)
        if secondary:
            print("Other matching moods:", secondary)

        # Intensity input
        while True:
            try:
                intensity = int(input("Enter intensity (1-5): "))
                if 1 <= intensity <= 5:
                    break
                print("Enter a number between 1 and 5.")
            except ValueError:
                print("Please enter a valid number.")

        # Trigger input
        triggers = [
            "Studies", "Family", "Friends",
            "Workload", "Sleep", "Personal",
            "Other", "None"
        ]

        print("\nSelect your mood trigger:")
        print(triggers)
        trigger = input("Enter trigger: ").title()

        if trigger not in triggers:
            trigger = "Other"

        # Create mood entry
        entry = MoodEntry(mood, text, intensity, trigger)
        tracker.add_entry(entry)

        # Personalized suggestion
        print("\nYOUR RECOMMENDATION:")
        print(suggestion.show_suggestions(mood, intensity, trigger))

        # Journal
        note = input("\nWrite a daily reflection (Enter to skip): ")
        if note.strip():
            journal.add_note(note)

        # History
        print("\nMOOD HISTORY")
        tracker.show_history()

        # Calendar
        calendar_view = MoodCalendar()
        today = date.today()
        calendar_view.show_calendar(tracker.history, today.year, today.month)

        # Reports
        report = MoodReport(tracker.history)
        report.weekly_comparison()
        report.mood_distribution()
        report.intensity_graph()

        # Insights
        insight = MoodInsight(tracker.history)
        insight.generate_insights()

    else:
        print("Mood not identified. Please try again.")

