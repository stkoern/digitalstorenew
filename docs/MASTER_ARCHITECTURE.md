# DigitalStoreNew - Master Architecture Document

## Executive Summary

This document provides a comprehensive overview of the DigitalStoreNew platform architecture, consolidating all architectural components, design decisions, and technical specifications. DigitalStoreNew is an enterprise-grade, multi-tenant digital marketplace platform built with security-first principles, AI integration, and modern cloud-native technologies.

---

## 📚 Architecture Documentation Structure

This master document serves as the central hub for all architectural documentation:

```
docs/
├── ARCHITECTURE.md                    ← High-level platform architecture
├── MASTER_ARCHITECTURE.md            ← This document (consolidated view)
│
├── architecture/                      ← Detailed component architectures
│   ├── digitalstorenew-iam-rbac-architecture.md
│   ├── digitalstorenew-mcp-architecture.md
│   ├── 01-mcp-architecture.md
│   ├── digitalstorenew-admin-portal-architecture.md
│   ├── digitalstorenew-cost-billing-payment-system_1.md
│   ├── digitalstorenew-keycloak-architecture.md
│   └── digitalstorenew-reporting-analytics-system.md
│
└── Other documentation files...
```

---

## 🎯 Platform Overview

### What is DigitalStoreNew?

DigitalStoreNew is a **multi-tenant SaaS marketplace platform** that enables businesses to:
- Launch their own branded digital storefronts
- Manage products, inventory, and orders
- Process payments securely
- Leverage AI for recommendations, support, and analytics
- Scale operations with enterprise-grade security
- Gain business insights through comprehensive reporting

### Key Differentiators

1. **True Multi-Tenancy** - Complete data isolation using PostgreSQL Row-Level Security
2. **Security-First Design** - IAM/RBAC at every layer, zero-trust architecture
3. **AI-Powered** - Model Context Protocol (MCP) integration for intelligent features
4. **Cloud-Native** - Containerized services, horizontal scalability, API-first design
5. **Compliance-Ready** - GDPR, PCI DSS, SOC 2 compliance built-in

---

## 🏛️ Architecture Pillars

### 1. Multi-Tenant Architecture
**Document**: [ARCHITECTURE.md](./ARCHITECTURE.md)

Complete tenant isolation at every level:
- **Database Layer**: PostgreSQL Row-Level Security (RLS) policies
- **Application Layer**: Tenant context injection middleware
- **API Layer**: JWT tokens with tenant claims
- **UI Layer**: Subdomain-based tenant resolution

**Key Features**:
- Single codebase, multiple tenants
- Zero cross-tenant data leakage
- Per-tenant configurations and settings
- Tenant-specific customization options

### 2. Identity & Access Management (IAM/RBAC)
**Document**: [architecture/digitalstorenew-iam-rbac-architecture.md](./architecture/digitalstorenew-iam-rbac-architecture.md)

Comprehensive security framework:
- **Authentication** (AuthN): OAuth2/OIDC, JWT tokens, MFA, SSO
- **Authorization** (AuthZ): Casbin RBAC engine, dynamic permissions
- **Tenant Context**: Automatic tenant resolution and isolation
- **Audit Logging**: Immutable audit trail for compliance

**Role Hierarchy**:
```
Global Roles:
  └─ SUPER_ADMIN → Full platform access
  └─ PLATFORM_ADMIN → Platform management
  └─ SUPPORT → Cross-tenant support

Tenant Roles:
  └─ TENANT_OWNER → Full tenant control
  └─ TENANT_ADMIN → Tenant management
  └─ VENDOR → Product/inventory management
  └─ VENDOR_STAFF → Limited operations
  └─ CUSTOMER → Shopping and account management
  └─ GUEST → Browse products
```

**Security Layers**:
1. Edge Layer (Caddy) - Rate limiting, WAF, DDoS protection
2. API Gateway - Request routing, circuit breakers
3. Authentication - JWT validation, MFA verification
4. Authorization - Permission evaluation, tenant context
5. Application - Business logic with RLS
6. Database - Row-level security policies

### 3. AI Integration (MCP - Model Context Protocol)
**Documents**:
- [architecture/digitalstorenew-mcp-architecture.md](./architecture/digitalstorenew-mcp-architecture.md)
- [architecture/01-mcp-architecture.md](./architecture/01-mcp-architecture.md)

Tenant-aware AI capabilities:

**AI Features**:
- **Product Recommendations**: Personalized suggestions based on purchase history
- **Customer Support Chatbot**: Intelligent assistance with escalation to humans
- **Analytics Insights**: Natural language queries for business intelligence
- **Fraud Detection**: Anomaly detection in transactions
- **Content Generation**: Product descriptions, marketing copy
- **Inventory Optimization**: Stock level recommendations
- **Search Enhancement**: Semantic search with AI understanding

**Security Measures**:
- Tenant context injection into every AI prompt
- Permission-based data filtering
- Prompt injection prevention
- Rate limiting by tenant and user role
- Comprehensive audit logging
- Response validation and sanitization

**MCP Architecture**:
```
User Request (with JWT)
    │
    ▼
Authentication Service (validate token)
    │
    ▼
Authorization Service (check permissions)
    │
    ▼
MCP Server
    ├─ Extract tenant_id from JWT
    ├─ Inject security context into prompt
    ├─ Apply tenant filters
    ├─ Call AI provider (Claude/GPT)
    ├─ Validate response
    └─ Audit log
    │
    ▼
Response (tenant-scoped data only)
```

### 4. Admin Portal
**Document**: [architecture/digitalstorenew-admin-portal-architecture.md](./architecture/digitalstorenew-admin-portal-architecture.md)

Comprehensive administration interface:

**Features**:
- **Tenant Management**: Onboarding, configuration, suspension
- **User Management**: CRUD operations, role assignments
- **Platform Configuration**: System-wide settings
- **Billing Management**: Subscriptions, invoicing, payments
- **Analytics Dashboard**: Platform-wide metrics and KPIs
- **Audit Logs Viewer**: Search and export compliance data
- **Support Tools**: Ticket management, customer impersonation (with logging)

**Access Control**:
- Only accessible by SUPER_ADMIN and PLATFORM_ADMIN roles
- All actions logged in immutable audit trail
- MFA required for all admin operations
- IP whitelisting option for enhanced security

### 5. Billing & Payment System
**Document**: [architecture/digitalstorenew-cost-billing-payment-system_1.md](./architecture/digitalstorenew-cost-billing-payment-system_1.md)

Comprehensive financial management:

**Components**:
- **Subscription Management**: Plans, upgrades, downgrades
- **Payment Processing**: Stripe, PayPal, credit cards
- **Invoicing**: Automatic invoice generation
- **Revenue Recognition**: Compliance with accounting standards
- **Tax Calculation**: Automatic tax computation by jurisdiction
- **Refund Processing**: Automated refund workflows
- **Cost Allocation**: Per-tenant usage tracking

**Payment Flow**:
```
Customer Checkout
    │
    ▼
Order Creation (status: pending)
    │
    ▼
Payment Gateway (Stripe/PayPal)
    │
    ├─ Success → Update order (status: paid)
    │              Generate invoice
    │              Send confirmation email
    │              Update inventory
    │
    └─ Failure → Update order (status: failed)
                   Send retry notification
                   Log for review
```

**Subscription Tiers**:
- **Free**: Basic features, limited products/orders
- **Basic**: Standard features, increased limits
- **Premium**: Advanced features, priority support
- **Enterprise**: Custom features, dedicated support, SLA

### 6. Keycloak Integration (Optional)
**Document**: [architecture/digitalstorenew-keycloak-architecture.md](./architecture/digitalstorenew-keycloak-architecture.md)

Enterprise SSO and identity provider:

**Use Cases**:
- Enterprise customers requiring SSO
- LDAP/Active Directory integration
- Social login providers
- Identity federation
- User federation with existing systems

**Integration Points**:
- Replaces or augments built-in authentication service
- OIDC protocol for SSO
- SAML support for legacy systems
- Custom user attribute mapping
- Group/role synchronization

### 7. Analytics & Reporting System
**Document**: [architecture/digitalstorenew-reporting-analytics-system.md](./architecture/digitalstorenew-reporting-analytics-system.md)

Business intelligence and reporting:

**Analytics Features**:
- **Sales Analytics**: Revenue trends, top products, conversion rates
- **Customer Analytics**: Lifetime value, retention, segmentation
- **Inventory Analytics**: Stock levels, turnover, reorder points
- **Financial Reports**: P&L, cash flow, balance sheet views
- **Vendor Performance**: Sales by vendor, ratings, fulfillment metrics
- **Platform Metrics**: Tenant growth, active users, system health

**Reporting Capabilities**:
- **Scheduled Reports**: Daily, weekly, monthly automated reports
- **Custom Reports**: User-defined queries with saved filters
- **Export Options**: CSV, Excel, PDF formats
- **Data Visualization**: Charts, graphs, dashboards
- **Real-Time Dashboards**: Live metrics for monitoring

