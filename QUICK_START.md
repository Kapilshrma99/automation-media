# 🚀 YouTube Shorts Generator - QUICK START (5 Minutes)

## TL;DR - Get It Running

### With Docker (Easiest)

```bash
cd faceless
cp .env.example .env

# On Linux/Mac
chmod +x setup.sh && ./setup.sh

# On Windows
setup.bat
```

**Done!** Open:
- 🎨 Frontend: http://localhost:5173
- 📚 API Docs: http://localhost:8000/docs

### Without Docker

```bash
# Terminal 1: Backend
cd backend
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
uvicorn app.main:app --reload

# Terminal 2: Frontend
cd frontend
npm install
npm run dev

# Terminal 3: (Optional) Redis & Celery
redis-server
celery -A app.celery:celery_app worker --loglevel=info
```

---

## 🎮 Try It Out (No API Keys Needed!)

1. **Open Dashboard**: http://localhost:5173
2. **Click "Generate"** 
3. **Enter topic**: "How to be productive"
4. **Select**: Tone = Motivational, Duration = 30s
5. **Click "Generate Video"**
6. **Wait ~30 seconds** (dummy video generation)
7. **Go to "Videos"** page
8. **Video will appear** with status
9. **Preview** the generated dummy video

---

## 🔌 Add Real APIs (Optional)

### Telegram Bot (For Approvals)

```bash
# 1. Open Telegram and message @BotFather
# 2. Create bot: /newbot
# 3. Copy bot token
# 4. Get your chat ID: message @userinfobot
# 5. Update .env:
TELEGRAM_BOT_TOKEN=your_token_here
TELEGRAM_CHAT_ID=your_chat_id_here
```

### OpenAI (For Script Generation)

```bash
# 1. Go to https://platform.openai.com/api/keys
# 2. Create API key
# 3. Update .env:
OPENAI_API_KEY=sk-...
```

### Google Cloud (For Text-to-Speech)

```bash
# 1. Create Google Cloud project
# 2. Enable Text-to-Speech API
# 3. Create service account
# 4. Update .env:
GOOGLE_API_KEY=your_key_here
```

---

## 📂 Project Layout

```
faceless/
├── backend/          ← FastAPI server
├── frontend/         ← React app
├── docker-compose.yml← All services
└── .env.example      ← Copy to .env
```

**Key files:**
- Backend routes: `backend/app/routes/*.py`
- Frontend pages: `frontend/src/pages/*.jsx`
- Services: `backend/app/services/*.py`
- API client: `frontend/src/services/api.js`

---

## 🎯 Workflow

```
User Input → Backend API → AI/TTS/Video Service → Database
                ↓
         Celery Task Queue
                ↓
         Telegram Bot Notification
                ↓
         User Approves/Rejects
                ↓
         YouTube Upload (if approved)
```

---

## 🔄 API Examples

### Generate Video

```bash
curl -X POST "http://localhost:8000/api/videos/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "How to stay focused",
    "tone": "motivational",
    "duration": 30
  }'
```

### Get All Videos

```bash
curl "http://localhost:8000/api/videos"
```

### Approve Video

```bash
curl -X POST "http://localhost:8000/api/videos/1/approve"
```

### Full Docs

→ Visit http://localhost:8000/docs (Interactive API explorer)

---

## 🛠️ Common Tasks

### Clear Database

```bash
# With Docker
docker-compose down -v

# Without Docker
rm videos.db
```

### View Logs

```bash
# All services
docker-compose logs -f

# Just backend
docker-compose logs backend -f

# Just frontend
docker-compose logs frontend -f
```

### Restart Services

```bash
docker-compose restart
# or specific service
docker-compose restart backend
```

### Stop Everything

```bash
docker-compose down
```

---

## 📋 File Overview

| File | Purpose |
|------|---------|
| `backend/app/main.py` | FastAPI app entry |
| `backend/app/models.py` | Database schema |
| `backend/app/services/` | AI, TTS, Video generation |
| `backend/app/routes/` | API endpoints |
| `frontend/src/App.jsx` | Main React component |
| `frontend/src/pages/` | Dashboard, Generate, Videos |
| `frontend/src/services/api.js` | Backend API client |

---

## 🚨 Troubleshooting

### Port Already in Use

```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9  # Mac/Linux
netstat -ano | findstr :8000   # Windows (find PID, then taskkill)
```

### Docker Won't Start

```bash
docker-compose logs
docker system prune
docker-compose up --build
```

### Backend API Not Responding

```bash
curl http://localhost:8000/health
docker-compose restart backend
```

### Frontend Can't Connect to Backend

- Check backend is running: http://localhost:8000
- Check .env has BACKEND_URL=http://localhost:8000
- Check CORS in backend (should work by default)

---

## 🎓 Next Steps

1. ✅ Get it running (you're here!)
2. 📖 Read `README.md` for full docs
3. 🔌 Add API keys to `.env`
4. 🧪 Explore API at http://localhost:8000/docs
5. 💻 Modify code in `frontend/src/` and `backend/app/`
6. 🚀 Deploy with `DEPLOYMENT.md`

---

## 💡 Quick Tips

- **API Docs**: http://localhost:8000/docs (Swagger UI)
- **Dummy Mode**: Works without API keys!
- **Auto-Reload**: Backend and frontend auto-reload on code changes
- **Database**: Uses SQLite by default (videos.db)
- **Redis**: Required for Celery (starts automatically with Docker)

---

## 🎉 You're All Set!

Start generating YouTube Shorts 🎬

Questions? Check `README.md` or `COMPLETE.md` for detailed guides.

---

**Happy content creating! 🚀**
