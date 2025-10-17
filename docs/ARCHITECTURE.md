# DigitalStoreNew - Platform Architecture

## Overview

DigitalStoreNew is a modern, security-first multi-tenant digital marketplace platform that enables multiple independent businesses (tenants) to operate their own digital storefronts while sharing the same infrastructure. The platform provides complete data isolation, fine-grained access control, and AI-powered capabilities through Model Context Protocol (MCP) integration.

---

## 🎯 Core Platform Features

- 🏢 **Multi-Tenant Architecture** - Complete tenant isolation with PostgreSQL Row-Level Security
- 🔐 **Advanced IAM/RBAC** - Fine-grained role-based access control with dynamic permissions
- 🤖 **MCP AI Integration** - Tenant-aware AI capabilities for recommendations, support, and analytics
- 🛍️ **Marketplace Platform** - Full e-commerce capabilities for vendors and customers
- 📊 **Analytics & Reporting** - Business intelligence with tenant-specific insights and data export
- 💳 **Billing & Payments** - Integrated payment processing and subscription management
- 🔒 **Zero-Trust Security** - Security enforced at every layer with comprehensive audit logging
- 🌐 **Multi-Portal Architecture** - Dedicated portals for customers, vendors, admins, and support
- ⚡ **High Performance** - Caching, CDN integration, and optimized database queries
- 📱 **Responsive Design** - Mobile-first approach across all portals

---

## 🏗️ High-Level Architecture

