# Architecture Update: Docker + Caddy

## Overview

The AI DevOps Agents architecture has been updated to focus on Docker-based deployments with Caddy as the reverse proxy, removing Kubernetes complexity for a simpler, more practical deployment model.

## Key Changes

### 1. Reverse Proxy: Caddy Instead of Nginx/Kubernetes Ingress

**Why Caddy?**
- **Automatic HTTPS**: Zero-configuration SSL/TLS certificates from Let's Encrypt
- **HTTP/3 Support**: Modern protocol support out of the box
- **Simpler Configuration**: JSON/Caddyfile vs complex Nginx configs
- **Built-in Load Balancing**: Round-robin with health checks
- **WebSocket Support**: No additional configuration needed
- **Rate Limiting**: Built-in with simple syntax

**Features Included:**
- Automatic HTTPS certificate acquisition and renewal
- HTTP → HTTPS redirects
- Security headers (HSTS, X-Frame-Options, CSP)
- Rate limiting (100 req/min general, 20 req/min for tasks)
- WebSocket support for real-time updates
- Health checks with circuit breakers
- Gzip compression for static files

### 2. Deployment Model: Docker Compose Instead of Kubernetes

**Why Docker Compose?**
- **Simplicity**: Most teams don't need Kubernetes complexity
- **Faster Setup**: Deploy in minutes, not hours
- **Lower Resource Usage**: No k8s control plane overhead
- **Easier Debugging**: Standard Docker commands
- **Local Development**: Same config for dev and prod

**Deployment Types:**
- **Development**: `docker-compose up -d`
- **Production**: `docker-compose --profile monitoring up -d`
- **Scaling**: `docker-compose up -d --scale agent-coordinator=3`

### 3. Network Architecture

```
Internet (80, 443)
        ↓
    Caddy (reverse proxy)
        ↓
Internal Network (172.28.0.0/16)
├── agent-coordinator:8000 (internal only)
├── git-operator:8001 (internal only)
├── redis:6379 (internal only)
└── postgres:5432 (internal only)
```

**Security Benefits:**
- Only Caddy exposes ports to the internet
- All services communicate on internal Docker network
- No direct external access to databases or APIs
- Caddy handles all SSL/TLS termination

### 4. Monitoring Stack (Optional)

Monitoring is now optional via Docker Compose profiles:

```bash
# Start without monitoring
docker-compose up -d

# Start with monitoring
docker-compose --profile monitoring up -d
```

**Includes:**
- Prometheus (metrics collection)
- Grafana (visualization)
- Pre-configured dashboards
- Alert rules

## Updated Documentation

### ARCHITECTURE.md
- Added Docker + Caddy deployment architecture diagram
- Removed Kubernetes section
- Added network architecture with IP ranges
- Updated technology choices table
- Added horizontal scaling instructions

### DEPLOYMENT.md  
- **Complete rewrite** focusing on Docker + Caddy
- Removed all Kubernetes manifests
- Added production deployment guide
- Added SSL/TLS configuration
- Added backup and restore procedures
- Added monitoring setup
- Added security hardening
- Added troubleshooting section

### README.md
- Updated Quick Start with Caddy endpoints
- Added Caddy to tech stack
- Updated access URLs to use https://localhost

## Migration Path

### For Existing Users

If you're currently using the old Kubernetes setup:

1. **Export Your Data**
```bash
# Backup from Kubernetes
kubectl exec -n ai-agents deployment/postgres -- \
    pg_dump -U ai_agent ai_agents > backup.sql
```

2. **Deploy New Docker Setup**
```bash
cd /opt/ai-devops-agents
git pull
docker-compose up -d
```

3. **Import Your Data**
```bash
# Restore to Docker
cat backup.sql | docker-compose exec -T postgres \
    psql -U ai_agent ai_agents
```

### For New Users

Simply follow the Quick Start in README.md or the detailed guide in DEPLOYMENT.md.

## Performance Comparison

| Metric | Kubernetes | Docker + Caddy |
|--------|-----------|----------------|
| **Setup Time** | 2-4 hours | 15 minutes |
| **Memory Overhead** | ~2GB (control plane) | ~100MB |
| **CPU Overhead** | ~1 CPU | ~0.1 CPU |
| **Complexity** | High (k8s, ingress, etc.) | Low (docker, caddy) |
| **SSL Setup** | Manual (cert-manager) | Automatic |
| **Scaling** | HPA, manual | Docker scale command |
| **Cost (AWS)** | $150/month (EKS) | $20/month (EC2) |

## When to Use Kubernetes

You might still want Kubernetes if you:
- Already have a Kubernetes cluster
- Need advanced features (StatefulSets, Operators, etc.)
- Have dedicated DevOps team
- Run 50+ microservices
- Need multi-cloud portability
- Require advanced networking (service mesh, etc.)

For most users, Docker + Caddy is the better choice.

## Configuration Files

### docker-compose.yml
- Defines all services
- Includes Caddy configuration
- Sets up internal networking
- Configures health checks
- Defines resource limits

### Caddyfile
- Automatic HTTPS
- Route definitions
- Rate limiting rules
- Security headers
- WebSocket support

### Caddyfile.production
- Production-specific settings
- Custom domains
- Advanced security
- Performance optimizations

## Next Steps

1. **Try it locally**: `docker-compose up -d`
2. **Read DEPLOYMENT.md** for production setup
3. **Configure monitoring** with `--profile monitoring`
4. **Set up backups** using the provided scripts
5. **Scale horizontally** when needed

## Questions?

- Check DEPLOYMENT.md for detailed guides
- Review docker-compose.yml for configuration
- Inspect Caddyfile for routing rules
- Read Caddy documentation for advanced features

---

**Architecture Version**: 2.0.0
**Updated**: 2025-10-16
**Focus**: Simplicity, Security, Speed
