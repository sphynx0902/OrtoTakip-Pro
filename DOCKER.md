# Docker Deployment Guide

## 🐳 Quick Start

### Build the Docker Image

```bash
docker build -t ortotakip-pro:latest .
```

### Run the Container

**Basic run:**
```bash
docker run -d \
  --name ortotakip \
  -p 5000:5000 \
  ortotakip-pro:latest
```

**Production run (with volume mounts):**
```bash
docker run -d \
  --name ortotakip \
  -p 5000:5000 \
  -v $(pwd)/data:/app/klinik_v3.db \
  -v $(pwd)/uploads:/app/static/uploads \
  -e SECRET_KEY="your-production-secret-key-here" \
  --restart unless-stopped \
  ortotakip-pro:latest
```

### Access the Application

Open browser: http://localhost:5000

## 📋 Environment Variables

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `SECRET_KEY` | Flask session encryption key | `gizli_anahtar_mülakat_için` | ⚠️ Change in production |
| `FLASK_ENV` | Flask environment | `production` | No |

## 🔧 Docker Commands

**View logs:**
```bash
docker logs -f ortotakip
```

**Stop container:**
```bash
docker stop ortotakip
```

**Remove container:**
```bash
docker rm ortotakip
```

**Enter container shell:**
```bash
docker exec -it ortotakip /bin/bash
```

## 🗂️ Volume Mounts (Recommended)

To persist data between container restarts:

1. **Database volume:**
   ```bash
   -v /host/path/to/db:/app/klinik_v3.db
   ```

2. **Uploads volume:**
   ```bash
   -v /host/path/to/uploads:/app/static/uploads
   ```

## 🏗️ Build Arguments

The Dockerfile uses layer caching optimization:
- Base image: `python:3.11-slim`
- Non-root user: `appuser` (UID 1000)
- WSGI server: Gunicorn (2 workers)

## 🔐 Security Notes

✅ **Implemented:**
- Non-root user execution
- No bytecode writing
- Health check endpoint
- Minimal base image (slim)

⚠️ **Production checklist:**
- [ ] Change `SECRET_KEY` environment variable
- [ ] Use HTTPS reverse proxy (Nginx/Traefik)
- [ ] Mount volumes for persistent data
- [ ] Set up database backups
- [ ] Configure log aggregation
- [ ] Implement rate limiting

## 📊 Resource Limits

Add resource constraints for production:

```bash
docker run -d \
  --name ortotakip \
  --memory="512m" \
  --cpus="1.0" \
  -p 5000:5000 \
  ortotakip-pro:latest
```

## 🩺 Health Check

The container includes a built-in health check:
- Interval: 30 seconds
- Timeout: 10 seconds
- Retries: 3

Check health status:
```bash
docker inspect --format='{{.State.Health.Status}}' ortotakip
```
