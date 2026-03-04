# Docker Compose Deployment Guide

## 🚀 Quick Start (3 Commands)

```bash
# 1. Copy environment file and configure
cp .env.example .env
nano .env  # Edit SECRET_KEY and other settings

# 2. Build and start services
docker-compose up --build -d

# 3. Access application
# Open browser: http://localhost:5000
```

## 📋 Prerequisites

- Docker Engine 20.10+
- Docker Compose 1.29+
- 512MB RAM minimum
- 2GB disk space minimum

## 🔧 Configuration

### Step 1: Environment Setup

Create `.env` file from example:

```bash
cp .env.example .env
```

**Generate a secure SECRET_KEY:**

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

Copy the output and paste it into `.env`:

```env
SECRET_KEY=your_generated_key_here
APP_PORT=5000
FLASK_ENV=production
```

### Step 2: Build and Run

**Start in detached mode (background):**
```bash
docker-compose up -d --build
```

**Start with logs visible:**
```bash
docker-compose up --build
```

### Step 3: Verify Deployment

**Check running containers:**
```bash
docker-compose ps
```

**View logs:**
```bash
docker-compose logs -f web
```

**Check health status:**
```bash
docker inspect ortotakip-web --format='{{.State.Health.Status}}'
```

## 📊 Service Architecture

```
┌─────────────────────────────────────┐
│  OrtoTakip Pro (Docker Compose)     │
├─────────────────────────────────────┤
│                                     │
│  ┌───────────────────────────────┐ │
│  │  Web Service (Flask+Gunicorn) │ │
│  │  Port: 5000                    │ │
│  │  - app.py (Flask application)  │ │
│  │  - Gunicorn WSGI server        │ │
│  │  - Health checks enabled       │ │
│  └───────────────────────────────┘ │
│            │                        │
│            ▼                        │
│  ┌───────────────────────────────┐ │
│  │  Volumes (Data Persistence)   │ │
│  │  - sqlite_data (database)     │ │
│  │  - uploads_data (files)       │ │
│  └───────────────────────────────┘ │
│                                     │
└─────────────────────────────────────┘
```

## 🗂️ Volume Management

### Inspect Volumes

```bash
# List all volumes
docker volume ls

# Inspect SQLite volume
docker volume inspect ortotakip-pro_sqlite_data

# Inspect uploads volume
docker volume inspect ortotakip-pro_uploads_data
```

### Backup Data

**Backup database:**
```bash
# Create backup directory
mkdir -p ./backups

# Copy database from container
docker cp ortotakip-web:/app/klinik_v3.db ./backups/klinik_v3_$(date +%Y%m%d).db
```

**Backup uploaded files:**
```bash
# Copy uploads directory
docker cp ortotakip-web:/app/static/uploads ./backups/uploads_$(date +%Y%m%d)
```

**Automated backup script:**
```bash
#!/bin/bash
# save as: backup.sh
BACKUP_DIR="./backups/$(date +%Y%m%d_%H%M%S)"
mkdir -p "$BACKUP_DIR"

docker cp ortotakip-web:/app/klinik_v3.db "$BACKUP_DIR/"
docker cp ortotakip-web:/app/static/uploads "$BACKUP_DIR/"

echo "Backup completed: $BACKUP_DIR"
```

### Restore Data

**Restore database:**
```bash
docker cp ./backups/klinik_v3_20250305.db ortotakip-web:/app/klinik_v3.db
docker-compose restart web
```

**Restore uploads:**
```bash
docker cp ./backups/uploads_20250305 ortotakip-web:/app/static/uploads
docker-compose restart web
```

## 🔄 Common Operations

### Start/Stop Services

```bash
# Start services
docker-compose start

# Stop services (keeps containers)
docker-compose stop

# Stop and remove containers
docker-compose down

# Stop and remove containers + volumes (⚠️ DATA LOSS)
docker-compose down -v
```

### View Logs

