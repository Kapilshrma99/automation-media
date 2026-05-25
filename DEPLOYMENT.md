# YouTube Shorts Generator - Deployment Guide

Complete guide for deploying the YouTube Shorts Generator to production.

## 🚀 Pre-Deployment Checklist

- [ ] All API keys obtained (OpenAI, YouTube, Google Cloud, Telegram)
- [ ] Database planned (PostgreSQL recommended)
- [ ] Domain registered and DNS configured
- [ ] SSL certificate obtained
- [ ] Server provisioned (AWS, DigitalOcean, Heroku, etc.)
- [ ] Docker installed on server
- [ ] Environment variables configured
- [ ] Backups strategy planned
- [ ] Monitoring setup planned

## 📋 Environment Preparation

### 1. Production .env Configuration

Create `.env` with production values:

```env
# API
BACKEND_URL=https://api.yourdomain.com
FRONTEND_URL=https://yourdomain.com

# Database (PostgreSQL)
DATABASE_URL=postgresql://user:password@db-server:5432/youtube_shorts
# For encrypted connection:
# DATABASE_URL=postgresql+psycopg://user:password@db-server:5432/youtube_shorts?sslmode=require

# Redis (use managed service or self-hosted with password)
REDIS_URL=redis://:password@redis-server:6379/0

# API Keys
OPENAI_API_KEY=sk-proj-...
GOOGLE_API_KEY=...
YOUTUBE_CLIENT_ID=...
YOUTUBE_CLIENT_SECRET=...

# Telegram
TELEGRAM_BOT_TOKEN=...
TELEGRAM_CHAT_ID=...

# Settings
DEBUG=False
SECRET_KEY=your-secret-key-here-generate-with-openssl

# Logging
LOG_LEVEL=INFO
```

### 2. Generate Secret Key

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
# Use this value for SECRET_KEY in .env
```

## 🐳 Docker Production Setup

### 1. Optimize Docker Images

Update backend Dockerfile for production:

```dockerfile
# Multi-stage build
FROM python:3.11-slim as builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

FROM python:3.11-slim
WORKDIR /app
COPY --from=builder /root/.local /root/.local
ENV PATH=/root/.local/bin:$PATH
COPY app ./app
RUN mkdir -p generated
EXPOSE 8000
CMD ["gunicorn", "app.main:app", "-w", "4", "-b", "0.0.0.0:8000"]
```

### 2. Update docker-compose for Production

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: youtube_shorts
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: always
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 10s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    command: redis-server --requirepass ${REDIS_PASSWORD}
    volumes:
      - redis_data:/data
    restart: always

  backend:
    image: youtube-shorts:latest
    environment:
      DATABASE_URL: ${DATABASE_URL}
      REDIS_URL: ${REDIS_URL}
      DEBUG: False
    ports:
      - "8000:8000"
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    restart: always
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 2G

  celery:
    image: youtube-shorts:latest
    environment:
      DATABASE_URL: ${DATABASE_URL}
      REDIS_URL: ${REDIS_URL}
    command: celery -A app.celery:celery_app worker --loglevel=info --concurrency=4
    depends_on:
      - postgres
      - redis
    restart: always

  frontend:
    image: youtube-shorts-frontend:latest
    ports:
      - "3000:80"
    restart: always
```

## 🌐 Nginx Reverse Proxy Setup

### 1. Nginx Configuration

Create `/etc/nginx/sites-available/youtube-shorts`:

```nginx
upstream backend {
    server localhost:8000;
}

upstream frontend {
    server localhost:3000;
}

# Redirect HTTP to HTTPS
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;
    
    location /.well-known/acme-challenge/ {
        root /var/www/certbot;
    }
    
    location / {
        return 301 https://$server_name$request_uri;
    }
}

# HTTPS Server
server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;
    
    # SSL Certificates (Let's Encrypt)
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    
    # Security headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-XSS-Protection "1; mode=block" always;
    
    # Compression
    gzip on;
    gzip_types text/plain text/css text/javascript application/json application/javascript;
    gzip_min_length 1000;
    
    # Frontend
    location / {
        proxy_pass http://frontend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    # Backend API
    location /api/ {
        proxy_pass http://backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Increase timeouts for video generation
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }
    
    # Static files caching
    location ~* \.(jpg|jpeg|png|gif|ico|css|js)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
```

### 2. Enable Site

```bash
sudo ln -s /etc/nginx/sites-available/youtube-shorts /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### 3. SSL Certificate (Let's Encrypt)

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot certonly --nginx -d yourdomain.com -d www.yourdomain.com
sudo certbot renew --dry-run  # Test renewal
```

## 🚀 Deployment to Different Platforms

### AWS EC2

```bash
# Launch Ubuntu 20.04 LTS instance
# Security group: Allow 80, 443, 22

# Connect and setup
ssh -i key.pem ubuntu@instance.ip

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker ubuntu

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Clone repo and deploy
git clone https://github.com/yourusername/youtube-shorts-generator.git
cd youtube-shorts-generator
cp .env.example .env
nano .env  # Edit with production values

# Start services
docker-compose -f docker-compose.yml up -d

# Setup Nginx
sudo apt install nginx
# Follow Nginx setup above
```

### DigitalOcean App Platform

Create `app.yaml`:

