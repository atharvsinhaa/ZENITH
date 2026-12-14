<p align="center"><img src=".github/banner.svg" width="100%" alt="ZENITH: AI-powered mental wellbeing, built for India" /></p>

# ZENITH

An anonymous mental wellbeing companion. People sign in with a nickname only, talk about how they feel with **Zen**, a supportive AI companion, learn about common mental health conditions, and find psychologists, psychiatrists and counselling centres near them when they need real help.

> ZENITH is not a medical service and does not diagnose. Anyone in crisis is shown free helplines immediately (Tele-MANAS **14416**, 24/7, India).

<p align="center"><img src="docs/screenshots/home.png" width="49%" alt="ZENITH home page" /> <img src="docs/screenshots/chat-safety.png" width="49%" alt="Chat showing the crisis safety response with helplines" /></p>

## Features

| | |
|---|---|
| **Anonymous sign-in** | Nickname, age range and (optional) city. No name, email or phone. Stateless JWT session; one click deletes the profile and every message. |
| **Supportive AI chat** | Google Gemini with a carefully scoped system prompt: validates feelings, asks one question at a time, offers evidence-based coping ideas, never diagnoses or discusses medication. Replies in English, Hindi or Hinglish. |
| **Mood-aware replies** | A scikit-learn classifier trained on GoEmotions reads each message as *distressed / frustrated / positive / neutral* and adjusts Zen's tone. |
| **Safety layer first** | Rule-based crisis detection (English + Hinglish) runs **before** the AI. Crisis messages never reach the model; they get a fixed, human-written reply with helplines. Repeated distress or help-seeking messages trigger a "find help near me" suggestion. |
| **Find help near you** | Searches OpenStreetMap (Overpass API) for psychotherapists, psychologists, psychiatrists and counselling centres within 5–50 km of the user's location or city, on an interactive Leaflet map with phone, website and directions. |
| **Learn** | Plain-language guides to anxiety, depression, stress and burnout, panic attacks, OCD, ADHD, PTSD and bipolar disorder: common signs, early signs, what helps and when to get help, with WHO/NIMH sources. |

## Architecture

```
React 19 + TypeScript (Vite)  ──/api──▶  FastAPI (Python)
  Home · Start · Chat · Find help · Learn      ├─ safety.py    crisis + help-seeking rules (runs first)
                                               ├─ mood.py      TF-IDF + logistic regression (GoEmotions)
                                               ├─ llm.py       Gemini (google-genai), demo fallback
                                               ├─ therapists.py Nominatim geocoding + Overpass search
                                               └─ SQLAlchemy ─▶ PostgreSQL (SQLite for local dev)
```

## Mood classifier

Trained in [`ml/mood_classifier.ipynb`](ml/mood_classifier.ipynb) on [GoEmotions](https://github.com/google-research/google-research/tree/master/goemotions) (58k Reddit comments, 27 emotions + neutral), grouped into 4 moods.

| Metric (held-out test set, 5,040 comments) | Score |
|---|---|
| Accuracy | **71.1%** |
| Macro F1 | **0.658** |

Word 1–2-grams + character 2–5-grams with TF-IDF, class-balanced logistic regression, trained on 45,027 single-mood comments. The model only adjusts tone; it never decides whether someone is in crisis.

## Run it locally

**Backend** (Python 3.11+)
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # add a free Gemini key from https://aistudio.google.com/apikey
uvicorn app.main:app --reload # http://localhost:8000/docs
```

**Frontend** (Node 20+)
```bash
cd frontend
npm install
npm run dev                   # http://localhost:5173
```

Without a `GEMINI_API_KEY` the chat runs in demo mode; everything else works.

**Docker** (PostgreSQL + API + web): `docker compose up --build`, then open http://localhost:8080.

**Tests**: `cd backend && pytest` (28 tests: safety rules, sessions, chat flow, crisis path never calling the AI, data deletion, map parsing).

## API

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/session` | Start an anonymous session, returns a JWT |
| GET / DELETE | `/api/me` | Read or permanently delete the anonymous profile |
| GET / POST | `/api/chat` | Chat history / send a message |
| GET | `/api/professionals?lat=&lon=` or `?city=` | Mental health professionals nearby |
| GET | `/api/helplines` | Crisis helplines |
| GET | `/api/topics`, `/api/topics/{id}` | Learning content |

## Responsible design

- Crisis language is handled by deterministic rules, not by the AI.
- No personally identifying data is collected; users can delete everything at any time.
- Professional listings come from OpenStreetMap, and users are told to verify qualifications (for example RCI registration for psychologists).
- Helpline numbers were checked in December 2026 and should be re-checked before each release.

## Credits

Map data © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors (ODbL). GoEmotions dataset © Google (CC BY 4.0). The original product vision is in [docs/VISION.md](docs/VISION.md).
