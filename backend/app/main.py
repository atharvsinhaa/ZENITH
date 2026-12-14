import json
import pathlib
from contextlib import asynccontextmanager
from typing import Literal

import httpx
from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import llm, mood, safety, therapists
from .auth import current_user, issue_token
from .config import get_settings
from .db import AnonUser, Message, get_db, init_db
from .helplines import all_helplines

TOPICS = json.loads((pathlib.Path(__file__).parent / "content" / "topics.json").read_text())
TOPICS_BY_ID = {t["id"]: t for t in TOPICS}

@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(title="ZENITH API", version="1.0.0", lifespan=lifespan,
              description="Anonymous mental wellbeing companion: supportive chat, nearby professionals and learning.")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in get_settings().cors_origins.split(",")],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------- schemas ----------
AgeRange = Literal["13-17", "18-24", "25-34", "35-44", "45+"]


class StartIn(BaseModel):
    nickname: str = Field(min_length=1, max_length=40)
    age_range: AgeRange
    city: str | None = Field(default=None, max_length=80)
    consent: bool


class Profile(BaseModel):
    nickname: str
    age_range: str
    city: str | None


class StartOut(BaseModel):
    token: str
    profile: Profile


class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


class ChatMsg(BaseModel):
    role: str
    content: str
    mood: str | None = None
    flag: str | None = None


class ChatOut(BaseModel):
    reply: str
    mood: str | None
    mood_confidence: float
    crisis: bool
    suggest_help: bool


def _profile(u: AnonUser) -> Profile:
    return Profile(nickname=u.nickname, age_range=u.age_range, city=u.city)


# ---------- routes ----------
@app.get("/api/health")
def health():
    s = get_settings()
    return {"status": "ok", "ai": "gemini" if s.gemini_api_key else "demo", "mood_model": mood._model() is not None}


@app.post("/api/session", response_model=StartOut, status_code=201)
def start_session(body: StartIn, db: Session = Depends(get_db)):
    if not body.consent:
        raise HTTPException(400, "Please accept the terms to continue")
    user = AnonUser(nickname=body.nickname.strip(), age_range=body.age_range, city=(body.city or "").strip() or None)
    db.add(user)
    db.commit()
    return StartOut(token=issue_token(user.id), profile=_profile(user))


@app.get("/api/me", response_model=Profile)
def me(user: AnonUser = Depends(current_user)):
    return _profile(user)


@app.delete("/api/me", status_code=204)
def delete_me(user: AnonUser = Depends(current_user), db: Session = Depends(get_db)):
    """Delete the anonymous profile and every message. Nothing is kept."""
    db.delete(db.merge(user))
    db.commit()


@app.get("/api/chat", response_model=list[ChatMsg])
def history(user: AnonUser = Depends(current_user), db: Session = Depends(get_db)):
    rows = db.scalars(select(Message).where(Message.user_id == user.id).order_by(Message.created_at, Message.id))
    return [ChatMsg(role=m.role, content=m.content, mood=m.mood, flag=m.flag) for m in rows]


@app.post("/api/chat", response_model=ChatOut)
def chat(body: ChatIn, user: AnonUser = Depends(current_user), db: Session = Depends(get_db)):
    s = get_settings()
    text = body.message.strip()
    check = safety.check(text)
    m, conf = mood.predict(text)

    db.add(Message(user_id=user.id, role="user", content=text, mood=m,
                   flag="crisis" if check.crisis else ("support" if check.help_seeking else None)))
    db.commit()

    recent = list(db.scalars(
        select(Message).where(Message.user_id == user.id).order_by(Message.created_at.desc(), Message.id.desc())
        .limit(s.chat_history_turns * 2)
    ))[::-1]
    distressed_recently = sum(1 for r in recent[-8:] if r.role == "user" and r.mood == "distressed") >= 3

    if check.crisis:
        reply = safety.crisis_reply(user.nickname)
    else:
        ctx = f"Nickname: {user.nickname}. Age range: {user.age_range}. City: {user.city or 'not shared'}."
        reply = llm.reply([{"role": r.role, "content": r.content} for r in recent], ctx, m)

    suggest = check.crisis or check.help_seeking or distressed_recently
    db.add(Message(user_id=user.id, role="assistant", content=reply, flag="crisis" if check.crisis else None))
    db.commit()
    return ChatOut(reply=reply, mood=m, mood_confidence=round(conf, 2), crisis=check.crisis, suggest_help=suggest)


@app.get("/api/helplines")
def helplines():
    return all_helplines()


@app.get("/api/professionals")
def professionals(
    lat: float | None = Query(default=None, ge=-90, le=90),
    lon: float | None = Query(default=None, ge=-180, le=180),
    city: str | None = Query(default=None, max_length=80),
    radius_km: int = Query(default=10, ge=1, le=50),
):
    place = None
    try:
        if lat is None or lon is None:
            if not city:
                raise HTTPException(400, "Share your location or enter a city")
            g = therapists.geocode(city)
            if g is None:
                raise HTTPException(404, f"Couldn't find '{city}'. Try a nearby larger city.")
            lat, lon, place = g
        results = therapists.nearby(lat, lon, radius_km)
    except httpx.HTTPError:
        raise HTTPException(503, "The map service is busy. Please try again in a minute.")
    return {
        "center": {"lat": lat, "lon": lon, "place": place},
        "radius_km": radius_km,
        "results": results,
        "attribution": "© OpenStreetMap contributors",
        "note": "Listings come from OpenStreetMap. Always check a professional's qualifications "
                "(for example RCI registration for psychologists) before booking.",
        "helplines": all_helplines(),
    }


@app.get("/api/topics")
def topics():
    return [{k: t[k] for k in ("id", "title", "tagline")} for t in TOPICS]


@app.get("/api/topics/{topic_id}")
def topic(topic_id: str):
    t = TOPICS_BY_ID.get(topic_id)
    if t is None:
        raise HTTPException(404, "Topic not found")
    return t
