# 🎯 Universal Interview Coach

An AI-powered Socratic interview trainer built with **Groq API** (LLaMA 3.3 70B), **FastAPI**, **SQLAlchemy**, and a single-file `index.html` frontend. No frameworks, no build tools, just run and go.

> The coach never gives you answers. It asks questions that make you think just like a real senior engineer would.

---

## ✨ Features

- **3 Interview Rounds** Behavioral (STAR method), Technical (DSA & algorithms), System Design (architecture & scalability)
- **Socratic Method**: The AI probes your reasoning with follow-up questions, never spoon-feeds answers
- **Multi-language Support**: Switch between 🌐 English, ES Español, TR Türkçe, HI हिन्दी, FR Français from the UI
- **Session Persistence**: All sessions and messages are stored in SQLite via SQLAlchemy
- **End-of-session Feedback**: Scored breakdown (1–10) across communication, depth, and realism
- **Quick-tip Chips**: One-click shortcuts for "Harder follow-up", "Need a hint", "New question", "End & get feedback."
- **Clean Dark UI**: Editorial design with DM Serif Display typography and amber accents

---

## 📁 Project Structure

```
interview_coach/
├── main.py              # FastAPI app — routes, Groq integration, session logic
├── models.py            # SQLAlchemy models (Sessions + Messages tables)
├── index.html           # Frontend UI (served directly by FastAPI at /)
├── requirements.txt     # Python dependencies
├── .env                 # Your Groq API key (never commit this)
├── .gitignore           # Excludes .env, __pycache__, *.db
└── README.md
```

---

## 🚀 Setup & Run

### 1. Clone or download the project

```bash
cd interview_coach
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

> **Note:** If you get a `proxies` TypeError on startup, fix it with:
> ```bash
> pip install httpx==0.27.0
> ```

### 3. Add your Groq API key

Open the `.env` file and replace the placeholder:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Get your free key at [console.groq.com](https://console.groq.com)

### 4. Start the server

```bash
python main.py
```

Or with uvicorn directly:

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 5. Open your browser

```
http://localhost:8000
```

---

## 🎮 How to Use

1. **Select a language** from the dropdown in the top-right corner (before starting a session)
2. **Choose a round** by clicking one of the three cards, or type a job role in the input field
3. **Answer the coach's questions** as if you're in a real interview — be specific and think out loud
4. **Use the quick-tip chips** at the top of the chat for shortcuts:
   - `Harder follow-up`: ask the coach to push you more
   - `Need a hint`: if you're stuck after several tries
   - `New question`: move to a different topic
   - `End & get feedback`: finish the session and get your score
5. **Type "end session"** or **"give feedback"** anytime to get your structured performance review

---

## 🔌 API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/api/sessions` | Start a new interview session |
| `POST` | `/api/chat` | Send a message, receive coach reply |
| `GET` | `/api/sessions/{id}/history` | Get full message history for a session |
| `GET` | `/api/sessions` | List the 20 most recent sessions |

### Example — Start a session

```bash
curl -X POST http://localhost:8000/api/sessions \
  -H "Content-Type: application/json" \
  -d '{"round_type": "Technical / Second Round", "job_role": "Backend Engineer", "language": "Respond in English."}'
```

### Example — Send a message

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"session_id": "your-session-uuid", "content": "I would use a linked list here because..."}'
```

---

## 🤖 Model

Default model: `llama-3.3-70b-versatile` via Groq (fast, free tier available).

To swap models, edit `GROQ_MODEL` in `main.py`:

```python
GROQ_MODEL = "mixtral-8x7b-32768"       # alternative
GROQ_MODEL = "llama-3.1-8b-instant"     # faster, lighter
```

---

## 💾 Database

SQLite (`interview_coach.db`) is auto-created on first run — no setup needed.

| Table | Description |
|-------|-------------|
| `sessions` | One row per interview session — round type, job role, score, feedback, timestamps |
| `messages` | All messages (user + assistant) linked by `session_id` |

---

## 🌐 Multi-language Support

Select your language **before** starting a session. The language instruction is sent to the model as part of the system context. The entire coaching session, including follow-up questions and final feedback, will be in the selected language.

| Code | Language |
|------|----------|
| EN | English |
| ES | Español |
| TR | Türkçe |
| HI | हिन्दी |
| FR | Français |

---

## 🛠 Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | FastAPI + Uvicorn |
| AI | Groq API — LLaMA 3.3 70B |
| Database | SQLite + SQLAlchemy ORM |
| Frontend | Vanilla HTML/CSS/JS (zero dependencies) |
| Config | python-dotenv (.env file) |

---

## 🔒 Security Notes

- Your `GROQ_API_KEY` lives only in `.env` — it is never exposed to the frontend
- `.env` is listed in `.gitignore` — it will never be accidentally committed
- The frontend calls your local FastAPI server only (`/api/...`) — no direct API calls from the browser

---

## 📄 License
- MIT free to use, modify, and distribute.
```
Copyright (c) 2026 Socratic Math Tutor

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including, without limitation, the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES, OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT, OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
