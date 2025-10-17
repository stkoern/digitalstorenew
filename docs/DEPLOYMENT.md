# AI DevOps Agents - Deployment Guide

## Overview

This guide covers deploying the AI DevOps Agents system using Docker and Caddy reverse proxy. The system is designed for simplicity and can scale from single-server deployments to multi-node setups.

---

## 🚀 Quick Start (Local Development)

### Prerequisites
- Docker & Docker Compose v2+
- 8GB RAM minimum
- API keys (Anthropic Claude or OpenAI GPT)
- Domain name (optional, for production)

### Deploy Locally

```bash
# Clone repository
git clone https://github.com/yourusername/ai-devops-agents.git
cd ai-devops-agents

# Configure environment
cp .env.example .env

# Edit .env with your settings
nano .env

# Start all services
docker-compose up -d

# Verify deployment
curl https://localhost/health

# View logs
docker-compose logs -f agent-coordinator
```

### Access Points
- **API**: `https://localhost/api`
- **Documentation**: `https://localhost/docs`
- **Health Check**: `https://localhost/health`
- **Metrics**: `https://localhost/metrics` (requires auth)

---

## 🐳 Production Deployment

### Step 1: Server Setup

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Verify installation
docker --version
docker-compose --version
```

### Step 2: Clone and Configure

```bash
# Clone repository
cd /opt
sudo git clone https://github.com/yourusername/ai-devops-agents.git
cd ai-devops-agents

# Create production environment file
sudo cp .env.example .env
sudo nano .env
```

### Step 3: Environment Configuration

```bash
# .env for production
DOMAIN=agents.yourdomain.com
ADMIN_EMAIL=admin@yourdomain.com

# AI Provider (choose one)
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxx
# OPENAI_API_KEY=sk-xxxxxxxxxxxxx

# Database
POSTGRES_DB=ai_agents_prod
POSTGRES_USER=ai_agent_prod
POSTGRES_PASSWORD=CHANGE_THIS_STRONG_PASSWORD

# Git Integration
GIT_USER_NAME=AI Agent Bot
GIT_USER_EMAIL=ai-agent@yourdomain.com
GITHUB_TOKEN=ghp_xxxxxxxxxxxxx

# Project Path (where your code is)
PROJECT_PATH=/opt/your-project

# Security
LOG_LEVEL=info
ENABLE_SAFETY_CHECKS=true
```

### Step 4: Deploy Production Stack

```bash
# Start with monitoring profile
docker-compose --profile monitoring up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

### Step 5: DNS Configuration

Point your domain to your server's IP:

```
Type: A
Name: agents
Value: YOUR_SERVER_IP
TTL: 3600
```

Caddy will automatically:
- Obtain Let's Encrypt SSL certificate
- Configure HTTP → HTTPS redirect
- Enable HTTP/2 and HTTP/3

### Step 6: Verify Production Deployment

```bash
# Health check
curl https://agents.yourdomain.com/health

# API documentation
open https://agents.yourdomain.com/docs

# Check SSL certificate
curl -vI https://agents.yourdomain.com 2>&1 | grep -i "SSL certificate"
```

---

## 🔐 SSL/TLS Configuration

### Automatic HTTPS (Recommended)

Caddy handles this automatically! Just set your domain:

```bash
# In .env
DOMAIN=agents.yourdomain.com
ADMIN_EMAIL=admin@yourdomain.com
```

### Custom Certificate

If you have your own certificate:

```bash
# Create certificate directory
mkdir -p ./certs

# Copy your certificates
cp your-cert.pem ./certs/cert.pem
cp your-key.pem ./certs/key.pem

# Update Caddyfile.production
```

```caddyfile
agents.yourdomain.com {
    tls /certs/cert.pem /certs/key.pem
    
    # ... rest of configuration
}
```

---

## 📈 Scaling Horizontally

### Scale Agent Coordinator

```bash
# Scale to 3 instances
docker-compose up -d --scale agent-coordinator=3

# Verify all instances are running
docker-compose ps agent-coordinator

# Check load balancing
for i in {1..10}; do
    curl -s https://agents.yourdomain.com/health | jq .hostname
done
```

Caddy automatically load balances across all instances using round-robin with health checks.

### Resource Limits

```yaml
# In docker-compose.yml
services:
  agent-coordinator:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 2G
        reservations:
          cpus: '0.5'
          memory: 512M
      replicas: 3
```

---

## 🔄 Updates and Rollbacks

### Update to Latest Version