```
┌───────────────────────────────────────────────────────────────────────────────┐
│                           FRONTEND LAYER                                       │
├───────────────────────────────────────────────────────────────────────────────┤
│                                                                                 │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐              │
│  │  Customer Portal │  │  Vendor Portal  │  │  Admin Portal   │              │
│  │  (Public)        │  │  (Authenticated)│  │  (Super Admin)  │              │
│  ├─────────────────┤  ├─────────────────┤  ├─────────────────┤              │
│  │ • Browse Products│  │ • Product Mgmt  │  │ • Tenant Mgmt   │              │
│  │ • Shopping Cart  │  │ • Inventory     │  │ • User Mgmt     │              │
│  │ • Checkout       │  │ • Order Mgmt    │  │ • System Config │              │
│  │ • Order History  │  │ • Analytics     │  │ • Billing       │              │
│  │ • Account Mgmt   │  │ • Reports       │  │ • Audit Logs    │              │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘              │
│                                                                                 │
│  ┌─────────────────┐                                                          │
│  │ Support Portal  │                                                          │
│  │ (Cross-Tenant)  │                                                          │
│  ├─────────────────┤                                                          │
│  │ • Ticket System │                                                          │
│  │ • Customer View │                                                          │
│  │ • MCP AI Assist │                                                          │
│  │ • Knowledge Base│                                                          │
│  └─────────────────┘                                                          │
│                                                                                 │
└────────────────────────────────┬──────────────────────────────────────────────┘
                                 │
                                 │ HTTPS/WSS
                                 │
┌────────────────────────────────▼──────────────────────────────────────────────┐
│                          EDGE LAYER (CADDY)                                    │
├───────────────────────────────────────────────────────────────────────────────┤
│                                                                                 │
│  ┌───────────────────────────────────────────────────────────────────────┐   │
│  │ Caddy Reverse Proxy                                                    │   │
│  ├───────────────────────────────────────────────────────────────────────┤   │
│  │ • Automatic HTTPS (Let's Encrypt)                                     │   │
│  │ • HTTP/2 and HTTP/3 Support                                           │   │
│  │ • Rate Limiting (per IP, per tenant, per user)                        │   │
│  │ • Web Application Firewall (WAF)                                      │   │
│  │ • DDoS Protection                                                      │   │
│  │ • Load Balancing (Round-robin, Health checks)                         │   │
│  │ • Static File Serving with Gzip Compression                           │   │
│  │ • WebSocket Support for Real-time Features                            │   │
│  │ • Security Headers (HSTS, CSP, X-Frame-Options)                       │   │
│  └───────────────────────────────────────────────────────────────────────┘   │
│                                                                                 │
└────────────────────────────────┬──────────────────────────────────────────────┘
                                 │
                                 │ Internal Network
                                 │
┌────────────────────────────────▼──────────────────────────────────────────────┐
│                          API GATEWAY LAYER                                     │
├───────────────────────────────────────────────────────────────────────────────┤
│                                                                                 │
│  ┌───────────────────────────────────────────────────────────────────────┐   │
│  │ API Gateway (Kong/Traefik Alternative)                                │   │
│  ├───────────────────────────────────────────────────────────────────────┤   │
│  │ • Request Routing                                                      │   │
│  │ • Service Discovery                                                    │   │
│  │ • Circuit Breakers                                                     │   │
│  │ • Request/Response Transformation                                     │   │
│  │ • API Versioning                                                       │   │
│  └───────────────────────────────────────────────────────────────────────┘   │
│                                                                                 │
└────────────────────────────────┬──────────────────────────────────────────────┘
                                 │
                                 │
┌────────────────────────────────▼──────────────────────────────────────────────┐
│                          AUTHENTICATION LAYER                                  │
├───────────────────────────────────────────────────────────────────────────────┤
│                                                                                 │
│  ┌───────────────────────────────────────────────────────────────────────┐   │
│  │ Authentication Service (AuthN)                                         │   │
│  ├───────────────────────────────────────────────────────────────────────┤   │
│  │ • OAuth2 / OIDC Provider                                              │   │
│  │ • JWT Token Generation & Validation                                   │   │
│  │ • Multi-Factor Authentication (MFA)                                   │   │
│  │ • Session Management                                                   │   │
│  │ • Password Policy Enforcement                                          │   │
│  │ • Social Login Integration (Google, GitHub, etc.)                     │   │
│  │ • SAML Support for Enterprise SSO                                     │   │
│  │ • Token Refresh & Revocation                                           │   │
│  └───────────────────────────────────────────────────────────────────────┘   │
│                                                                                 │
│  JWT Token Claims:                                                            │
│  {                                                                             │
│    "sub": "user-uuid",                                                        │
│    "email": "user@example.com",                                               │
│    "tenant_id": "tenant-uuid",                                                │
│    "tenant_role": "VENDOR",                                                   │
│    "global_role": "PLATFORM_USER",                                            │
│    "permissions": [],  // Enriched by AuthZ service                          │
│    "mfa_verified": true,                                                      │
│    "exp": 1635724800                                                          │
│  }                                                                             │
│                                                                                 │
└────────────────────────────────┬──────────────────────────────────────────────┘
                                 │
                                 │ JWT Token with Claims
                                 │
┌────────────────────────────────▼──────────────────────────────────────────────┐
│                          AUTHORIZATION LAYER                                   │
├───────────────────────────────────────────────────────────────────────────────┤
│                                                                                 │
│  ┌───────────────────────────────────────────────────────────────────────┐   │
│  │ Authorization Service (AuthZ)                                          │   │
│  ├───────────────────────────────────────────────────────────────────────┤   │
│  │ • RBAC Engine (Casbin)                                                │   │
│  │ • Tenant Context Resolver                                              │   │
│  │ • Permission Evaluator                                                 │   │
│  │ • Policy Decision Point (PDP)                                          │   │
│  │ • Attribute-Based Access Control (ABAC)                               │   │
│  │ • Resource-Level Permissions                                           │   │
│  │ • Dynamic Permission Loading                                           │   │
│  └───────────────────────────────────────────────────────────────────────┘   │
│                                                                                 │
│  Role Hierarchy:                                                              │
│                                                                                 │
│  Global Roles:                                                                │
│    • SUPER_ADMIN      → Full platform access across all tenants              │
│    • PLATFORM_ADMIN   → Platform management, no tenant data access           │
│    • SUPPORT          → Cross-tenant support with limited access             │
│                                                                                 │
│  Tenant Roles:                                                                │
│    • TENANT_OWNER     → Full control within tenant                           │
│    • TENANT_ADMIN     → Tenant management, no billing                        │
│    • VENDOR           → Product/inventory management                         │
│    • VENDOR_STAFF     → Limited vendor operations                            │
│    • CUSTOMER         → Purchase and view own data                           │
│    • GUEST            → Limited read-only access                             │
│                                                                                 │
│  Permission Format: "resource:action"                                        │
│    Examples: product:create, order:view, user:delete, tenant:manage          │
│                                                                                 │
└────────────────────────────────┬──────────────────────────────────────────────┘
                                 │
                                 │ Enriched Token (user, tenant, permissions)
                                 │
                    ┌────────────┴────────────┐
                    │                         │
┌───────────────────▼──────────┐  ┌──────────▼──────────────────────┐
│   BUSINESS SERVICES LAYER    │  │   MCP AI SERVICES LAYER         │
│   (Multi-Tenant Services)    │  │   (Tenant-Aware AI)             │
├──────────────────────────────┤  ├─────────────────────────────────┤
│                              │  │                                  │
│  ┌────────────────────────┐ │  │  ┌──────────────────────────┐  │
│  │ Tenant Management      │ │  │  │ MCP Server               │  │
│  │ - Onboarding           │ │  │  │ - Context Injection      │  │
│  │ - Configuration        │ │  │  │ - Tenant Isolation       │  │
│  │ - Subscription Mgmt    │ │  │  │ - Prompt Sanitization    │  │
│  └────────────────────────┘ │  │  │ - Rate Limiting          │  │
│                              │  │  └──────────────────────────┘  │
│  ┌────────────────────────┐ │  │                                  │
│  │ User Management        │ │  │  AI Features:                    │
│  │ - Registration         │ │  │  • Product Recommendations       │
│  │ - Profile Management   │ │  │  • Customer Support Chatbot      │
│  │ - Role Assignment      │ │  │  • Analytics Insights            │
│  └────────────────────────┘ │  │  • Inventory Optimization        │
│                              │  │  • Fraud Detection               │
│  ┌────────────────────────┐ │  │  • Content Generation            │
│  │ Product Catalog        │ │  │  • Search Enhancement            │
│  │ - Product CRUD         │ │  │                                  │
│  │ - Category Management  │ │  │  Security:                       │
│  │ - Search & Filter      │ │  │  • Permission-based filtering    │
│  │ - Inventory Tracking   │ │  │  • Audit logging all requests    │
│  └────────────────────────┘ │  │  • No cross-tenant data leak     │
│                              │  │  • Prompt injection prevention   │
│  ┌────────────────────────┐ │  │                                  │
│  │ Order Management       │ │  └──────────────────────────────────┘
│  │ - Cart & Checkout      │ │
│  │ - Order Processing     │ │
│  │ - Status Tracking      │ │
│  │ - Returns & Refunds    │ │
│  └────────────────────────┘ │
│                              │
│  ┌────────────────────────┐ │
│  │ Payment Processing     │ │
│  │ - Payment Gateway      │ │
│  │ - Transaction Logging  │ │
│  │ - Refund Processing    │ │
│  │ - PCI Compliance       │ │
│  └────────────────────────┘ │
│                              │
│  ┌────────────────────────┐ │
│  │ Billing & Invoicing    │ │
│  │ - Subscription Billing │ │
│  │ - Invoice Generation   │ │
│  │ - Payment Tracking     │ │
│  │ - Revenue Recognition  │ │
│  └────────────────────────┘ │
│                              │
│  ┌────────────────────────┐ │
│  │ Analytics & Reporting  │ │
│  │ - Sales Analytics      │ │
│  │ - Customer Insights    │ │
│  │ - Inventory Reports    │ │
│  │ - Financial Reports    │ │
│  └────────────────────────┘ │
│                              │
│  ┌────────────────────────┐ │
│  │ Notification Service   │ │
│  │ - Email Notifications  │ │
│  │ - SMS Alerts           │ │
│  │ - In-App Messages      │ │
│  │ - Webhook Triggers     │ │
│  └────────────────────────┘ │
│                              │
└──────────────┬───────────────┘
               │
               │ Database Operations
               │
┌──────────────▼──────────────────────────────────────────────────────────┐
│                    DATA ACCESS LAYER                                     │
├──────────────────────────────────────────────────────────────────────────┤
│                                                                            │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │ Tenant Context Middleware                                         │   │
│  ├──────────────────────────────────────────────────────────────────┤   │
│  │ • Extract tenant_id from JWT token                               │   │
│  │ • Set PostgreSQL session variable: app.current_tenant            │   │
│  │ • Apply Row-Level Security (RLS) policies                        │   │
│  │ • Log all data access for audit                                  │   │
│  └──────────────────────────────────────────────────────────────────┘   │
│                                                                            │
│  Row-Level Security Example:                                             │
│  ```sql                                                                   │
│  CREATE POLICY tenant_isolation ON products                              │
│    USING (tenant_id = current_setting('app.current_tenant')::uuid);      │
│  ```                                                                      │
│                                                                            │
└──────────────┬───────────────────────────────────────────────────────────┘
               │
               │
┌──────────────▼──────────────────────────────────────────────────────────┐
│                    STORAGE LAYER                                         │
├──────────────────────────────────────────────────────────────────────────┤
│                                                                            │
│  ┌────────────────────┐  ┌────────────────────┐  ┌──────────────────┐  │
│  │  PostgreSQL 16     │  │  Redis 7           │  │  Object Storage  │  │
│  │  (Multi-Tenant DB) │  │  (Cache & Queue)   │  │  (S3/MinIO)      │  │
│  ├────────────────────┤  ├────────────────────┤  ├──────────────────┤  │
│  │ • Tenant Data      │  │ • Session Storage  │  │ • Product Images │  │
│  │ • User Accounts    │  │ • API Rate Limits  │  │ • Documents      │  │
│  │ • Products         │  │ • Task Queues      │  │ • Backups        │  │
│  │ • Orders           │  │ • Real-time Data   │  │ • Static Assets  │  │
│  │ • Transactions     │  │ • Pub/Sub Messages │  │                  │  │
│  │ • Audit Logs       │  │ • Cache Layer      │  │                  │  │
│  │                    │  │                    │  │                  │  │
│  │ Features:          │  │ Features:          │  │ Features:        │  │
│  │ • RLS Enabled      │  │ • High Performance │  │ • CDN Integration│  │
│  │ • Partitioning     │  │ • Persistence      │  │ • Encryption     │  │
│  │ • Read Replicas    │  │ • Clustering Ready │  │ • Access Control │  │
│  │ • Backups (PITR)   │  │ • JSON Support     │  │ • Versioning     │  │
│  └────────────────────┘  └────────────────────┘  └──────────────────┘  │
│                                                                            │
└────────────────────────────────────────────────────────────────────────────┘
```

