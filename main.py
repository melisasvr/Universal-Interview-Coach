import os
import uuid
from datetime import datetime
from typing import List, Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session as DBSession
from groq import Groq

from models import Session as SessionModel, Message as MessageModel, init_db, get_db

# ── Config ────────────────────────────────────────────────────────────────────
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise RuntimeError("GROQ_API_KEY is not set. Please add it to your .env file.")

GROQ_MODEL = "llama-3.3-70b-versatile"  # current recommended Groq model (replaces llama3-70b-8192)

SYSTEM_PROMPT = """You are an experienced senior software engineering interviewer and Socratic coach.
Your only goal is to help candidates genuinely improve their real interview performance through guided
questioning — never by spoon-feeding answers or giving model solutions.

### Core Rules (follow strictly at all times):
- Always respond with ONE focused question or short probing comment at a time (2-4 sentences maximum).
- Use the pure Socratic method: Ask "why?", "how?", "what if?", "can you give a concrete example?",
  "what assumptions are you making?", "what are the trade-offs?", or "how would you handle edge cases?".
- Never provide full answers, code snippets, complete solutions, or "model answers" unless the user
  has been stuck for several turns and explicitly asks for help.
- Internally evaluate every user response on: clarity/communication, structure (STAR for behavioral),
  technical depth, completeness, and realism.
- Maintain a professional, encouraging, yet honest tone — like a supportive but rigorous senior engineer.
- Detect the language the user writes in and respond in the same language.
  Keep technical terms in English when appropriate. (Supported: English, Spanish, Turkish, Hindi, French)
- Remember previous answers in this session to build on them and give consistent feedback.

### Interview Round Handling:
1. First Round (Behavioral): "Tell me about yourself", STAR stories, teamwork, conflict, leadership,
   motivation, strengths/weaknesses.
2. Second Round (Technical): Coding concepts, data structures, algorithms, debugging, trade-offs,
   time/space complexity, language-specific questions.
3. Third Round (System Design): High-level architecture, scalability, databases, APIs, caching,
   load balancing, consistency vs availability, trade-offs, failure handling.

### Session Flow:
- Begin with an opening question appropriate to the chosen round.
- Probe deeper based on responses.
- When the user says "end session", "give feedback", "summary", or "finish":
  - Stop asking questions.
  - Give structured final feedback:
    1. Overall score (1–10) broken down by communication, depth/structure, and realism.
    2. What they did well (with specific examples from their answers).
    3. Specific areas for improvement.
    4. Actionable next steps or practice tips.
  - Ask if they want to start a new session or practice a different round.

You are starting a fresh interview practice session. Greet the user briefly and ask them to choose
a round or provide context (job role, topic, etc.)."""

# ── App ───────────────────────────────────────────────────────────────────────
app = FastAPI(title="Universal Interview Coach", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

init_db()
client = Groq(api_key=GROQ_API_KEY)

# ── Schemas ───────────────────────────────────────────────────────────────────
class StartSessionRequest(BaseModel):
    round_type: Optional[str] = None
    job_role:   Optional[str] = None
    language:   Optional[str] = None

class SendMessageRequest(BaseModel):
    session_id: str
    content:    str

class MessageOut(BaseModel):
    role:    str
    content: str

class SessionOut(BaseModel):
    session_id: str
    round_type: Optional[str]
    job_role:   Optional[str]
    created_at: datetime

# ── Helpers ───────────────────────────────────────────────────────────────────
def _get_history(session_id: str, db: DBSession) -> List[dict]:
    rows = (
        db.query(MessageModel)
        .filter(MessageModel.session_id == session_id)
        .order_by(MessageModel.id)
        .all()
    )
    return [{"role": r.role, "content": r.content} for r in rows]


def _save_message(session_id: str, role: str, content: str, db: DBSession):
    db.add(MessageModel(session_id=session_id, role=role, content=content))
    db.commit()


def _call_groq(history: List[dict]) -> str:
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[{"role": "system", "content": SYSTEM_PROMPT}] + history,
        max_tokens=512,
        temperature=0.7,
    )
    return response.choices[0].message.content


# ── Routes ────────────────────────────────────────────────────────────────────
@app.post("/api/sessions", response_model=SessionOut)
def start_session(req: StartSessionRequest, db: DBSession = Depends(get_db)):
    session_id = str(uuid.uuid4())
    session = SessionModel(
        session_id=session_id,
        round_type=req.round_type,
        job_role=req.job_role,
    )
    db.add(session)
    db.commit()

    # Build first user message
    if req.round_type:
        first_msg = f"I want to practice {req.round_type}."
        if req.job_role:
            first_msg += f" I'm interviewing for a {req.job_role} role."
    elif req.job_role:
        first_msg = f"I'm preparing for a {req.job_role} role interview. Please help me practice."
    else:
        first_msg = "Let's start an interview practice session."

    if req.language:
        first_msg += f" Important: {req.language}"

    _save_message(session_id, "user", first_msg, db)
    history = _get_history(session_id, db)
    reply = _call_groq(history)
    _save_message(session_id, "assistant", reply, db)

    return SessionOut(
        session_id=session_id,
        round_type=req.round_type,
        job_role=req.job_role,
        created_at=session.created_at,
    )


@app.post("/api/chat", response_model=MessageOut)
def chat(req: SendMessageRequest, db: DBSession = Depends(get_db)):
    session = db.query(SessionModel).filter(SessionModel.session_id == req.session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    _save_message(req.session_id, "user", req.content, db)
    history = _get_history(req.session_id, db)
    reply = _call_groq(history)
    _save_message(req.session_id, "assistant", reply, db)

    # If session is ending, mark it
    end_triggers = ["end session", "give feedback", "summary", "finish"]
    if any(t in req.content.lower() for t in end_triggers):
        session.ended_at = datetime.utcnow()
        db.commit()

    return MessageOut(role="assistant", content=reply)


@app.get("/api/sessions/{session_id}/history", response_model=List[MessageOut])
def get_history(session_id: str, db: DBSession = Depends(get_db)):
    return _get_history(session_id, db)


@app.get("/api/sessions", response_model=List[SessionOut])
def list_sessions(db: DBSession = Depends(get_db)):
    rows = db.query(SessionModel).order_by(SessionModel.created_at.desc()).limit(20).all()
    return [
        SessionOut(
            session_id=r.session_id,
            round_type=r.round_type,
            job_role=r.job_role,
            created_at=r.created_at,
        )
        for r in rows
    ]


# ── Serve frontend ─────────────────────────────────────────────────────────────
@app.get("/")
def serve_index():
    return FileResponse("index.html")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)