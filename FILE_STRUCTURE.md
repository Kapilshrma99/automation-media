# Project File Structure & Descriptions

## 📂 Root Directory

```
faceless/
├── .env.example              # Basic environment variables template
├── .env.detailed             # Detailed environment variables with comments
├── .gitignore                # Git ignore for root
├── README.md                 # 📖 Comprehensive documentation
├── QUICK_START.md            # ⚡ 5-minute setup guide
├── COMPLETE.md               # 📋 Project completion summary
├── DEPLOYMENT.md             # 🚀 Production deployment guide
├── IMPLEMENTATION_SUMMARY.md # ✅ What's been built summary
├── docker-compose.yml        # 🐳 Multi-container orchestration
├── setup.sh                  # 🔧 Linux/Mac setup script
├── setup.bat                 # 🔧 Windows setup script
├── backend/                  # Backend application
└── frontend/                 # Frontend application
```

## 🏗️ Backend Structure

```
backend/
├── app/
│   ├── __init__.py           # Package marker
│   ├── main.py               # 🚀 FastAPI app entry point
│   ├── config.py             # ⚙️ Configuration & environment
│   ├── database.py           # 🗄️ Database setup (SQLAlchemy)
│   ├── models.py             # 📊 ORM models (Video, VideoVersion)
│   ├── schemas.py            # 📝 Pydantic request/response schemas
│   ├── celery.py             # 🔄 Celery configuration
│   │
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── videos.py         # 📹 Video CRUD endpoints
│   │   ├── telegram.py       # 💬 Telegram webhook
│   │   └── youtube.py        # ▶️ YouTube upload endpoint
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── ai_service.py     # 🤖 Script generation (OpenAI)
│   │   ├── tts_service.py    # 🔊 Text-to-speech generation
│   │   ├── subtitle_service.py # 📝 Subtitle generation (SRT)
│   │   ├── video_service.py  # 🎬 Video generation (MoviePy)
│   │   ├── telegram_service.py # 📲 Telegram bot API
│   │   └── youtube_service.py  # 🎥 YouTube API integration
│   │
│   └── workers/
│       ├── __init__.py
│       └── tasks.py          # ⚙️ Celery background tasks
│
├── generated/                # 📁 Generated videos storage
├── requirements.txt          # 📦 Python dependencies
├── Dockerfile                # 🐳 Docker container
├── .gitignore                # Git ignore rules
└── README.md                 # Backend documentation
```

## 🎨 Frontend Structure

```
frontend/
├── src/
│   ├── pages/
│   │   ├── __init__.js
│   │   ├── GeneratePage.jsx  # 🎬 Generate new shorts form
│   │   ├── VideosPage.jsx    # 📹 List and manage videos
│   │   └── VideoDetailPage.jsx # 👁️ Video details view
│   │
│   ├── components/
│   │   ├── __init__.js
│   │   ├── Dashboard.jsx     # 📊 Statistics dashboard
│   │   ├── GenerateVideoForm.jsx # 📝 Video generation form
│   │   ├── VideoCard.jsx     # 🎞️ Video display card
│   │   └── UI.jsx            # 🎨 Reusable UI components
│   │
│   ├── services/
│   │   ├── __init__.js
│   │   └── api.js            # 🔌 Backend API client
│   │
│   ├── App.jsx               # 📱 Main app component
│   ├── main.jsx              # 🚀 React entry point
│   └── index.css             # 🎨 Tailwind CSS styles
│
├── index.html                # 📄 HTML template
├── package.json              # 📦 Node dependencies
├── vite.config.js            # ⚙️ Vite build config
├── tailwind.config.js        # 🎨 Tailwind CSS config
├── postcss.config.js         # ✏️ PostCSS config
├── Dockerfile                # 🐳 Docker container
├── .gitignore                # Git ignore rules
└── README.md                 # Frontend documentation
```

---

## 📋 File Purpose Guide

### Backend Core Files