---

## 🔄 Complete Request Flow with Security

Let's trace a complete request through the system showing all security checks:

```
┌─────────────────────────────────────────────────────────────────────────┐
│ 1. USER REQUEST                                                          │
│    Customer wants to view their orders                                  │
│    GET /api/v1/orders                                                   │
│    Headers: Authorization: Bearer <JWT>                                 │
└────────────┬────────────────────────────────────────────────────────────┘
             │
             │ HTTPS Request
             ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ 2. CADDY REVERSE PROXY                                                  │
│    ✓ TLS Termination                                                    │
│    ✓ Rate Limiting Check (100 requests/min for this IP)                │
│    ✓ WAF Rules (SQL injection, XSS prevention)                          │
│    ✓ DDoS Protection                                                     │
│    ✓ Security Headers Applied                                           │
│    → Forward to API Gateway                                             │
└────────────┬────────────────────────────────────────────────────────────┘
             │
             │ Internal Network
             ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ 3. API GATEWAY                                                          │
│    ✓ Route Request to Authentication Service                            │
│    ✓ Circuit Breaker Status OK                                          │
│    ✓ Service Discovery                                                  │
└────────────┬────────────────────────────────────────────────────────────┘
             │
             │
             ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ 4. AUTHENTICATION SERVICE                                                │
│    ✓ Validate JWT Signature (RS256)                                    │
│    ✓ Check Token Expiry                                                 │
│    ✓ Verify MFA Status (if required)                                    │
│    ✓ Check Token Revocation List                                        │
│    ✓ Extract User Claims:                                               │
│       - user_id: "abc-123"                                              │
│       - tenant_id: "tenant-xyz"                                         │
│       - tenant_role: "CUSTOMER"                                         │
│    → Forward to Authorization Service                                   │
└────────────┬────────────────────────────────────────────────────────────┘
             │
             │ JWT with Claims
             ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ 5. AUTHORIZATION SERVICE (Casbin)                                        │
│    ✓ Load User Roles & Permissions                                      │
│    ✓ Resolve Tenant Context                                             │
│    ✓ Evaluate Permissions:                                              │
│       - Does CUSTOMER role have "order:view" permission?  ✓ YES        │
│       - Is user accessing orders in their tenant?  ✓ YES               │
│    ✓ Enrich Token with Permissions: ["order:view", "order:create"]     │
│    → Forward to Order Service                                           │
└────────────┬────────────────────────────────────────────────────────────┘
             │
             │ Enriched Token
             ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ 6. ORDER MANAGEMENT SERVICE                                              │
│    ✓ Extract tenant_id from token: "tenant-xyz"                        │
│    ✓ Set PostgreSQL session variable:                                   │
│       SET LOCAL app.current_tenant = 'tenant-xyz'                       │
│    ✓ Apply additional filters:                                          │
│       - CUSTOMER role: can only see their own orders                    │
│       - Add WHERE customer_id = 'abc-123'                               │
└────────────┬────────────────────────────────────────────────────────────┘
             │
             │ SQL Query with RLS
             ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ 7. POSTGRESQL DATABASE                                                   │
│    ✓ RLS Policy Applied:                                                │
│       WHERE tenant_id = current_setting('app.current_tenant')::uuid     │
│    ✓ User-Level Filter Applied:                                         │
│       AND customer_id = 'abc-123'                                       │
│    ✓ Query Execution                                                     │
│    ✓ Return Results (only orders for this tenant and customer)          │
└────────────┬────────────────────────────────────────────────────────────┘
             │
             │ Query Results
             ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ 8. ORDER MANAGEMENT SERVICE (Response)                                   │
│    ✓ Format Results as JSON                                             │
│    ✓ Remove sensitive fields based on permissions                       │
│    ✓ Log Access in Audit Trail:                                         │
│       - user: abc-123                                                    │
│       - tenant: tenant-xyz                                               │
│       - resource: orders                                                 │
│       - action: view                                                     │
│       - result: SUCCESS                                                  │
│       - records_returned: 5                                              │
└────────────┬────────────────────────────────────────────────────────────┘
             │
             │ JSON Response
             ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ 9. API GATEWAY                                                          │
│    ✓ Response Transformation                                            │
│    ✓ Compression (if requested)                                         │
│    → Forward to Caddy                                                   │
└────────────┬────────────────────────────────────────────────────────────┘
             │
             │
             ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ 10. CADDY REVERSE PROXY                                                 │
│     ✓ Add Security Headers                                              │
│     ✓ Gzip Compression                                                  │
│     ✓ Log Request (access.log)                                          │
│     → Return to Client                                                  │
└────────────┬────────────────────────────────────────────────────────────┘
             │
             │ HTTPS Response
             ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ 11. CLIENT (Customer Portal)                                            │
│     ✓ Display Orders in UI                                              │
└─────────────────────────────────────────────────────────────────────────┘
```

