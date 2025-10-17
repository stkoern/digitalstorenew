# IAM, RBAC & Multi-Tenant Architecture for DigitalStoreNew

## Complete Security-First Architecture with MCP Integration

### High-Level Architecture with IAM/RBAC Layer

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
                    │  API Gateway │ (Kong/Traefik)
                    │   + WAF      │
                    └──────┬──────┘
                           │
                ┌──────────▼──────────┐
                │   Authentication     │
                │   Service (AuthN)    │
                │  ┌────────────────┐ │
                │  │ OAuth2/OIDC    │ │
                │  │ JWT Issuer     │ │
                │  │ MFA Provider   │ │
                │  └────────────────┘ │
                └──────────┬──────────┘
                           │ JWT Token with claims
                           │
                ┌──────────▼──────────────────────────┐
                │   Authorization Service (AuthZ)      │
                │  ┌────────────────────────────────┐ │
                │  │ RBAC Engine                   │ │
                │  │ Tenant Context Resolver       │ │
                │  │ Permission Evaluator          │ │
                │  │ Policy Decision Point (PDP)   │ │
                │  └────────────────────────────────┘ │
                └──────────┬──────────────────────────┘
                           │ Enriched Token
                           │ (user, tenant, permissions)
                           │
           ┌───────────────┼───────────────────┐
           │                                   │
    ┌──────▼──────────┐          ┌────────────▼──────────┐
    │  Backend APIs   │          │    MCP Server         │
    │  (Protected)    │          │  (Protected + AI)     │
    ├─────────────────┤          ├───────────────────────┤
    │ Tenant-Isolated │          │ Tenant-Aware AI      │
    │ Resources       │          │ Context Injection     │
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

## IAM/RBAC Components in Detail

### 1. Authentication Service (AuthN)

**Location**: Sits between API Gateway and Backend Services

**Responsibilities**:
- User authentication (username/password, OAuth2, SAML)
- Multi-factor authentication (MFA)
- JWT token generation with claims
- Session management
- Password policies enforcement

**Implementation**:
```python
# auth_service/authentication.py
class AuthenticationService:
    def create_access_token(self, user: User, tenant_id: Optional[str]) -> str:
        claims = {
            "sub": str(user.id),
            "email": user.email,
            "tenant_id": tenant_id,
            "tenant_role": user.get_tenant_role(tenant_id),
            "global_role": user.global_role,
            "exp": datetime.utcnow() + timedelta(minutes=15),
            "permissions": [],  # Populated by AuthZ service
            "mfa_verified": user.mfa_verified
        }
        return jwt.encode(claims, self.secret_key, algorithm="RS256")
```

### 2. Authorization Service (AuthZ)

**Location**: After Authentication, before Backend/MCP

**Responsibilities**:
- RBAC policy enforcement
- Permission evaluation
- Tenant context resolution
- Dynamic permission checks
- Token enrichment with permissions

**Key Features**:
```yaml
Role Hierarchy:
  Global Roles:
    - SUPER_ADMIN: Full platform access
    - PLATFORM_ADMIN: Platform management
    - SUPPORT: Cross-tenant support access
  
  Tenant Roles:
    - TENANT_OWNER: Full tenant control
    - TENANT_ADMIN: Tenant management
    - VENDOR: Product/inventory management
    - CUSTOMER: Purchase and view own data
    - GUEST: Limited read-only access

Permission Model:
  Format: "resource:action"
  Examples:
    - product:create
    - order:view
    - user:delete
    - tenant:manage
    - analytics:export
```

### 3. Tenant Isolation Strategy

**Database Level (PostgreSQL RLS)**:
```sql
-- Enable Row Level Security
ALTER TABLE products ENABLE ROW LEVEL SECURITY;

-- Create policy for tenant isolation
CREATE POLICY tenant_isolation ON products
    USING (tenant_id = current_setting('app.current_tenant')::uuid);

-- Set tenant context for each request
SET LOCAL app.current_tenant = 'tenant-uuid-here';
```

**Application Level**:
```python
class TenantMiddleware:
    async def __call__(self, request, call_next):
        # Extract tenant from JWT or subdomain
        tenant_id = self.extract_tenant(request)
        
        # Set tenant context for request
        request.state.tenant_id = tenant_id
        
        # Apply to database session
        with tenant_context(tenant_id):
            response = await call_next(request)
        
        return response
```

### 4. MCP Integration with IAM/RBAC

**Secure MCP Server with Tenant Context**:

