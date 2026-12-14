from app import llm


def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200 and r.json()["mood_model"] is True


def test_session_requires_consent(client):
    r = client.post("/api/session", json={"nickname": "A", "age_range": "18-24", "consent": False})
    assert r.status_code == 400


def test_session_rejects_bad_age(client):
    r = client.post("/api/session", json={"nickname": "A", "age_range": "99", "consent": True})
    assert r.status_code == 422


def test_me_and_auth(client, session):
    assert client.get("/api/me").status_code == 401
    assert client.get("/api/me", headers={"Authorization": "Bearer nope"}).status_code == 401
    assert client.get("/api/me", headers=session).json()["nickname"] == "Sky"


def test_chat_normal_uses_llm_and_stores(client, session, monkeypatch):
    seen = {}

    def fake_reply(history, context, mood):
        seen.update(history=history, context=context, mood=mood)
        return "That sounds hard. What's been on your mind?"

    monkeypatch.setattr(llm, "reply", fake_reply)
    r = client.post("/api/chat", json={"message": "I feel so alone lately and nothing helps"}, headers=session)
    body = r.json()
    assert r.status_code == 200
    assert body["reply"].startswith("That sounds hard")
    assert body["mood"] == "distressed" and body["crisis"] is False
    assert seen["history"][-1]["content"] == "I feel so alone lately and nothing helps"
    assert "Gurugram" in seen["context"]
    hist = client.get("/api/chat", headers=session).json()
    assert [m["role"] for m in hist] == ["user", "assistant"]


def test_crisis_never_calls_llm(client, session, monkeypatch):
    def boom(*a, **k):
        raise AssertionError("LLM must not be called for crisis messages")

    monkeypatch.setattr(llm, "reply", boom)
    r = client.post("/api/chat", json={"message": "I want to end my life"}, headers=session).json()
    assert r["crisis"] is True and r["suggest_help"] is True
    assert "14416" in r["reply"]


def test_help_seeking_suggests_professionals(client, session, monkeypatch):
    monkeypatch.setattr(llm, "reply", lambda *a: "ok")
    r = client.post("/api/chat", json={"message": "Can you help me find a therapist?"}, headers=session).json()
    assert r["suggest_help"] is True and r["crisis"] is False


def test_demo_mode_without_key(client, session):
    r = client.post("/api/chat", json={"message": "hello"}, headers=session).json()
    assert "demo mode" in r["reply"]


def test_delete_me_removes_everything(client, session, monkeypatch):
    monkeypatch.setattr(llm, "reply", lambda *a: "ok")
    client.post("/api/chat", json={"message": "hi"}, headers=session)
    assert client.delete("/api/me", headers=session).status_code == 204
    assert client.get("/api/me", headers=session).status_code == 401
    from app.db import Message, SessionLocal
    with SessionLocal() as db:
        assert db.query(Message).count() == 0


def test_topics(client):
    ids = [t["id"] for t in client.get("/api/topics").json()]
    assert {"anxiety", "depression", "ocd", "adhd"} <= set(ids)
    t = client.get("/api/topics/anxiety").json()
    assert t["signs"] and t["coping"] and t["sources"]
    assert client.get("/api/topics/nope").status_code == 404


def test_helplines(client):
    h = client.get("/api/helplines").json()
    assert h["crisis_lines"][0]["phone"] == "14416"