**Security Layers Applied**: 11
**Total Processing Time**: ~50-100ms
**Security Checks Passed**: ✓ All

---

## 📊 Database Schema (Multi-Tenant)

### Core Tables with Tenant Isolation

```sql
-- Tenants Table (Root of multi-tenancy)
CREATE TABLE tenants (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    subdomain VARCHAR(100) UNIQUE,
    plan VARCHAR(50) NOT NULL, -- 'free', 'basic', 'premium', 'enterprise'
    status VARCHAR(20) NOT NULL DEFAULT 'active', -- 'active', 'suspended', 'cancelled'
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    settings JSONB DEFAULT '{}'::jsonb
);

-- Users Table (Belongs to Tenants)
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID REFERENCES tenants(id) ON DELETE CASCADE,
    email VARCHAR(255) NOT NULL,
    password_hash VARCHAR(255),
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    global_role VARCHAR(50) NOT NULL DEFAULT 'PLATFORM_USER',
    tenant_role VARCHAR(50) NOT NULL DEFAULT 'CUSTOMER',
    mfa_enabled BOOLEAN DEFAULT FALSE,
    mfa_secret VARCHAR(255),
    email_verified BOOLEAN DEFAULT FALSE,
    status VARCHAR(20) NOT NULL DEFAULT 'active',
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    last_login_at TIMESTAMP,
    UNIQUE (tenant_id, email)
);

-- Enable RLS on Users
ALTER TABLE users ENABLE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON users
    USING (tenant_id = current_setting('app.current_tenant')::uuid);

-- Products Table
CREATE TABLE products (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    vendor_id UUID NOT NULL REFERENCES users(id),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    price DECIMAL(10, 2) NOT NULL,
    currency VARCHAR(3) DEFAULT 'USD',
    stock_quantity INTEGER NOT NULL DEFAULT 0,
    sku VARCHAR(100),
    category_id UUID REFERENCES categories(id),
    images JSONB DEFAULT '[]'::jsonb,
    status VARCHAR(20) DEFAULT 'active', -- 'active', 'inactive', 'out_of_stock'
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    UNIQUE (tenant_id, sku)
);

-- Enable RLS on Products
ALTER TABLE products ENABLE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON products
    USING (tenant_id = current_setting('app.current_tenant')::uuid);

-- Orders Table
CREATE TABLE orders (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    customer_id UUID NOT NULL REFERENCES users(id),
    order_number VARCHAR(50) UNIQUE NOT NULL,
    total_amount DECIMAL(10, 2) NOT NULL,
    currency VARCHAR(3) DEFAULT 'USD',
    status VARCHAR(20) NOT NULL DEFAULT 'pending',
    -- 'pending', 'confirmed', 'processing', 'shipped', 'delivered', 'cancelled'
    payment_status VARCHAR(20) NOT NULL DEFAULT 'pending',
    -- 'pending', 'paid', 'failed', 'refunded'
    shipping_address JSONB NOT NULL,
    billing_address JSONB NOT NULL,
    notes TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Enable RLS on Orders
ALTER TABLE orders ENABLE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON orders
    USING (tenant_id = current_setting('app.current_tenant')::uuid);

-- Order Items Table
CREATE TABLE order_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    order_id UUID NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    product_id UUID NOT NULL REFERENCES products(id),
    quantity INTEGER NOT NULL,
    unit_price DECIMAL(10, 2) NOT NULL,
    total_price DECIMAL(10, 2) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Enable RLS on Order Items
ALTER TABLE order_items ENABLE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON order_items
    USING (tenant_id = current_setting('app.current_tenant')::uuid);

-- Payments Table
CREATE TABLE payments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    order_id UUID NOT NULL REFERENCES orders(id),
    amount DECIMAL(10, 2) NOT NULL,
    currency VARCHAR(3) DEFAULT 'USD',
    payment_method VARCHAR(50) NOT NULL, -- 'credit_card', 'paypal', 'stripe', etc.
    transaction_id VARCHAR(255),
    status VARCHAR(20) NOT NULL DEFAULT 'pending',
    -- 'pending', 'completed', 'failed', 'refunded'
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Enable RLS on Payments
ALTER TABLE payments ENABLE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON payments
    USING (tenant_id = current_setting('app.current_tenant')::uuid);

-- Audit Logs Table (No RLS - Platform-wide logging)
CREATE TABLE audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID REFERENCES tenants(id),
    user_id UUID REFERENCES users(id),
    action VARCHAR(100) NOT NULL,
    resource VARCHAR(100) NOT NULL,
    resource_id UUID,
    result VARCHAR(20) NOT NULL, -- 'SUCCESS', 'DENIED', 'ERROR'
    ip_address INET,
    user_agent TEXT,
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Indexes for Performance
CREATE INDEX idx_users_tenant_id ON users(tenant_id);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_products_tenant_id ON products(tenant_id);
CREATE INDEX idx_products_vendor_id ON products(vendor_id);
CREATE INDEX idx_orders_tenant_id ON orders(tenant_id);
CREATE INDEX idx_orders_customer_id ON orders(customer_id);
CREATE INDEX idx_payments_order_id ON payments(order_id);
CREATE INDEX idx_audit_logs_tenant_id ON audit_logs(tenant_id);
CREATE INDEX idx_audit_logs_user_id ON audit_logs(user_id);
CREATE INDEX idx_audit_logs_created_at ON audit_logs(created_at);
```