```yaml
name: youtube-shorts
services:
- name: backend
  github:
    branch: main
    repo: yourusername/youtube-shorts-generator
    build_command: pip install -r backend/requirements.txt
  http_port: 8000
  env:
  - key: DATABASE_URL
    value: ${db.connection_string}
  - key: REDIS_URL
    value: ${redis.connection_string}

- name: frontend
  github:
    branch: main
    repo: yourusername/youtube-shorts-generator
    build_command: cd frontend && npm install && npm run build
    source_dir: frontend
  http_port: 3000

databases:
- name: db
  engine: PG
  version: '15'
  
- name: redis
  engine: REDIS
  version: '7'
```

### Heroku Deployment

```bash
# Install Heroku CLI
curl https://cli.heroku.com/install.sh | sh

# Login and create app
heroku login
heroku create youtube-shorts-app

# Add PostgreSQL add-on
heroku addons:create heroku-postgresql:standard-0

# Add Redis add-on
heroku addons:create heroku-redis:premium-0

# Set environment variables
heroku config:set OPENAI_API_KEY=sk-...
heroku config:set TELEGRAM_BOT_TOKEN=...

# Create Procfile
echo "web: gunicorn app.main:app -w 4 -b 0.0.0.0:\$PORT" > Procfile

# Deploy
git push heroku main

# View logs
heroku logs --tail
```

## 🔍 Monitoring & Logging

### 1. Application Monitoring

Install Sentry for error tracking:

```python
# In app/main.py
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration

sentry_sdk.init(
    dsn="https://...@....ingest.sentry.io/...",
    integrations=[FastApiIntegration()],
    traces_sample_rate=0.1,
    environment="production"
)
```

### 2. Structured Logging

```python
# In backend/app/main.py
import json_logging
import logging

json_logging.init_flask(app)
logger = logging.getLogger(__name__)

logger.info("Event", extra={
    "user_id": user_id,
    "video_id": video_id,
    "status": "generated"
})
```

### 3. Health Monitoring

Add to monitoring service (DataDog, New Relic, etc.):

```bash
# Monitor endpoints
curl -f http://yourdomain.com/health || exit 1

# Database checks
curl -f http://yourdomain.com/api/videos || exit 1

# Alert conditions
- CPU > 80% for 5 minutes
- Memory > 90%
- Error rate > 1%
- API response time > 5s
```

## 🔒 Security Hardening

### 1. Database Security

```bash
# Use strong passwords
# Use SSL connections
# Regular backups
# Automated backup to S3/Cloud Storage
```

### 2. API Security

```python
# Add rate limiting
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.post("/api/videos/generate")
@limiter.limit("10/hour")
async def generate_video(request: Request, ...):
    pass
```

### 3. Environment Security

```bash
# Never commit .env
# Use AWS Secrets Manager / Azure Key Vault
# Rotate API keys regularly
# Use service accounts with minimal permissions
# Enable MFA for admin access
```

## 📊 Performance Optimization

### 1. Database Indexing

```sql
-- Add indexes for frequent queries
CREATE INDEX idx_videos_status ON videos(status);
CREATE INDEX idx_videos_created_at ON videos(created_at DESC);
CREATE INDEX idx_videos_updated_at ON videos(updated_at DESC);
CREATE INDEX idx_video_versions_video_id ON video_versions(video_id);
```

### 2. Caching Strategy

```python
# Cache expensive operations
@app.get("/api/videos")
@cached(cache=RedisCache(redis_client), namespace="videos_list", ttl=300)
async def list_videos(skip: int = 0, limit: int = 20):
    pass
```

### 3. CDN for Video Delivery

```python
# Serve videos from CloudFront / Cloudflare
VIDEO_CDN_URL = "https://cdn.yourdomain.com"

video_url = f"{VIDEO_CDN_URL}/{video_id}/video.mp4"
```

## 🔄 Continuous Integration/Deployment

### GitHub Actions Workflow

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy to Production

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Build and push Docker images
      run: |
        docker build -t youtube-shorts:latest ./backend
        docker build -t youtube-shorts-frontend:latest ./frontend
        docker login -u ${{ secrets.DOCKER_USER }} -p ${{ secrets.DOCKER_PASS }}
        docker push youtube-shorts:latest
        docker push youtube-shorts-frontend:latest
    
    - name: Deploy to production
      run: |
        ssh -i ${{ secrets.SSH_KEY }} user@server "cd app && docker-compose pull && docker-compose up -d"
    
    - name: Run tests
      run: |
        pytest backend/tests/
```

## 🚨 Disaster Recovery

### 1. Database Backup

```bash
# Automated daily backups
0 2 * * * pg_dump youtube_shorts > /backups/youtube_shorts_$(date +\%Y\%m\%d).sql

# Backup to S3
0 3 * * * pg_dump youtube_shorts | gzip | aws s3 cp - s3://backups/youtube_shorts_$(date +\%Y\%m\%d).sql.gz
```

### 2. Restore Database

```bash
# From local backup
psql youtube_shorts < /backups/youtube_shorts_20240101.sql

# From S3
aws s3 cp s3://backups/youtube_shorts_20240101.sql.gz - | gunzip | psql youtube_shorts
```

## 📞 Support & Troubleshooting

### Common Production Issues

**High Memory Usage**
```bash
# Check Celery worker tasks
docker-compose exec celery celery -A app.celery:celery_app inspect active

# Reduce concurrency
docker-compose set celery environment CELERYD_CONCURRENCY=2
```

**Database Connection Pool Exhausted**
```python
# Increase pool size in config.py
engine = create_engine(
    DATABASE_URL,
    pool_size=20,
    max_overflow=40,
    pool_pre_ping=True
)
```

**Slow Video Generation**
```bash
# Scale Celery workers
docker-compose up -d --scale celery=3
```

---

**Remember**: Always test deployment in staging first! 🧪

Last updated: 2024