| File | Purpose | Lines |
|------|---------|-------|
| `main.py` | FastAPI app with CORS, routes, error handling | ~100 |
| `config.py` | Environment variables, paths, settings | ~50 |
| `database.py` | SQLAlchemy engine, session, initialization | ~30 |
| `models.py` | Video & VideoVersion ORM models | ~60 |
| `schemas.py` | Request/response Pydantic schemas | ~80 |
| `celery.py` | Celery configuration | ~20 |

### Backend Services

| File | Purpose | Lines |
|------|---------|-------|
| `ai_service.py` | Script generation (OpenAI + dummy) | ~100 |
| `tts_service.py` | Voiceover generation (TTS + dummy) | ~150 |
| `subtitle_service.py` | SRT subtitle generation | ~100 |
| `video_service.py` | Video creation with MoviePy | ~300 |
| `telegram_service.py` | Telegram bot integration | ~150 |
| `youtube_service.py` | YouTube API integration | ~100 |

### Backend Routes

| File | Purpose | Lines |
|------|---------|-------|
| `videos.py` | Video endpoints (CRUD, approve, reject) | ~200 |
| `telegram.py` | Telegram webhook handler | ~100 |
| `youtube.py` | YouTube upload trigger | ~50 |

### Backend Workers

| File | Purpose | Lines |
|------|---------|-------|
| `tasks.py` | Celery tasks (generate, upload) | ~200 |

### Frontend Pages

| File | Purpose | Lines |
|------|---------|-------|
| `GeneratePage.jsx` | Form for creating new shorts | ~70 |
| `VideosPage.jsx` | List videos with filtering, preview, upload | ~250 |
| `VideoDetailPage.jsx` | Detailed video view with history | ~120 |

### Frontend Components

| File | Purpose | Lines |
|------|---------|-------|
| `Dashboard.jsx` | Statistics cards display | ~40 |
| `GenerateVideoForm.jsx` | Reusable form with validation | ~80 |
| `VideoCard.jsx` | Video display with action buttons | ~90 |
| `UI.jsx` | Modal, Toast, Loading, Stats components | ~100 |

### Frontend Services

| File | Purpose | Lines |
|------|---------|-------|
| `api.js` | Axios API client with all endpoints | ~50 |

### Frontend Setup

| File | Purpose | Lines |
|------|---------|-------|
| `App.jsx` | Main app with routing and layout | ~120 |
| `main.jsx` | React entry point | ~10 |
| `index.css` | Tailwind CSS + custom utilities | ~100 |

---

## 🔑 Key Files to Understand

### Start Here
1. `README.md` - Overview and setup
2. `QUICK_START.md` - Fast setup (5 min)
3. `backend/app/main.py` - Backend structure
4. `frontend/src/App.jsx` - Frontend structure

### Then Study
1. `backend/app/routes/videos.py` - API design
2. `frontend/src/pages/GeneratePage.jsx` - UI pattern
3. `backend/app/workers/tasks.py` - Background jobs
4. `backend/app/services/` - Service layer pattern

### For Integration
1. `backend/app/config.py` - Environment setup
2. `backend/app/services/ai_service.py` - API integration example
3. `.env.example` - Configuration template

### For Deployment
1. `docker-compose.yml` - Container setup
2. `DEPLOYMENT.md` - Production guide
3. `backend/Dockerfile` - Backend container
4. `frontend/Dockerfile` - Frontend container

---

## 📊 Statistics

### Code Files
- Backend: 15 Python files (~2,500 lines)
- Frontend: 12 JavaScript files (~1,200 lines)
- Configuration: 6 files
- Scripts: 2 files

### Documentation
- 5 comprehensive markdown files
- ~3,000 lines of documentation
- Examples and troubleshooting included

### Dependencies
- Backend: ~15 major packages
- Frontend: ~5 major packages
- Docker: 5 service images

### Total Project Size
- Source code: ~3,700 lines
- Documentation: ~3,000 lines
- Configuration: ~200 lines
- **Total: ~6,900 lines**

---

## 🎯 File Relationships