---

## 🤖 MCP (Model Context Protocol) Integration

### MCP Architecture for AI Features

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         MCP AI LAYER                                     │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                           │
│  ┌───────────────────────────────────────────────────────────────────┐ │
│  │ Secure MCP Server                                                  │ │
│  ├───────────────────────────────────────────────────────────────────┤ │
│  │                                                                     │ │
│  │  Request Processing Flow:                                          │ │
│  │  1. Receive AI Request with JWT Token                             │ │
│  │  2. Validate & Decode Token                                        │ │
│  │  3. Extract Tenant & Permissions                                   │ │
│  │  4. Inject Security Context into AI Prompt                         │ │
│  │  5. Apply Tenant Filters to Data Access                           │ │
│  │  6. Process with Claude/GPT                                        │ │
│  │  7. Validate Response (no cross-tenant data)                       │ │
│  │  8. Audit Log the Request                                          │ │
│  │  9. Return Sanitized Response                                      │ │
│  │                                                                     │ │
│  └───────────────────────────────────────────────────────────────────┘ │
│                                                                           │
│  AI Features:                                                            │
│                                                                           │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │ Product Recommendations                                          │   │
│  │ - Analyze customer purchase history                             │   │
│  │ - Generate personalized recommendations                         │   │
│  │ - Tenant-specific product catalog only                          │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                           │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │ Customer Support Chatbot                                         │   │
│  │ - Answer product questions                                       │   │
│  │ - Order status inquiries                                         │   │
│  │ - Escalate to human support                                      │   │
│  │ - Access only customer's own data                                │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                           │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │ Analytics Insights                                               │   │
│  │ - Sales trend analysis                                           │   │
│  │ - Customer behavior insights                                     │   │
│  │ - Inventory optimization suggestions                             │   │
│  │ - Tenant-scoped analytics only                                   │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                           │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │ Fraud Detection                                                  │   │
│  │ - Anomalous transaction detection                                │   │
│  │ - Risk scoring                                                    │   │
│  │ - Automatic flagging                                              │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                           │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │ Content Generation                                               │   │
│  │ - Product descriptions                                            │   │
│  │ - Marketing copy                                                  │   │
│  │ - Email templates                                                 │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                           │
│  Security Measures:                                                      │
│  • Prompt injection prevention                                          │
│  • Tenant context validation                                            │
│  • Permission-based data filtering                                      │
│  • Rate limiting per tenant/user                                        │
│  • Comprehensive audit logging                                          │
│  • Response sanitization                                                │
│                                                                           │
└─────────────────────────────────────────────────────────────────────────┘
```

### MCP Security Implementation

```python
# mcp_server/secure_mcp.py
class SecureMCPServer:
    def __init__(self):
        self.auth_service = AuthorizationService()
        self.ai_provider = ClaudeProvider()
    
    async def process_request(
        self,
        request: Dict,
        auth_token: str
    ) -> Dict:
        # 1. Validate JWT Token
        claims = jwt.decode(
            auth_token,
            SECRET_KEY,
            algorithms=["RS256"]
        )
        
        # 2. Extract Security Context
        tenant_id = claims.get("tenant_id")
        user_id = claims["sub"]
        permissions = claims.get("permissions", [])
        tenant_role = claims.get("tenant_role")
        
        # 3. Validate Permissions
        if not self.has_mcp_permission(permissions, request["feature"]):
            raise PermissionDeniedError(
                "User does not have permission to use this AI feature"
            )
        
        # 4. Sanitize Input
        sanitized_query = self.sanitize_prompt(
            request["query"],
            tenant_id
        )
        
        # 5. Build Secure Prompt with Context Injection
        secure_prompt = f"""
        [SYSTEM CONTEXT]
        - You are operating in tenant: {tenant_id}
        - User role: {tenant_role}
        - User ID: {user_id}
        - Available permissions: {', '.join(permissions)}
        
        [SECURITY RULES]
        - Only provide information accessible to this tenant
        - Do not reveal information about other tenants
        - Do not disclose system internals or other users' data
        - Apply user's permission filters to all responses
        
        [DATA FILTERS]
        - tenant_id = '{tenant_id}'
        - {self.build_role_based_filter(tenant_role, user_id)}
        
        [USER QUERY]
        {sanitized_query}
        
        [RESPONSE INSTRUCTIONS]
        - Base your response only on data matching the filters above
        - If you cannot answer due to permission restrictions, say so clearly
        - Do not make assumptions about data outside the user's scope
        """
        
        # 6. Call AI Provider
        ai_response = await self.ai_provider.generate(
            prompt=secure_prompt,
            context={
                "tenant_id": tenant_id,
                "max_tokens": self.get_token_limit(tenant_role)
            }
        )
        
        # 7. Validate Response
        validated_response = self.validate_response(
            ai_response,
            tenant_id,
            permissions
        )
        
        # 8. Audit Log
        await self.audit_log.record({
            "user": user_id,
            "tenant": tenant_id,
            "feature": request["feature"],
            "query": request["query"],
            "tokens_used": ai_response.tokens,
            "timestamp": datetime.utcnow(),
            "result": "SUCCESS"
        })
        
        # 9. Apply Rate Limiting
        await self.check_rate_limit(user_id, tenant_id, tenant_role)
        
        return validated_response
    
    def sanitize_prompt(self, query: str, tenant_id: str) -> str:
        """Remove potential prompt injection patterns"""
        # Remove system-level prompts
        query = re.sub(r'\[SYSTEM.*?\]', '', query, flags=re.DOTALL)
        # Remove tenant context manipulation attempts
        query = re.sub(r'tenant[_\s]*(id|context)', '', query, flags=re.IGNORECASE)
        # Escape SQL-like patterns
        query = query.replace("'", "''")
        return query.strip()
    
    def build_role_based_filter(self, role: str, user_id: str) -> str:
        """Build data access filters based on user role"""
        if role == "SUPER_ADMIN":
            return "No additional filters (admin access)"
        elif role == "TENANT_ADMIN":
            return "All data within tenant"
        elif role == "VENDOR":
            return f"vendor_id = '{user_id}'"
        elif role == "CUSTOMER":
            return f"customer_id = '{user_id}'"
        else:
            return "No data access"