```bash
# Follow all logs
docker-compose logs -f

# Follow web service only
docker-compose logs -f web

# Last 100 lines
docker-compose logs --tail=100 web
```

### Restart Service

```bash
# Restart web service
docker-compose restart web

# Rebuild and restart
docker-compose up -d --build --force-recreate
```

### Access Container Shell

```bash
# Execute bash in running container
docker-compose exec web /bin/bash

# As root user (for troubleshooting)
docker-compose exec -u root web /bin/bash
```

### Scale Workers (Advanced)

Modify `docker-compose.yml` to add more Gunicorn workers:

```yaml
environment:
  - GUNICORN_WORKERS=4  # Increase from default 2
```

Or override CMD:
```yaml
command: gunicorn --bind 0.0.0.0:5000 --workers 4 app:app
```

## 🌐 Production Deployment

### With Nginx Reverse Proxy

Create `nginx.conf`:

```nginx
upstream ortotakip {
    server localhost:5000;
}

server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://ortotakip;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # Static files (optional optimization)
    location /static {
        proxy_pass http://ortotakip;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
}
```

### Docker Compose with Nginx

Create `docker-compose.prod.yml`:

```yaml
version: "3.9"

services:
  web:
    build: .
    expose:
      - "5000"
    environment:
      - SECRET_KEY=${SECRET_KEY}
      - FLASK_ENV=production
    volumes:
      - sqlite_data:/app/data
      - uploads_data:/app/static/uploads
    restart: unless-stopped
    networks:
      - ortotakip-network

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/conf.d/default.conf
      - ./certs:/etc/nginx/certs  # For SSL certificates
    depends_on:
      - web
    restart: unless-stopped
    networks:
      - ortotakip-network

volumes:
  sqlite_data:
  uploads_data:

networks:
  ortotakip-network:
```

Run with:
```bash
docker-compose -f docker-compose.prod.yml up -d
```

## 🔐 Security Checklist

Before going to production:

- [ ] Change `SECRET_KEY` in `.env` to a strong random value
- [ ] Set `FLASK_ENV=production` in `.env`
- [ ] Configure HTTPS with reverse proxy (Nginx + Let's Encrypt)
- [ ] Set up automated backups (database + uploads)
- [ ] Configure firewall rules (only allow 80/443)
- [ ] Enable Docker resource limits (CPU/memory)
- [ ] Set up log rotation
- [ ] Configure monitoring (health checks, alerts)
- [ ] Review and harden file permissions
- [ ] Implement rate limiting (via Nginx)

## 📈 Monitoring

### View Resource Usage

```bash
# Container stats
docker stats ortotakip-web

# Detailed resource usage
docker-compose top
```

### Health Check Status

```bash
# Check health
docker inspect ortotakip-web | grep -A 10 Health

# Watch health status
watch -n 5 'docker inspect ortotakip-web --format="{{.State.Health.Status}}"'
```

## 🐛 Troubleshooting

### Container Won't Start

```bash
# Check logs
docker-compose logs web

# Check if port is already in use
sudo netstat -tulpn | grep 5000

# Remove and rebuild
docker-compose down
docker-compose up --build
```

### Database Locked Error

```bash
# SQLite database is locked by another process
docker-compose restart web
```

### Permission Denied Errors

```bash
# Fix ownership (run as root)
docker-compose exec -u root web chown -R appuser:appuser /app/static/uploads
docker-compose restart web
```

### Reset Everything (⚠️ DATA LOSS)

```bash
# Stop and remove all
docker-compose down -v

# Remove images
docker rmi ortotakip-pro:latest

# Start fresh
docker-compose up --build -d
```

## 📞 Support

For issues or questions:
- Check logs: `docker-compose logs -f`
- Review health: `docker inspect ortotakip-web`
- Open GitHub issue with logs attached

## 🔗 Related Documentation

- [Docker Documentation](DOCKER.md) - Standalone Docker deployment
- [README](README.md) - Project overview and features
- [.env.example](.env.example) - Environment variables reference