```python
# mcp_server/secure_mcp.py
class SecureMCPServer(MCPServer):
    def __init__(self):
        super().__init__()
        self.auth_service = AuthorizationService()
    
    async def process_request(
        self,
        request: Dict,
        auth_token: str
    ):
        # Validate and decode token
        claims = jwt.decode(auth_token, SECRET_KEY, algorithms=["RS256"])
        
        # Extract tenant and permissions
        tenant_id = claims.get("tenant_id")
        user_id = claims["sub"]
        permissions = claims.get("permissions", [])
        
        # Inject tenant context into AI prompts
        enhanced_request = {
            **request,
            "context": {
                "tenant_id": tenant_id,
                "user_id": user_id,
                "permissions": permissions,
                "filters": {
                    # Ensure AI only accesses tenant data
                    "tenant_filter": f"tenant_id = '{tenant_id}'",
                    "user_filter": self.build_user_filter(user_id, permissions)
                }
            }
        }
        
        # Process with tenant isolation
        response = await self.ai_processor.process(
            enhanced_request,
            tenant_context=tenant_id
        )
        
        # Audit log
        await self.audit_log.record({
            "user": user_id,
            "tenant": tenant_id,
            "mcp_request": request["query"],
            "timestamp": datetime.utcnow()
        })
        
        return response
    
    def build_user_filter(self, user_id: str, permissions: List[str]) -> str:
        """
        Build data access filter based on permissions
        """
        if "admin:view_all" in permissions:
            return "1=1"  # No filter for admins
        elif "vendor:view_own" in permissions:
            return f"vendor_id = '{user_id}'"
        else:
            return f"customer_id = '{user_id}'"  # Customers see only their data
```

### 5. Complete Request Flow with IAM/RBAC

```
1. User Request → Frontend
   └─> Includes JWT token in Authorization header

2. API Gateway
   ├─> Rate limiting
   ├─> WAF rules
   └─> Forward to Auth Service

3. Authentication Service
   ├─> Validate JWT signature
   ├─> Check token expiry
   ├─> Verify MFA if required
   └─> Extract user claims

4. Authorization Service
   ├─> Load user roles
   ├─> Resolve tenant context
   ├─> Evaluate permissions
   ├─> Check resource access
   └─> Enrich token with permissions

5. Route Decision
   ├─> If standard operation → Backend API
   │   └─> Apply tenant filter
   │       └─> Execute with RLS
   │
   └─> If AI operation → MCP Server
       └─> Inject tenant context
           └─> AI processes with filters

6. Data Access Layer
   ├─> Apply Row-Level Security
   ├─> Tenant isolation
   └─> Audit logging

7. Response
   └─> Filter based on permissions
       └─> Return to client
```

## Security Policies Implementation

### 1. Zero Trust Architecture

```yaml
Principles:
  - Never trust, always verify
  - Least privilege access
  - Assume breach
  - Verify explicitly
  - Minimize blast radius

Implementation:
  - Require authentication for all requests
  - Re-validate permissions on each service
  - Encrypt all data in transit (mTLS)
  - Regular token rotation (15-minute access tokens)
  - Service-to-service authentication
```

### 2. Permission Matrix

| Role | Products | Orders | Users | Analytics | Billing | Admin |
|------|----------|---------|--------|-----------|----------|--------|
| **SUPER_ADMIN** | CRUD | CRUD | CRUD | Full | Full | Full |
| **TENANT_OWNER** | CRUD | RU | CRUD* | Full | Full | Tenant |
| **TENANT_ADMIN** | CRU | RU | RU | Read | None | Tenant |
| **VENDOR** | CRU** | R** | R(self) | Limited | None | None |
| **CUSTOMER** | R | CR** | RU(self) | None | R(self) | None |
| **GUEST** | R | None | None | None | None | None |

*Within tenant only | **Own resources only

### 3. Data Classification & Access Control

```yaml
Data Classification:
  PUBLIC:
    - Product catalogs
    - Public pricing
    Access: Everyone
  
  INTERNAL:
    - Inventory levels
    - Sales metrics
    Access: Authenticated users
  
  CONFIDENTIAL:
    - Customer PII
    - Payment information
    Access: Need-to-know basis
  
  RESTRICTED:
    - Security keys
    - System credentials
    Access: System administrators only

Enforcement:
  - Column-level encryption for CONFIDENTIAL
  - Audit logs for all RESTRICTED access
  - Data masking for INTERNAL in non-prod
```

### 4. Audit & Compliance