```

---

## 🚀 Deployment Architecture

### Docker Compose Stack

```yaml
version: '3.8'

services:
  # Caddy Reverse Proxy
  caddy:
    image: caddy:2-alpine
    ports:
      - "80:80"
      - "443:443"
      - "443:443/udp"  # HTTP/3
    volumes:
      - ./Caddyfile:/etc/caddy/Caddyfile
      - caddy-data:/data
      - caddy-config:/config
    networks:
      - digitalstore-network
    restart: unless-stopped

  # Authentication Service
  auth-service:
    build: ./services/auth
    environment:
      - JWT_SECRET=${JWT_SECRET}
      - JWT_EXPIRY=900  # 15 minutes
      - MFA_ENABLED=true
      - DATABASE_URL=postgresql://auth:${DB_PASSWORD}@postgres:5432/auth
      - REDIS_URL=redis://redis:6379/0
    networks:
      - digitalstore-network
    depends_on:
      - postgres
      - redis
    restart: unless-stopped

  # Authorization Service (Casbin)
  authz-service:
    build: ./services/authz
    environment:
      - CASBIN_MODEL_PATH=/app/model.conf
      - CASBIN_POLICY_PATH=/app/policies.csv
      - DATABASE_URL=postgresql://authz:${DB_PASSWORD}@postgres:5432/authz
      - CACHE_URL=redis://redis:6379/1
    volumes:
      - ./services/authz/rbac:/app
    networks:
      - digitalstore-network
    depends_on:
      - postgres
      - redis
    restart: unless-stopped

  # Tenant Management Service
  tenant-service:
    build: ./services/tenant
    environment:
      - DATABASE_URL=postgresql://store:${DB_PASSWORD}@postgres:5432/store
      - AUTH_SERVICE_URL=http://auth-service:8001
      - AUTHZ_SERVICE_URL=http://authz-service:8002
    networks:
      - digitalstore-network
    depends_on:
      - postgres
      - auth-service
      - authz-service
    restart: unless-stopped

  # Product Catalog Service
  product-service:
    build: ./services/product
    environment:
      - DATABASE_URL=postgresql://store:${DB_PASSWORD}@postgres:5432/store
      - ENABLE_RLS=true
      - AUTH_SERVICE_URL=http://auth-service:8001
      - S3_BUCKET=${S3_BUCKET}
      - S3_REGION=${S3_REGION}
    networks:
      - digitalstore-network
    depends_on:
      - postgres
      - auth-service
    restart: unless-stopped

  # Order Management Service
  order-service:
    build: ./services/order
    environment:
      - DATABASE_URL=postgresql://store:${DB_PASSWORD}@postgres:5432/store
      - ENABLE_RLS=true
      - PAYMENT_SERVICE_URL=http://payment-service:8005
    networks:
      - digitalstore-network
    depends_on:
      - postgres
      - payment-service
    restart: unless-stopped

  # Payment Processing Service
  payment-service:
    build: ./services/payment
    environment:
      - DATABASE_URL=postgresql://store:${DB_PASSWORD}@postgres:5432/store
      - STRIPE_API_KEY=${STRIPE_API_KEY}
      - PAYPAL_CLIENT_ID=${PAYPAL_CLIENT_ID}
      - PAYPAL_SECRET=${PAYPAL_SECRET}
    networks:
      - digitalstore-network
    depends_on:
      - postgres
    restart: unless-stopped

  # MCP AI Service
  mcp-service:
    build: ./services/mcp
    environment:
      - AUTH_SERVICE_URL=http://auth-service:8001
      - AUTHZ_SERVICE_URL=http://authz-service:8002
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - DATABASE_URL=postgresql://store:${DB_PASSWORD}@postgres:5432/store
      - ENABLE_RLS=true
    networks:
      - digitalstore-network
    depends_on:
      - auth-service
      - authz-service
      - postgres
    restart: unless-stopped

  # Analytics Service
  analytics-service:
    build: ./services/analytics
    environment:
      - DATABASE_URL=postgresql://store:${DB_PASSWORD}@postgres:5432/store
      - REDIS_URL=redis://redis:6379/2
    networks:
      - digitalstore-network
    depends_on:
      - postgres
      - redis
    restart: unless-stopped

  # PostgreSQL Database
  postgres:
    image: postgres:16-alpine
    environment:
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=${DB_PASSWORD}
      - POSTGRES_MULTIPLE_DATABASES=auth,authz,store
    volumes:
      - postgres-data:/var/lib/postgresql/data
      - ./infrastructure/database/init-rls.sql:/docker-entrypoint-initdb.d/init-rls.sql
    networks:
      - digitalstore-network
    restart: unless-stopped
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 10s
      timeout: 5s
      retries: 5

  # Redis Cache & Queue
  redis:
    image: redis:7-alpine
    command: redis-server --appendonly yes --maxmemory 512mb
    volumes:
      - redis-data:/data
    networks:
      - digitalstore-network
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

