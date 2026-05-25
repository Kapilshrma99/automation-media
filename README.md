# YouTube Shorts Generator - Faceless AI

AI-powered YouTube Shorts generation with Telegram approval workflow and YouTube upload integration.

## ✨ Features

- 🤖 **AI Script Generation** - Uses OpenAI to generate engaging short scripts
- 🔊 **Text-to-Speech** - Generates voiceovers with multiple voices
- 📝 **Auto-Generated Subtitles** - Creates SRT subtitles automatically
- 🎬 **Video Generation** - Creates vertical 9:16 videos with backgrounds and effects
- 💬 **Telegram Integration** - Sends videos for approval via Telegram with interactive buttons
- 📤 **YouTube Upload** - Direct upload to YouTube (with approval workflow)
- 📊 **Dashboard** - Track all generated shorts and their status
- 🔄 **Regeneration** - Easily create new versions of any short

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose (recommended)
- Python 3.11+
- Node.js 18+
- ffmpeg

### Option 1: Docker Compose (Recommended)

```bash
# Clone repository
git clone https://github.com/yourusername/youtube-shorts-generator.git
cd youtube-shorts-generator

# Copy environment variables
cp .env.example .env

# Start all services
docker-compose up

# Access the app
# Frontend: http://localhost:5173
# API Docs: http://localhost:8000/docs
```

### Option 2: Local Development

#### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment variables
cp ../.env.example .env

# Run migrations
python -c "from app.database import init_db; init_db()"

# Start Redis (in another terminal)
redis-server

# Start Celery worker (in another terminal)
celery -A app.celery:celery_app worker --loglevel=info

# Start backend
uvicorn app.main:app --reload
```

#### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

## 📋 Project Structure

```
youtube-shorts-generator/
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI app
│   │   ├── config.py               # Configuration
│   │   ├── database.py             # Database setup
│   │   ├── models.py               # SQLAlchemy models
│   │   ├── schemas.py              # Pydantic schemas
│   │   ├── routes/
│   │   │   ├── videos.py           # Video endpoints
│   │   │   ├── telegram.py         # Telegram webhook
│   │   │   └── youtube.py          # YouTube upload
│   │   ├── services/
│   │   │   ├── ai_service.py       # Script generation
│   │   │   ├── tts_service.py      # Text-to-speech
│   │   │   ├── subtitle_service.py # Subtitle generation
│   │   │   ├── video_service.py    # Video generation
│   │   │   ├── telegram_service.py # Telegram bot
│   │   │   └── youtube_service.py  # YouTube API
│   │   └── workers/
│   │       └── tasks.py            # Celery tasks
│   ├── generated/                  # Generated files
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── GeneratePage.jsx    # Generate short form
│   │   │   ├── VideosPage.jsx      # Video list & management
│   │   │   └── VideoDetailPage.jsx # Video details
│   │   ├── components/
│   │   │   ├── VideoCard.jsx       # Video display
│   │   │   ├── Dashboard.jsx       # Dashboard stats
│   │   │   ├── GenerateVideoForm.jsx # Form component
│   │   │   └── UI.jsx              # UI utilities
│   │   ├── services/
│   │   │   └── api.js              # API client
│   │   ├── App.jsx                 # Main app
│   │   ├── main.jsx                # Entry point
│   │   └── index.css               # Tailwind CSS
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   └── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

## 🔧 Configuration

### Environment Variables

Copy `.env.example` to `.env` and configure:

```env
# API URLs
BACKEND_URL=http://localhost:8000
FRONTEND_URL=http://localhost:5173

# Database
DATABASE_URL=postgresql://user:password@localhost/youtube_shorts
# or SQLite (default): sqlite:///./videos.db

# Redis
REDIS_URL=redis://localhost:6379/0

# API Keys (get from respective services)
OPENAI_API_KEY=sk-...
GOOGLE_API_KEY=...
YOUTUBE_CLIENT_ID=...
YOUTUBE_CLIENT_SECRET=...

# Telegram Bot
TELEGRAM_BOT_TOKEN=...
TELEGRAM_CHAT_ID=...

# Debug
DEBUG=False
```

## 🎯 Workflow

1. **Generate**: User enters topic on Generate page
2. **Process**: Backend generates script, TTS, subtitles, and video
3. **Review**: Video sent to Telegram for approval
4. **Approve**: User approves/rejects/regenerates via Telegram buttons
5. **Upload**: Approved videos can be uploaded to YouTube
6. **Track**: Dashboard shows all shorts and their status

## 📱 API Endpoints