**Data Warehouse**:
- Separate analytics database (read replica)
- ETL pipeline for data aggregation
- Historical data retention
- Query optimization for large datasets

---

## 🔧 Technology Stack

### Frontend
- **Framework**: React 18 / Next.js 14
- **State Management**: Redux Toolkit / Zustand
- **UI Library**: Material-UI / Tailwind CSS
- **API Client**: Axios / React Query
- **Authentication**: JWT with automatic refresh
- **Real-time**: WebSocket for live updates

### Backend Services
- **Language**: Python 3.11+ / Node.js 20+
- **Framework**: FastAPI / Express.js
- **API Style**: RESTful APIs with OpenAPI/Swagger
- **Authentication**: OAuth2, JWT, MFA
- **Authorization**: Casbin RBAC engine
- **Validation**: Pydantic / Joi

### Data Layer
- **Primary Database**: PostgreSQL 16
  - Row-Level Security (RLS)
  - JSONB for flexible data
  - Full-text search
  - Partitioning for scale
  - Read replicas for analytics

- **Cache Layer**: Redis 7
  - Session storage
  - API rate limiting
  - Real-time data
  - Task queues (Bull/Celery)
  - Pub/Sub for events

- **Object Storage**: S3 / MinIO
  - Product images
  - Documents
  - Backups
  - Static assets

### AI & ML
- **MCP Server**: Custom implementation
- **AI Providers**: Anthropic Claude, OpenAI GPT
- **ML Framework**: TensorFlow / PyTorch (for custom models)
- **Vector Database**: Pinecone / Weaviate (for semantic search)

### Infrastructure
- **Reverse Proxy**: Caddy 2
  - Automatic HTTPS (Let's Encrypt)
  - HTTP/2 and HTTP/3
  - Rate limiting
  - WAF rules

- **Containers**: Docker + Docker Compose
- **Orchestration**: Kubernetes (production) / Docker Swarm
- **Service Mesh**: Istio (optional, for advanced routing)
- **CI/CD**: GitHub Actions / GitLab CI
- **Monitoring**: Prometheus + Grafana
- **Logging**: Loki / ELK Stack
- **Tracing**: Jaeger / Zipkin

### Security
- **Secrets Management**: HashiCorp Vault / AWS Secrets Manager
- **Certificate Management**: Let's Encrypt (automated via Caddy)
- **WAF**: ModSecurity / Cloudflare
- **DDoS Protection**: Cloudflare / AWS Shield
- **Vulnerability Scanning**: Trivy, Snyk

---

## 🚀 Deployment Architecture

### Development Environment
```
Docker Compose Stack:
├── caddy (reverse proxy)
├── auth-service
├── authz-service
├── tenant-service
├── product-service
├── order-service
├── payment-service
├── mcp-service
├── analytics-service
├── postgres (with RLS)
├── redis
└── minio (S3-compatible storage)

Access:
- API: https://localhost/api
- Admin: https://localhost/admin
- Docs: https://localhost/docs
```

### Production Environment (Kubernetes)
```
Namespaces:
├── ingress (Nginx Ingress Controller + Cert-Manager)
├── core (Auth, Authz, API Gateway)
├── business (Product, Order, Payment, Tenant services)
├── ai (MCP service)
├── analytics (Reporting, BI)
├── data (PostgreSQL cluster, Redis cluster)
└── monitoring (Prometheus, Grafana, Loki)

High Availability:
- Multiple replicas per service (3+)
- Load balancing (round-robin, least connections)
- Health checks and auto-healing
- Horizontal Pod Autoscaling (HPA)
- Database with primary + read replicas
- Redis Sentinel for failover
- Multi-region deployment (future)
```

---

## 📌 Quick Links

| Topic | Link |
|-------|------|
| Platform Architecture | [ARCHITECTURE.md](./ARCHITECTURE.md) |
| IAM/RBAC Details | [IAM Architecture](./architecture/digitalstorenew-iam-rbac-architecture.md) |
| MCP AI Integration | [MCP Architecture](./architecture/digitalstorenew-mcp-architecture.md) |
| Admin Portal | [Admin Portal](./architecture/digitalstorenew-admin-portal-architecture.md) |
| Billing System | [Billing](./architecture/digitalstorenew-cost-billing-payment-system_1.md) |
| Analytics & Reporting | [Analytics](./architecture/digitalstorenew-reporting-analytics-system.md) |
| Keycloak SSO | [Keycloak](./architecture/digitalstorenew-keycloak-architecture.md) |

---

**Master Architecture Version**: 1.0.0  
**Last Updated**: 2025-10-17  
**Status**: Living Document  
**Maintainers**: Architecture Team