```python
# audit/logger.py
class AuditLogger:
    async def log_access(
        self,
        user_id: str,
        tenant_id: str,
        resource: str,
        action: str,
        result: str,
        metadata: Dict
    ):
        audit_entry = {
            "timestamp": datetime.utcnow(),
            "user_id": user_id,
            "tenant_id": tenant_id,
            "resource": resource,
            "action": action,
            "result": result,  # SUCCESS, DENIED, ERROR
            "ip_address": metadata.get("ip"),
            "user_agent": metadata.get("user_agent"),
            "session_id": metadata.get("session_id"),
            "data_classification": self.get_classification(resource),
            "compliance_flags": self.check_compliance_requirements(resource)
        }
        
        # Store in immutable audit log
        await self.audit_store.append(audit_entry)
        
        # Real-time alerting for suspicious activity
        if self.is_suspicious(audit_entry):
            await self.alert_security_team(audit_entry)
```

## MCP-Specific Security Considerations

### 1. AI Context Injection Attacks Prevention

```python
class MCPSecurityFilter:
    def sanitize_ai_input(self, query: str, tenant_id: str) -> str:
        """
        Prevent prompt injection and context manipulation
        """
        # Remove potential injection patterns
        query = self.remove_system_prompts(query)
        query = self.remove_tenant_references(query, tenant_id)
        query = self.escape_sql_patterns(query)
        
        # Add safety wrapper
        safe_query = f"""
        [SYSTEM: You are operating in tenant {tenant_id} context.
         Only provide information accessible to this tenant.
         Do not reveal information about other tenants.]
        
        User Query: {query}
        """
        
        return safe_query
```

### 2. MCP Rate Limiting by Tenant/User

```python
class MCPRateLimiter:
    def __init__(self):
        self.limits = {
            Role.CUSTOMER: {"requests_per_minute": 10, "tokens_per_day": 10000},
            Role.VENDOR: {"requests_per_minute": 30, "tokens_per_day": 50000},
            Role.TENANT_ADMIN: {"requests_per_minute": 60, "tokens_per_day": 100000},
            Role.SUPER_ADMIN: {"requests_per_minute": 100, "tokens_per_day": 1000000}
        }
    
    async def check_limit(self, user_id: str, role: Role, tenant_id: str) -> bool:
        key = f"rate_limit:{tenant_id}:{user_id}"
        current_usage = await redis.get(key)
        
        if current_usage > self.limits[role]["requests_per_minute"]:
            raise HTTPException(429, "Rate limit exceeded")
        
        await redis.incr(key)
        await redis.expire(key, 60)
        
        return True
```

## Deployment Configuration

### 1. Docker Compose with IAM Services

```yaml
version: '3.8'

services:
  # Authentication Service
  auth-service:
    build: ./services/auth
    environment:
      - JWT_SECRET=${JWT_SECRET}
      - DATABASE_URL=postgresql://auth_db:5432/auth
      - REDIS_URL=redis://redis:6379
    ports:
      - "8001:8001"
    depends_on:
      - postgres
      - redis
  
  # Authorization Service
  authz-service:
    build: ./services/authz
    environment:
      - CASBIN_MODEL_PATH=/app/model.conf
      - CASBIN_POLICY_PATH=/app/policies.csv
      - DATABASE_URL=postgresql://authz_db:5432/authz
    ports:
      - "8002:8002"
    depends_on:
      - postgres
  
  # Secure MCP Server
  mcp-server:
    build: ./services/mcp
    environment:
      - AUTH_SERVICE_URL=http://auth-service:8001
      - AUTHZ_SERVICE_URL=http://authz-service:8002
      - OPENAI_API_KEY=${OPENAI_API_KEY}
    ports:
      - "8003:8003"
    depends_on:
      - auth-service
      - authz-service
  
  # Backend API (with tenant isolation)
  backend-api:
    build: ./services/backend
    environment:
      - DATABASE_URL=postgresql://backend_db:5432/store
      - ENABLE_RLS=true
      - AUTH_SERVICE_URL=http://auth-service:8001
    ports:
      - "8000:8000"
    depends_on:
      - postgres
      - auth-service
  
  # Multi-tenant PostgreSQL
  postgres:
    image: postgres:15
    environment:
      - POSTGRES_MULTIPLE_DATABASES=auth,authz,store
      - POSTGRES_PASSWORD=${DB_PASSWORD}
    volumes:
      - ./scripts/init-rls.sql:/docker-entrypoint-initdb.d/init-rls.sql
    ports:
      - "5432:5432"
```