```bash
# Pull latest changes
cd /opt/ai-devops-agents
git pull

# Rebuild images
docker-compose build

# Rolling update (zero downtime)
docker-compose up -d --no-deps --build agent-coordinator

# Verify new version
curl https://agents.yourdomain.com/api/v1/stats | jq .version
```

### Rollback

```bash
# View previous versions
git log --oneline -10

# Rollback to specific commit
git checkout <commit-hash>

# Rebuild and restart
docker-compose build
docker-compose up -d
```

---

## 💾 Backup and Restore

### Automated Backup Script

```bash
#!/bin/bash
# backup.sh

BACKUP_DIR=/opt/backups
DATE=$(date +%Y%m%d_%H%M%S)

# Create backup directory
mkdir -p $BACKUP_DIR

# Backup PostgreSQL database
docker-compose exec -T postgres pg_dump -U ai_agent_prod ai_agents_prod | \
    gzip > $BACKUP_DIR/postgres_$DATE.sql.gz

# Backup Redis data
docker-compose exec -T redis redis-cli SAVE
docker cp ai-agents-redis:/data/dump.rdb $BACKUP_DIR/redis_$DATE.rdb

# Backup configuration
tar -czf $BACKUP_DIR/config_$DATE.tar.gz \
    .env Caddyfile docker-compose.yml

# Keep only last 30 days
find $BACKUP_DIR -name "*.gz" -mtime +30 -delete
find $BACKUP_DIR -name "*.rdb" -mtime +30 -delete

echo "Backup completed: $DATE"
```

### Setup Automated Backups

```bash
# Make script executable
chmod +x /opt/ai-devops-agents/scripts/backup.sh

# Add to crontab (daily at 2 AM)
crontab -e

# Add line:
0 2 * * * /opt/ai-devops-agents/scripts/backup.sh >> /var/log/ai-agents-backup.log 2>&1
```

### Restore from Backup

```bash
# Stop services
docker-compose down

# Restore PostgreSQL
gunzip < /opt/backups/postgres_20250101_020000.sql.gz | \
    docker-compose exec -T postgres psql -U ai_agent_prod ai_agents_prod

# Restore Redis
docker cp /opt/backups/redis_20250101_020000.rdb ai-agents-redis:/data/dump.rdb
docker-compose restart redis

# Restore configuration
tar -xzf /opt/backups/config_20250101_020000.tar.gz

# Start services
docker-compose up -d
```

---

## 📊 Monitoring Setup

### Enable Monitoring Profile

```bash
# Start with Prometheus and Grafana
docker-compose --profile monitoring up -d

# Access Grafana
open https://agents.yourdomain.com/grafana

# Default credentials
# Username: admin
# Password: admin (change immediately)
```

### Configure Prometheus

```yaml
# infrastructure/monitoring/prometheus.yml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

scrape_configs:
  - job_name: 'agent-coordinator'
    static_configs:
      - targets: ['agent-coordinator:8000']
    metrics_path: '/metrics'
    
  - job_name: 'caddy'
    static_configs:
      - targets: ['caddy:2019']
    
  - job_name: 'redis'
    static_configs:
      - targets: ['redis:6379']
    
  - job_name: 'postgres'
    static_configs:
      - targets: ['postgres:5432']
```

### Key Metrics to Monitor

- **Agent Success Rate**: `agent_tasks_completed_total / agent_tasks_total`
- **Average Task Duration**: `agent_task_duration_seconds`
- **Queue Length**: `redis_queue_length`
- **API Response Time**: `http_request_duration_seconds`
- **Error Rate**: `http_requests_total{status=~"5.."}`

### Alerting Rules

```yaml
# infrastructure/monitoring/alerts.yml
groups:
  - name: ai_agents
    interval: 30s
    rules:
      - alert: HighErrorRate
        expr: rate(http_requests_total{status=~"5.."}[5m]) > 0.05
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High error rate detected"
          
      - alert: ServiceDown
        expr: up{job="agent-coordinator"} == 0
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "Agent Coordinator is down"
          
      - alert: HighQueueLength
        expr: redis_queue_length > 100
        for: 10m
        labels:
          severity: warning
        annotations:
          summary: "Task queue is backing up"
```

---

## 🔒 Security Hardening

### Firewall Configuration

```bash
# UFW firewall setup
sudo ufw default deny incoming
sudo ufw default allow outgoing

# Allow SSH
sudo ufw allow 22/tcp

# Allow HTTP/HTTPS (for Caddy)
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw allow 443/udp  # HTTP/3

# Enable firewall
sudo ufw enable
```

### Docker Security

