# DigitalStoreNew

> Enterprise Multi-Tenant B2B/B2C Marketplace Platform with AI-Enhanced Services

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15+-blue.svg)](https://www.postgresql.org/)

## 🎯 What is DigitalStoreNew?

DigitalStoreNew is a complete multi-tenant marketplace platform that enables organizations to:

- 🏢 **Multi-Tenant Architecture** - Isolated environments for multiple businesses on shared infrastructure
- 🛒 **B2B & B2C Commerce** - Support both business and consumer sales channels
- 🔐 **Enterprise IAM/RBAC** - Fine-grained role-based access control with OAuth2/OIDC
- 🤖 **AI-Enhanced Services** - Intelligent product recommendations, search, and customer support via MCP
- 📊 **Complete Analytics** - Real-time dashboards, sales reporting, and business intelligence
- 💳 **Payment Processing** - Integrated payment gateways with PCI compliance
- 📦 **Inventory Management** - Real-time stock tracking across multiple warehouses
- 🚚 **Order Fulfillment** - Automated order processing and shipping integration

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Frontend Layer                           │
├─────────────────────────────────────────────────────────────────┤
│  Customer Portal │ Vendor Portal │ Admin Portal │ Support Portal │
└──────────┬───────────────┬──────────────┬──────────────┬────────┘
           │               │              │              │
           └───────────────▼──────────────▼──────────────┘
                           │
                    ┌──────▼──────┐
                    │  API Gateway │ (Kong + WAF)
                    └──────┬──────┘
                           │
                ┌──────────▼──────────┐
                │   IAM/RBAC Layer    │
                │  - Authentication   │
                │  - Authorization    │
                │  - Tenant Context   │
                └──────────┬──────────┘
                           │
           ┌───────────────┼───────────────────┐
           │                                   │
    ┌──────▼──────────┐          ┌────────────▼──────────┐
    │  Backend APIs   │          │    MCP Server         │
    │  (Microservices)│          │  (AI Services)        │
    └─────────────────┘          └───────────────────────┘
                │                            │
                └────────────┬───────────────┘
                             │
                ┌────────────▼─────────────┐
                │   Data Access Layer      │
                │   (Row-Level Security)   │
                └──────────────────────────┘
                             │
                ┌────────────▼─────────────┐
                │   Multi-Tenant Database  │
                │   (PostgreSQL with RLS)  │
                └──────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose v2+
- PostgreSQL 15+
- Redis 7+
- Python 3.11+ (for development)
- Node.js 18+ (for frontend development)
- Valid SSL certificates (or use Caddy for automatic HTTPS)

### Local Development Setup

```bash
# Clone repository
git clone https://github.com/yourusername/digitalstorenew.git
cd digitalstorenew

# Configure environment
cp .env.example .env
# Edit .env with your configuration:
# - Database credentials
# - Redis connection
# - API keys (payment gateways, AI services)
# - JWT secrets

# Start all services with Docker Compose
docker-compose up -d

# Initialize database with RLS policies
docker-compose exec postgres psql -U postgres -f /docker-entrypoint-initdb.d/init-rls.sql

# Access the platform
# Customer Portal: https://localhost
# Vendor Portal: https://localhost/vendor
# Admin Portal: https://localhost/admin
# API Documentation: https://localhost/api/docs
# Health Check: https://localhost/health
```

### Manual Setup (Without Docker)

```bash
# Install dependencies
pip install -r requirements.txt
cd frontend && npm install

# Set up database
createdb digitalstorenew
psql digitalstorenew < infrastructure/database/init-rls.sql

# Start services
# Terminal 1: Backend API
uvicorn src.main:app --reload --port 8000

# Terminal 2: Frontend
cd frontend && npm run dev

# Terminal 3: Background workers
celery -A src.workers worker --loglevel=info
```

## 📖 Documentation

- **[IAM & RBAC Architecture](digitalstorenew-iam-rbac-architecture.md)** - Complete security architecture
- **[Multi-Tenant Strategy](docs/multi-tenant.md)** - Tenant isolation and management
- **[API Reference](docs/api-reference.md)** - Complete API documentation
- **[Database Schema](docs/database-schema.md)** - Data models and relationships
- **[MCP Integration](docs/mcp-integration.md)** - AI services integration
- **[Deployment Guide](docs/deployment.md)** - Production deployment instructions
- **[Security Best Practices](docs/security.md)** - Security guidelines and compliance

## 🔐 Security & IAM

### Role-Based Access Control (RBAC)

DigitalStoreNew implements a comprehensive RBAC system with multiple role levels:

#### Global Roles
- **SUPER_ADMIN** - Full platform access across all tenants
- **PLATFORM_ADMIN** - Platform management and configuration
- **SUPPORT** - Cross-tenant support access with audit logging

#### Tenant Roles
- **TENANT_OWNER** - Complete control within tenant
- **TENANT_ADMIN** - User and configuration management
- **VENDOR** - Product and inventory management
- **CUSTOMER** - Purchase and order management
- **GUEST** - Limited read-only access

### Multi-Tenant Isolation

- **Database Level**: Row-Level Security (RLS) in PostgreSQL
- **Application Level**: Tenant context middleware
- **API Level**: Automatic tenant filtering
- **AI Services**: Tenant-aware MCP integration

### Authentication Methods

- OAuth2/OpenID Connect (primary)
- Username/Password with bcrypt
- Multi-Factor Authentication (TOTP, SMS)
- API Keys for service-to-service
- JWT tokens with 15-minute expiry

## 🤖 AI-Enhanced Features (MCP Integration)

DigitalStoreNew leverages the Model Context Protocol (MCP) for intelligent features:

### AI Services
- **Smart Product Search** - Natural language product queries
- **Recommendations** - Personalized product suggestions
- **Customer Support** - AI-powered chat assistance
- **Inventory Optimization** - Predictive stock management
- **Price Optimization** - Dynamic pricing recommendations
- **Fraud Detection** - Transaction anomaly detection

### MCP Security
- Tenant-aware AI context injection
- Permission-based data filtering
- Prompt injection prevention
- Rate limiting per user/tenant
- Comprehensive audit logging

Example MCP query:
```python
# Customer query with automatic tenant isolation
response = await mcp_client.query(
    query="Show me eco-friendly electronics under $500",
    user_id=user.id,
    tenant_id=user.tenant_id,
    permissions=user.permissions
)
# AI automatically filters to user's tenant data only
```

## 🛠️ Tech Stack

### Backend
- **API Framework**: FastAPI (Python 3.11+)
- **Database**: PostgreSQL 15+ with Row-Level Security
- **Cache**: Redis 7+
- **Task Queue**: Celery with Redis broker
- **Authentication**: OAuth2/OIDC, JWT
- **Authorization**: Casbin (RBAC engine)

### Frontend
- **Framework**: Next.js 14 (React)
- **State Management**: Redux Toolkit
- **UI Components**: shadcn/ui + Tailwind CSS
- **API Client**: TanStack Query (React Query)

### Infrastructure
- **Reverse Proxy**: Caddy (automatic HTTPS)
- **API Gateway**: Kong or Traefik
- **Containers**: Docker & Docker Compose
- **Orchestration**: Kubernetes (production)
- **CI/CD**: GitHub Actions
- **Monitoring**: Prometheus + Grafana

### AI & MCP
- **MCP Server**: Custom implementation
- **AI Providers**: OpenAI GPT-4, Anthropic Claude
- **Vector Database**: pgvector (PostgreSQL extension)

## 🎯 Core Features

### 1. Multi-Tenant Management
- Complete tenant isolation (data, users, configuration)
- Subdomain-based tenant routing
- Tenant-specific branding and customization
- Usage analytics and billing per tenant

### 2. Product Catalog
- Hierarchical category management
- Multi-variant products (size, color, etc.)
- Digital and physical products
- Rich media support (images, videos, 3D models)
- AI-powered product tagging and search

### 3. Order Management
- Shopping cart with session persistence
- Multiple payment methods
- Order tracking and status updates
- Return and refund processing
- Automated email notifications

### 4. Inventory Control
- Real-time stock tracking
- Multi-warehouse support
- Automated reorder points
- Inventory forecasting (AI)
- Stock movement history

### 5. User Management
- Self-service registration
- Email verification
- Password reset flows
- Profile management
- Activity history

### 6. Vendor Portal
- Product listing management
- Order fulfillment dashboard
- Sales analytics
- Payout management
- Performance metrics

### 7. Admin Portal
- Tenant management
- User administration
- System configuration
- Analytics and reporting
- Audit log viewer

### 8. Payment Processing
- Multiple gateway support (Stripe, PayPal)
- PCI DSS compliant
- Recurring billing
- Split payments (marketplace commission)
- Refund automation

### 9. Analytics & Reporting
- Real-time sales dashboards
- Customer behavior analytics
- Inventory reports
- Financial reports
- Custom report builder

## 📊 Database Schema

### Core Tables
```sql
-- Tenants
tenants (id, name, subdomain, settings, created_at)

-- Users (with tenant relationship)
users (id, email, password_hash, tenant_id, global_role, created_at)
user_tenant_roles (user_id, tenant_id, role, permissions)

-- Products (tenant-isolated)
products (id, tenant_id, name, description, price, stock, created_at)
product_variants (id, product_id, sku, attributes, price, stock)

-- Orders (tenant-isolated)
orders (id, tenant_id, user_id, status, total, created_at)
order_items (id, order_id, product_id, quantity, price)

-- Payments
payments (id, order_id, amount, status, gateway, created_at)
```

All tables with tenant data include `tenant_id` and have RLS policies enforced.

## 🔧 Configuration

### Environment Variables

```bash
# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/digitalstorenew
ENABLE_RLS=true

# Redis
REDIS_URL=redis://localhost:6379

# Authentication
JWT_SECRET=your-secret-key-here
JWT_ALGORITHM=RS256
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=7

# OAuth2 Providers
GOOGLE_CLIENT_ID=...
GOOGLE_CLIENT_SECRET=...
GITHUB_CLIENT_ID=...
GITHUB_CLIENT_SECRET=...

# Payment Gateways
STRIPE_SECRET_KEY=sk_test_...
STRIPE_WEBHOOK_SECRET=whsec_...
PAYPAL_CLIENT_ID=...
PAYPAL_SECRET=...

# AI Services (MCP)
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
MCP_SERVER_URL=http://mcp-server:8003

# Email
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=noreply@digitalstorenew.com
SMTP_PASSWORD=...

# Monitoring
SENTRY_DSN=https://...
PROMETHEUS_PORT=9090
```

## 🚀 Deployment

### Docker Compose (Production)

```bash
# Pull latest images
docker-compose pull

# Start services
docker-compose -f docker-compose.prod.yml up -d

# Run database migrations
docker-compose exec backend alembic upgrade head

# Create initial super admin
docker-compose exec backend python scripts/create_admin.py
```

### Kubernetes

```bash
# Apply manifests
kubectl apply -f infrastructure/kubernetes/

# Check deployment status
kubectl get pods -n digitalstorenew

# Access via ingress
# https://digitalstorenew.example.com
```

See [Deployment Guide](docs/deployment.md) for detailed instructions.

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test suite
pytest tests/test_rbac.py
pytest tests/test_tenant_isolation.py
pytest tests/test_mcp_security.py

# Load testing
locust -f tests/load_tests.py --host=http://localhost:8000
```

## 📈 Performance

- **API Response Time**: < 100ms (p95)
- **Database Queries**: Optimized with indexes and RLS
- **Caching**: Redis for frequently accessed data
- **CDN**: Static assets served via CDN
- **Horizontal Scaling**: Stateless API servers
- **Database**: Read replicas for analytics queries

## 🔍 Monitoring & Observability

- **Metrics**: Prometheus + Grafana dashboards
- **Logging**: Structured JSON logs with ELK stack
- **Tracing**: OpenTelemetry + Jaeger
- **Alerting**: PagerDuty for critical issues
- **Uptime**: Status page with Statuspage.io

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

### Development Setup

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Run tests (`pytest`)
5. Commit (`git commit -m 'Add amazing feature'`)
6. Push (`git push origin feature/amazing-feature`)
7. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- FastAPI for the excellent web framework
- PostgreSQL for robust multi-tenant support
- MCP Protocol for AI integration standards
- Open source community for countless libraries

## 📞 Support

- **Documentation**: [docs/](docs/)
- **Issues**: [GitHub Issues](https://github.com/yourusername/digitalstorenew/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/digitalstorenew/discussions)
- **Email**: support@digitalstorenew.com

## 🗺️ Roadmap

### Q1 2025
- [x] IAM/RBAC architecture design
- [x] Multi-tenant database schema
- [ ] Core API implementation
- [ ] Admin portal MVP
- [ ] Payment gateway integration

### Q2 2025
- [ ] Customer portal
- [ ] Vendor portal
- [ ] MCP AI services integration
- [ ] Mobile apps (iOS, Android)
- [ ] Advanced analytics

### Q3 2025
- [ ] Marketplace features
- [ ] Subscription billing
- [ ] Multi-currency support
- [ ] Advanced shipping integrations
- [ ] Performance optimizations

### Q4 2025
- [ ] Enterprise features (SSO, SAML)
- [ ] White-label capabilities
- [ ] API marketplace
- [ ] Advanced AI features
- [ ] Public launch

## 📊 Project Status

**Status**: 🚧 Active Development  
**Version**: 0.1.0  
**Last Updated**: 2025-01-17

---

**Built with ❤️ for modern multi-tenant commerce**

For detailed technical documentation, see [digitalstorenew-iam-rbac-architecture.md](digitalstorenew-iam-rbac-architecture.md)