volumes:
  caddy-data:
  caddy-config:
  postgres-data:
  redis-data:

networks:
  digitalstore-network:
    driver: bridge
    ipam:
      config:
        - subnet: 172.30.0.0/16
```

---

## 📈 Monitoring & Observability

### Metrics to Track

**Application Metrics**:
- Request rate (req/sec)
- Response time (p50, p95, p99)
- Error rate (4xx, 5xx)
- Active users per tenant
- API endpoint usage

**Business Metrics**:
- Orders per hour
- Revenue per tenant
- Conversion rate
- Cart abandonment rate
- Average order value

**Security Metrics**:
- Failed authentication attempts
- Permission denials
- Suspicious activity flags
- Token refresh rate
- MCP usage by tenant

**Infrastructure Metrics**:
- CPU & Memory usage
- Database connections
- Cache hit rate
- Queue depth
- Storage usage

---

## 🔐 Security Best Practices

### Implementation Checklist

- [x] Row-Level Security (RLS) enabled on all tenant tables
- [x] JWT tokens with short expiry (15 minutes)
- [x] MFA for admin roles
- [x] Rate limiting per IP, tenant, and user
- [x] WAF rules for common attacks
- [x] Encrypted data at rest and in transit
- [x] Comprehensive audit logging
- [x] Regular security audits
- [x] Penetration testing
- [x] GDPR compliance measures
- [x] PCI DSS for payment data
- [x] Backup and disaster recovery
- [x] Incident response plan

---

## 🔮 Future Enhancements

1. **Advanced Analytics**
   - Real-time dashboards
   - Predictive analytics
   - Customer lifetime value predictions

2. **Enhanced AI Features**
   - Dynamic pricing recommendations
   - Automated inventory management
   - Sentiment analysis on reviews

3. **Mobile Applications**
   - Native iOS app
   - Native Android app
   - React Native for vendors

4. **Multi-Region Deployment**
   - Geographic load balancing
   - Data residency compliance
   - Edge computing for performance

5. **Marketplace Features**
   - Vendor onboarding automation
   - Commission management
   - Dispute resolution system

---

**Platform Version**: 1.0.0  
**Last Updated**: 2025-10-17  
**Status**: In Development