```bash
# Run Docker daemon with user namespaces
sudo nano /etc/docker/daemon.json
```

```json
{
  "userns-remap": "default",
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  }
}
```

```bash
# Restart Docker
sudo systemctl restart docker
```

### Rate Limiting

Already configured in Caddyfile:
- 100 requests/minute for general API
- 20 requests/minute for task creation

### Authentication for Metrics

```caddyfile
# In Caddyfile
handle /metrics {
    basicauth {
        admin $2a$14$YOUR_BCRYPT_HASH
    }
    reverse_proxy agent-coordinator:8000
}
```

Generate bcrypt hash:

```bash
docker run --rm caddy:2-alpine \
    caddy hash-password --plaintext 'your-password'
```

---

## 🌐 Multi-Region Deployment

### Architecture

```
Region 1 (US-East)          Region 2 (EU-West)
┌──────────────────┐        ┌──────────────────┐
│  agents-us       │        │  agents-eu       │
│  172.28.0.0/16   │        │  172.29.0.0/16   │
└────────┬─────────┘        └────────┬─────────┘
         │                           │
         └──────────┬────────────────┘
                    │
            ┌───────▼────────┐
            │  Global DNS    │
            │  GeoDNS        │
            └────────────────┘
```

### Setup

Each region runs independently with:
- Local agent-coordinator instances
- Local Redis cache
- Shared PostgreSQL (with replication)

```yaml
# docker-compose.multi-region.yml
services:
  postgres:
    image: postgres:16-alpine
    environment:
      - POSTGRES_PRIMARY_HOST=postgres-us.yourdomain.com
      - POSTGRES_REPLICATION_MODE=replica
```

---

## 🔧 Troubleshooting

### Agent Coordinator Not Starting

```bash
# Check logs
docker-compose logs agent-coordinator

# Common issues:
# 1. Missing API keys
grep ANTHROPIC_API_KEY .env

# 2. Database connection failed
docker-compose exec agent-coordinator nc -zv postgres 5432

# 3. Out of memory
docker stats
```

### Caddy Certificate Issues

```bash
# Check Caddy logs
docker-compose logs caddy

# Verify DNS
nslookup agents.yourdomain.com

# Test with staging Let's Encrypt
# Edit Caddyfile: Add 'acme_ca https://acme-staging-v02.api.letsencrypt.org/directory'

# Clear Caddy data and retry
docker-compose down
docker volume rm ai-agents-caddy-data
docker-compose up -d
```

### High Memory Usage

```bash
# Check container stats
docker stats --no-stream

# Increase limits in docker-compose.yml
# Restart affected services
docker-compose up -d --force-recreate agent-coordinator
```

### Database Connection Pool Exhausted

```bash
# Increase max connections
docker-compose exec postgres psql -U ai_agent_prod -c "ALTER SYSTEM SET max_connections = 200;"

# Restart PostgreSQL
docker-compose restart postgres
```

---

## 📋 Deployment Checklist

### Pre-Deployment
- [ ] Domain configured and propagated
- [ ] Server secured (firewall, SSH keys)
- [ ] Docker and Docker Compose installed
- [ ] Environment variables configured
- [ ] API keys obtained and tested
- [ ] Backup strategy planned

### Deployment
- [ ] Repository cloned to /opt
- [ ] `.env` file configured
- [ ] Services started with `docker-compose up -d`
- [ ] SSL certificate obtained automatically
- [ ] Health checks passing
- [ ] Monitoring enabled

### Post-Deployment
- [ ] Backup script configured
- [ ] Cron jobs set up
- [ ] Monitoring alerts configured
- [ ] Documentation updated
- [ ] Team notified
- [ ] Load testing performed

---

## 📞 Support

### Log Locations

```bash
# Application logs
docker-compose logs -f agent-coordinator

# Caddy logs
docker-compose logs -f caddy

# System logs
journalctl -u docker -f
```

### Debug Mode

```bash
# Enable debug logging
echo "LOG_LEVEL=debug" >> .env

# Restart services
docker-compose restart agent-coordinator

# View debug logs
docker-compose logs -f agent-coordinator | grep DEBUG
```

### Getting Help

1. Check logs first
2. Review troubleshooting section
3. Search GitHub issues
4. Create detailed issue with:
   - Docker version
   - Compose version
   - Relevant logs
   - Configuration (sanitized)

---

**Version**: 2.0.0  
**Last Updated**: 2025-10-16  
**Deployment Method**: Docker + Caddy  
**Supports**: Single-server and multi-node setups