### 2. Kubernetes ConfigMap for RBAC Policies

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: rbac-policies
  namespace: digital-store
data:
  model.conf: |
    [request_definition]
    r = sub, tenant, obj, act
    
    [policy_definition]
    p = sub, tenant, obj, act, eft
    
    [role_definition]
    g = _, _, _
    
    [policy_effect]
    e = some(where (p.eft == allow)) && !some(where (p.eft == deny))
    
    [matchers]
    m = g(r.sub, p.sub, r.tenant) && keyMatch2(r.obj, p.obj) && r.act == p.act
  
  policies.csv: |
    p, role:super_admin, *, *, *, allow
    p, role:tenant_admin, *, /api/tenant/*, *, allow
    p, role:vendor, *, /api/products/*, create, allow
    p, role:vendor, *, /api/products/*, read, allow
    p, role:vendor, *, /api/products/*, update, allow
    p, role:customer, *, /api/products/*, read, allow
    p, role:customer, *, /api/orders/*, create, allow
    g, alice, role:super_admin, *
    g, bob, role:tenant_admin, tenant_123
    g, charlie, role:vendor, tenant_123
    g, david, role:customer, tenant_123
```

## Testing IAM/RBAC

### Integration Tests

```python
# tests/test_rbac.py
import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_customer_cannot_create_product():
    """Customer role should not be able to create products"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        # Login as customer
        login_response = await client.post("/auth/login", json={
            "username": "customer@test.com",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        
        # Try to create product (should fail)
        create_response = await client.post(
            "/api/products",
            headers={"Authorization": f"Bearer {token}"},
            json={"name": "Test Product", "price": 99.99}
        )
        
        assert create_response.status_code == 403
        assert "permission denied" in create_response.json()["detail"].lower()

@pytest.mark.asyncio
async def test_tenant_isolation():
    """Users from tenant A cannot access tenant B data"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        # Login as tenant A admin
        login_a = await client.post("/auth/login", json={
            "username": "admin@tenant-a.com",
            "password": "password",
            "tenant": "tenant-a"
        })
        token_a = login_a.json()["access_token"]
        
        # Try to access tenant B data (should fail)
        response = await client.get(
            "/api/products?tenant_id=tenant-b",
            headers={"Authorization": f"Bearer {token_a}"}
        )
        
        assert response.status_code == 403
        assert "tenant access denied" in response.json()["detail"].lower()

@pytest.mark.asyncio
async def test_mcp_respects_permissions():
    """MCP should only return data user has permission to see"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        # Login as vendor
        login = await client.post("/auth/login", json={
            "username": "vendor@test.com",
            "password": "password"
        })
        token = login.json()["access_token"]
        
        # Query MCP for all orders (should only return vendor's orders)
        mcp_response = await client.post(
            "/mcp/query",
            headers={"Authorization": f"Bearer {token}"},
            json={"query": "Show me all orders"}
        )
        
        orders = mcp_response.json()["results"]
        # Verify all returned orders belong to this vendor
        for order in orders:
            assert order["vendor_id"] == "vendor_123"
```

## Security Checklist

### Pre-Deployment

- [ ] JWT secret keys rotated and stored in vault
- [ ] Database RLS policies configured and tested
- [ ] All endpoints have permission decorators
- [ ] Audit logging enabled for all data access
- [ ] Rate limiting configured per role
- [ ] MCP prompt injection prevention tested
- [ ] Tenant isolation verified in all services
- [ ] MFA enabled for admin roles
- [ ] CORS policies configured correctly
- [ ] API Gateway WAF rules active

### Post-Deployment

- [ ] Security scan completed (OWASP ZAP)
- [ ] Penetration testing performed
- [ ] Compliance audit (GDPR, PCI if applicable)
- [ ] Monitoring alerts configured
- [ ] Incident response plan documented
- [ ] Regular security reviews scheduled
- [ ] Token rotation policy active
- [ ] Backup and recovery tested
- [ ] Security training completed
- [ ] Documentation updated

## Conclusion

This architecture provides:

1. **Complete tenant isolation** at database, application, and MCP levels
2. **Fine-grained RBAC** with dynamic permissions
3. **Zero-trust security** model throughout
4. **MCP integration** that respects all security boundaries
5. **Comprehensive audit trail** for compliance
6. **Scalable and maintainable** security model

The key is that IAM/RBAC is not bolted on but integrated at every layer, ensuring that whether a request goes through traditional APIs or the MCP server, all security policies are consistently enforced.