```
Frontend
├── App.jsx (routes to)
│   ├── GeneratePage.jsx (uses)
│   │   └── GenerateVideoForm.jsx (calls)
│   │       └── api.js (makes requests to)
│   ├── VideosPage.jsx (uses)
│   │   ├── VideoCard.jsx (displays)
│   │   └── UI.jsx (modals, etc)
│   └── Dashboard.jsx (shows stats from)
│       └── api.js

Backend
├── main.py (includes routers)
│   ├── routes/videos.py (handles requests)
│   │   ├── models.py (queries)
│   │   ├── schemas.py (validates)
│   │   └── workers/tasks.py (starts)
│   ├── routes/telegram.py (webhook)
│   └── routes/youtube.py (upload)
│
├── workers/tasks.py (uses services)
│   ├── services/ai_service.py
│   ├── services/tts_service.py
│   ├── services/subtitle_service.py
│   ├── services/video_service.py
│   ├── services/telegram_service.py
│   └── services/youtube_service.py
│
└── database.py (connects to)
    └── models.py
```

---

## 🔄 Data Flow

```
User Input
    ↓
Frontend Form (GeneratePage.jsx)
    ↓
API Call (api.js: POST /videos/generate)
    ↓
Backend Endpoint (routes/videos.py)
    ↓
Create Video Record (models.py)
    ↓
Start Celery Task (workers/tasks.py)
    ↓
Task Execution
├─ Generate Script (ai_service.py)
├─ Generate Voiceover (tts_service.py)
├─ Generate Subtitles (subtitle_service.py)
├─ Generate Video (video_service.py)
└─ Send to Telegram (telegram_service.py)
    ↓
Update Database (models.py)
    ↓
Frontend Polling (api.js: GET /videos)
    ↓
Display Status (VideoCard.jsx, Dashboard.jsx)
    ↓
User Approves (Telegram or UI)
    ↓
Webhook/API Call (routes/telegram.py or routes/videos.py)
    ↓
Update Status (models.py)
    ↓
User Can Upload (routes/youtube.py)
    ↓
Upload Task (workers/tasks.py)
    ↓
YouTube Upload (youtube_service.py)
    ↓
Final Status Update (models.py)
    ↓
Display Result (Frontend)
```

---

## 🚀 Modification Guide

### To Add New API Endpoint
1. Add schema in `backend/app/schemas.py`
2. Add route in `backend/app/routes/*.py`
3. Add API call in `frontend/src/services/api.js`
4. Use in component: `import { videoAPI } from '@/services/api'`

### To Add New Service Integration
1. Create `backend/app/services/new_service.py`
2. Add dummy implementation with fallback
3. Import in `backend/app/workers/tasks.py`
4. Use in task function

### To Add New Frontend Page
1. Create `frontend/src/pages/NewPage.jsx`
2. Import in `frontend/src/App.jsx`
3. Add route: `<Route path="/new" element={<NewPage />} />`
4. Add nav link in sidebar

### To Add New Component
1. Create `frontend/src/components/NewComponent.jsx`
2. Export component
3. Import where needed
4. Use: `<NewComponent prop={value} />`

---

## 📚 Learning Path

For someone new to the codebase:

1. **Read** → `README.md` (15 min)
2. **Run** → `QUICK_START.md` (5 min)
3. **Explore** → OpenAPI docs at `http://localhost:8000/docs`
4. **Study** → `backend/app/routes/videos.py` (15 min)
5. **Study** → `frontend/src/App.jsx` (10 min)
6. **Trace** → One complete request through the system (30 min)
7. **Modify** → Change something small to understand flow (30 min)

---

## ✅ Checklist

- [ ] All backend services implemented
- [ ] All frontend pages created
- [ ] API endpoints working
- [ ] Database models defined
- [ ] Celery tasks configured
- [ ] Docker setup complete
- [ ] Documentation comprehensive
- [ ] Code well-commented
- [ ] Error handling in place
- [ ] Logging configured

---

**Total Files: 60+**
**Total Code: ~6,900 lines**
**Ready for: Development, Testing, Production**

---