### Videos
- `POST /api/videos/generate` - Generate new short
- `GET /api/videos` - List all videos
- `GET /api/videos/{id}` - Get video details
- `POST /api/videos/{id}/approve` - Approve video
- `POST /api/videos/{id}/reject` - Reject video
- `POST /api/videos/{id}/regenerate` - Regenerate video

### YouTube
- `POST /api/youtube/upload/{id}` - Upload to YouTube

### Telegram
- `POST /api/telegram/webhook` - Telegram webhook

## 🔌 Integration Setup

### Telegram Bot

1. Create bot with BotFather: https://t.me/botfather
2. Get bot token
3. Set webhook in `.env`:
   ```env
   TELEGRAM_BOT_TOKEN=your_token
   TELEGRAM_CHAT_ID=your_chat_id
   ```

### YouTube API

1. Create project in Google Cloud Console
2. Enable YouTube Data API v3
3. Create OAuth 2.0 credentials
4. Add credentials to `.env`:
   ```env
   YOUTUBE_CLIENT_ID=...
   YOUTUBE_CLIENT_SECRET=...
   ```

### OpenAI API

1. Get API key from https://platform.openai.com
2. Add to `.env`:
   ```env
   OPENAI_API_KEY=sk-...
   ```

## 💾 Database Models

### Video
- `id`: Primary key
- `topic`: Video topic
- `tone`: Style (motivational, funny, educational, tech_news)
- `duration`: Length in seconds (15-60)
- `script`: Generated script
- `voice_file_path`: Audio file path
- `subtitle_file_path`: SRT file path
- `video_file_path`: MP4 file path
- `status`: pending, generated, sent_to_telegram, approved, rejected, uploaded, failed
- `youtube_video_id`: YouTube video ID after upload
- `current_version`: Version number for regenerations

### VideoVersion
- `id`: Primary key
- `video_id`: Reference to Video
- `script`: Script for this version
- `video_file_path`: Video file for this version
- `version_number`: Version number
- `created_at`: Creation timestamp

## 🛠️ Development

### Run Tests

```bash
cd backend
pytest
```

### Code Formatting

```bash
# Backend
cd backend
black app/

# Frontend
cd frontend
npm run format
```

### Linting

```bash
# Backend
flake8 app/

# Frontend
npm run lint
```

## 📊 Status Codes

- **Pending**: Video awaiting generation
- **Generated**: Video files created, waiting for user review
- **Sent to Telegram**: Video sent for approval
- **Approved**: User approved, ready to upload
- **Rejected**: User rejected the video
- **Uploaded**: Successfully uploaded to YouTube
- **Failed**: Error during processing

## 🚫 Limitations (MVP)

- AI script generation requires OpenAI API key (dummy fallback available)
- TTS requires external service (Google Cloud TTS, ElevenLabs, or dummy fallback)
- Video generation uses dummy backgrounds (set to colorful gradients)
- YouTube upload disabled by default - requires OAuth setup
- Celery worker required for background video generation

## 🔒 Security Notes

- Never commit `.env` file
- Use strong database passwords
- Implement rate limiting for production
- Validate all user inputs
- Use HTTPS in production
- Secure Telegram bot token

## 📝 License

MIT License - feel free to use and modify

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## 🆘 Troubleshooting

### Backend won't start
```bash
# Check Python version
python --version  # Should be 3.11+

# Check database connection
python -c "from app.database import SessionLocal; SessionLocal()"
```

### Video generation failing
- Check if ffmpeg is installed: `ffmpeg -version`
- Check generated/ directory exists and is writable
- Check Celery worker is running

### Frontend can't connect to backend
- Verify CORS settings in `backend/app/config.py`
- Check backend is running on correct port
- Check `.env` file has correct BACKEND_URL

## 📚 Resources

- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [React Docs](https://react.dev/)
- [Celery Docs](https://docs.celeryproject.org/)
- [SQLAlchemy Docs](https://docs.sqlalchemy.org/)
- [YouTube Data API](https://developers.google.com/youtube/v3)
- [Telegram Bot API](https://core.telegram.org/bots/api)

## 🎉 What's Next?

- [ ] Add more video templates and styles
- [ ] Implement batch generation
- [ ] Add scheduling for YouTube uploads
- [ ] Real-time video preview
- [ ] Analytics dashboard
- [ ] Multi-language support
- [ ] Watermark customization
- [ ] Music/sound effects library
- [ ] Team collaboration features
- [ ] Stripe integration for monetization

---

**Built with ❤️ for content creators**
