# Keycloak-Based IAM, RBAC & Multi-Tenant Architecture for DigitalStoreNew

## Complete Security Architecture with Keycloak & MCP Integration

### High-Level Architecture with Keycloak IAM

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
                    │  API Gateway │ (Kong/Traefik/Nginx)
                    │   + WAF      │
                    └──────┬──────┘
                           │
                ┌──────────▼──────────────────────────┐
                │         KEYCLOAK SERVER              │
                │  ┌────────────────────────────────┐ │
                │  │ • OAuth2/OIDC Provider         │ │
                │  │ • SAML 2.0 Provider            │ │
                │  │ • User Federation (LDAP/AD)    │ │
                │  │ • Identity Brokering           │ │
                │  │ • Multi-Realm Support          │ │
                │  │ • Client Management            │ │
                │  │ • Role & Group Management      │ │
                │  │ • Fine-Grained Permissions     │ │
                │  │ • Custom User Attributes       │ │
                │  │ • MFA/2FA Support              │ │
                │  └────────────────────────────────┘ │
                └──────────┬──────────────────────────┘
                           │ JWT Token with:
                           │ • user info
                           │ • realm roles
                           │ • client roles
                           │ • tenant_id (custom claim)
                           │ • permissions (if using UMA)
                           │
                    ┌──────▼──────────────┐
                    │  Token Validation &  │
                    │  Context Enrichment  │
                    │  Middleware          │
                    └──────┬───────────────┘
                           │
           ┌───────────────┼───────────────────┐
           │                                   │
    ┌──────▼──────────┐          ┌────────────▼──────────┐
    │  Backend APIs   │          │    MCP Server         │
    │  (Protected)    │          │  (Protected + AI)     │
    ├─────────────────┤          ├───────────────────────┤
    │ @KeycloakAuth   │          │ @KeycloakAuth        │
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

## Keycloak Configuration for Multi-Tenant Digital Store

### 1. Keycloak Realm Structure

```yaml
Keycloak Setup:
  Master Realm:
    Purpose: Keycloak administration only
    Users: Keycloak super admins
  
  DigitalStore Realm:  # Main realm for the application
    Purpose: Central authentication for all tenants
    Configuration:
      - Login Theme: digital-store-theme
      - Email Verification: Required
      - Password Policy: 
        - Minimum 12 characters
        - Must include uppercase, lowercase, number, special char
        - Password history: 5
      - Session Settings:
        - SSO Session Idle: 30 minutes
        - SSO Session Max: 8 hours
        - Access Token Lifespan: 5 minutes
        - Refresh Token: 30 minutes
      
  Tenant Isolation Strategy:
    Option 1: Single Realm with Groups (Recommended)
      - Use Groups to represent tenants
      - Custom attributes for tenant metadata
      - Role inheritance through groups
    
    Option 2: Realm per Tenant
      - Complete isolation
      - Higher resource usage
      - Complex cross-tenant operations
```

### 2. Keycloak Client Configuration

```json
{
  "clientId": "digital-store-backend",
  "name": "Digital Store Backend API",
  "protocol": "openid-connect",
  "clientAuthenticatorType": "client-secret",
  "secret": "${BACKEND_CLIENT_SECRET}",
  "standardFlowEnabled": false,
  "implicitFlowEnabled": false,
  "directAccessGrantsEnabled": false,
  "serviceAccountsEnabled": true,
  "authorizationServicesEnabled": true,
  "publicClient": false,
  "frontchannelLogout": false,
  "attributes": {
    "use.refresh.tokens": "true",
    "client_credentials.use_refresh_token": "true"
  }
}

{
  "clientId": "digital-store-frontend",
  "name": "Digital Store Frontend",
  "protocol": "openid-connect",
  "publicClient": true,
  "standardFlowEnabled": true,
  "implicitFlowEnabled": false,
  "directAccessGrantsEnabled": true,
  "redirectUris": [
    "https://store.example.com/*",
    "http://localhost:3000/*"
  ],
  "webOrigins": ["+"],
  "attributes": {
    "pkce.code.challenge.method": "S256",
    "post.logout.redirect.uris": "+"
  }
}

{
  "clientId": "mcp-server",
  "name": "MCP AI Server",
  "protocol": "openid-connect",
  "clientAuthenticatorType": "client-secret",
  "secret": "${MCP_CLIENT_SECRET}",
  "standardFlowEnabled": false,
  "serviceAccountsEnabled": true,
  "authorizationServicesEnabled": true,
  "attributes": {
    "use.refresh.tokens": "false"
  }
}
```

### 3. Role and Permission Model in Keycloak

```yaml
Realm Roles:  # Global roles
  - super_admin:
      description: "Platform super administrator"
      composite: true
      composites: [platform_admin, support]
  
  - platform_admin:
      description: "Platform administrator"
      attributes:
        permissions: ["platform:manage", "metrics:view_all"]
  
  - support:
      description: "Customer support agent"
      attributes:
        permissions: ["ticket:manage", "user:view_all"]

Client Roles:  # Application-specific roles
  digital-store-backend:
    - tenant_owner:
        description: "Tenant owner with full control"
        attributes:
          permissions: ["tenant:*", "billing:*"]
    
    - tenant_admin:
        description: "Tenant administrator"
        attributes:
          permissions: ["tenant:manage", "user:manage"]
    
    - vendor:
        description: "Product vendor"
        attributes:
          permissions: ["product:create", "product:edit", "order:view"]
    
    - customer:
        description: "Customer"
        attributes:
          permissions: ["product:view", "order:create", "order:view_own"]

Groups:  # Tenant representation
  /tenants:
    /tenant-abc-corp:
      attributes:
        tenant_id: "550e8400-e29b-41d4-a716-446655440001"
        tenant_name: "ABC Corporation"
        tenant_plan: "enterprise"
      subgroups:
        /admins:
          roles: [tenant_admin]
        /vendors:
          roles: [vendor]
        /customers:
          roles: [customer]
    
    /tenant-xyz-inc:
      attributes:
        tenant_id: "550e8400-e29b-41d4-a716-446655440002"
        tenant_name: "XYZ Inc"
        tenant_plan: "professional"
```

### 4. Custom Token Mapper for Tenant Context

```javascript
// Keycloak Script Mapper: Add Tenant Context to Token
// Mapper Type: Script Mapper
// Script Type: JavaScript

var ArrayList = Java.type("java.util.ArrayList");

function getTenantFromGroups(user) {
    var groups = user.getGroups();
    for each (var group in groups) {
        var path = group.getPath();
        if (path.startsWith("/tenants/")) {
            var tenantGroup = path.split("/")[2];
            return {
                id: group.getFirstAttribute("tenant_id"),
                name: group.getFirstAttribute("tenant_name"),
                plan: group.getFirstAttribute("tenant_plan"),
                group: tenantGroup
            };
        }
    }
    return null;
}

function getPermissionsFromRoles(user) {
    var permissions = new ArrayList();
    var roles = user.getRoleMappings();
    
    for each (var role in roles) {
        var rolePerms = role.getAttribute("permissions");
        if (rolePerms) {
            for each (var perm in rolePerms) {
                if (!permissions.contains(perm)) {
                    permissions.add(perm);
                }
            }
        }
    }
    return permissions;
}

// Main execution
var tenant = getTenantFromGroups(user);
var permissions = getPermissionsFromRoles(user);

if (tenant) {
    token.setOtherClaims("tenant_id", tenant.id);
    token.setOtherClaims("tenant_name", tenant.name);
    token.setOtherClaims("tenant_plan", tenant.plan);
}

token.setOtherClaims("permissions", permissions);
token.setOtherClaims("email_verified", user.isEmailVerified());
```

### 5. Backend Integration with Keycloak

```python
# backend/auth/keycloak_integration.py
from fastapi import FastAPI, Depends, HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from keycloak import KeycloakOpenID, KeycloakAdmin
from typing import Optional, Dict, List
import httpx
from functools import lru_cache

app = FastAPI()
security = HTTPBearer()

class KeycloakClient:
    def __init__(self):
        self.keycloak_openid = KeycloakOpenID(
            server_url=os.getenv("KEYCLOAK_SERVER_URL"),
            client_id=os.getenv("KEYCLOAK_CLIENT_ID"),
            realm_name=os.getenv("KEYCLOAK_REALM"),
            client_secret_key=os.getenv("KEYCLOAK_CLIENT_SECRET")
        )
        
        self.keycloak_admin = KeycloakAdmin(
            server_url=os.getenv("KEYCLOAK_SERVER_URL"),
            username=os.getenv("KEYCLOAK_ADMIN_USERNAME"),
            password=os.getenv("KEYCLOAK_ADMIN_PASSWORD"),
            realm_name=os.getenv("KEYCLOAK_REALM"),
            verify=True
        )
        
        # Cache JWKS for performance
        self._jwks_client = None
        self._public_key = None
    
    @lru_cache(maxsize=1)
    def get_public_key(self):
        """Get and cache Keycloak public key for token verification"""
        if not self._public_key:
            self._public_key = self.keycloak_openid.public_key()
        return self._public_key
    
    def decode_token(self, token: str) -> Dict:
        """
        Decode and validate Keycloak JWT token
        """
        try:
            # Decode token with Keycloak public key
            options = {"verify_signature": True, "verify_aud": True, "exp": True}
            decoded = self.keycloak_openid.decode_token(
                token, 
                key=self.get_public_key(),
                options=options
            )
            
            # Additional validation
            if not decoded.get("email_verified", False):
                raise HTTPException(403, "Email not verified")
            
            return decoded
            
        except Exception as e:
            raise HTTPException(401, f"Invalid token: {str(e)}")
    
    async def introspect_token(self, token: str) -> Dict:
        """
        Introspect token with Keycloak (for detailed validation)
        """
        introspection = self.keycloak_openid.introspect(token)
        
        if not introspection.get("active"):
            raise HTTPException(401, "Token is not active")
        
        return introspection
    
    def has_permission(self, token_claims: Dict, permission: str) -> bool:
        """
        Check if user has specific permission
        """
        permissions = token_claims.get("permissions", [])
        
        # Check exact match
        if permission in permissions:
            return True
        
        # Check wildcard permissions (e.g., "tenant:*" matches "tenant:manage")
        resource, action = permission.split(":")
        if f"{resource}:*" in permissions:
            return True
        
        return False
    
    def get_tenant_context(self, token_claims: Dict) -> Optional[Dict]:
        """
        Extract tenant context from token
        """
        if "tenant_id" in token_claims:
            return {
                "tenant_id": token_claims["tenant_id"],
                "tenant_name": token_claims.get("tenant_name"),
                "tenant_plan": token_claims.get("tenant_plan")
            }
        return None

# Singleton instance
keycloak_client = KeycloakClient()

# Dependency injection for protected endpoints
async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Security(security)
) -> Dict:
    """
    Validate token and return user context
    """
    token = credentials.credentials
    
    # Decode and validate token
    claims = keycloak_client.decode_token(token)
    
    # Enrich with tenant context
    tenant = keycloak_client.get_tenant_context(claims)
    
    return {
        "user_id": claims["sub"],
        "username": claims.get("preferred_username"),
        "email": claims.get("email"),
        "realm_roles": claims.get("realm_access", {}).get("roles", []),
        "client_roles": claims.get("resource_access", {})
            .get(os.getenv("KEYCLOAK_CLIENT_ID"), {})
            .get("roles", []),
        "permissions": claims.get("permissions", []),
        "tenant": tenant,
        "token": token
    }

# Permission-based authorization decorator
def require_permission(permission: str):
    """
    Decorator to check permissions
    """
    async def permission_checker(
        user: Dict = Depends(get_current_user)
    ):
        if not keycloak_client.has_permission(user, permission):
            raise HTTPException(
                403, 
                f"Permission denied. Required: {permission}"
            )
        return user
    return permission_checker

# Tenant isolation middleware
class TenantIsolationMiddleware:
    """
    Middleware to set tenant context for database queries
    """
    def __init__(self, app):
        self.app = app
    
    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            # Extract token from headers
            headers = dict(scope["headers"])
            auth_header = headers.get(b"authorization", b"").decode()
            
            if auth_header.startswith("Bearer "):
                token = auth_header.split(" ")[1]
                try:
                    claims = keycloak_client.decode_token(token)
                    tenant_id = claims.get("tenant_id")
                    
                    if tenant_id:
                        # Set tenant context for database session
                        scope["state"] = scope.get("state", {})
                        scope["state"]["tenant_id"] = tenant_id
                except:
                    pass  # Invalid token will be handled by endpoint
        
        await self.app(scope, receive, send)

# Apply middleware
app.add_middleware(TenantIsolationMiddleware)

# Example protected endpoints
@app.get("/api/products")
async def list_products(
    user: Dict = Depends(require_permission("product:view")),
    db: Session = Depends(get_db)
):
    """
    List products with tenant isolation
    """
    tenant_id = user["tenant"]["tenant_id"] if user["tenant"] else None
    
    if tenant_id:
        # Set PostgreSQL session variable for RLS
        db.execute(f"SET LOCAL app.current_tenant = '{tenant_id}'")
    
    products = db.query(Product).all()
    return products

@app.post("/api/products")
async def create_product(
    product: ProductCreate,
    user: Dict = Depends(require_permission("product:create")),
    db: Session = Depends(get_db)
):
    """
    Create product with tenant association
    """
    tenant_id = user["tenant"]["tenant_id"]
    if not tenant_id:
        raise HTTPException(400, "Tenant context required")
    
    new_product = Product(
        **product.dict(),
        tenant_id=tenant_id,
        created_by=user["user_id"]
    )
    db.add(new_product)
    db.commit()
    
    return new_product
```

### 6. MCP Server Integration with Keycloak

```python
# mcp_server/keycloak_secure_mcp.py
from mcp import MCPServer
from typing import Dict, List, Optional
import httpx

class KeycloakSecureMCPServer(MCPServer):
    def __init__(self):
        super().__init__("digital-store-mcp")
        self.keycloak_client = KeycloakClient()
        self.setup_tools()
    
    async def handle_request(
        self,
        request: Dict,
        auth_token: str
    ) -> Dict:
        """
        Process MCP request with Keycloak authentication
        """
        # Validate token with Keycloak
        try:
            claims = self.keycloak_client.decode_token(auth_token)
        except Exception as e:
            return {"error": "Authentication failed", "details": str(e)}
        
        # Extract user and tenant context
        user_context = {
            "user_id": claims["sub"],
            "username": claims.get("preferred_username"),
            "email": claims.get("email"),
            "permissions": claims.get("permissions", []),
            "tenant_id": claims.get("tenant_id"),
            "tenant_name": claims.get("tenant_name")
        }
        
        # Check if user has permission to use MCP
        if not self.has_mcp_access(user_context["permissions"]):
            return {"error": "Access denied to MCP services"}
        
        # Apply rate limiting based on tenant plan
        tenant_plan = claims.get("tenant_plan", "free")
        if not await self.check_rate_limit(user_context["tenant_id"], tenant_plan):
            return {"error": "Rate limit exceeded for your plan"}
        
        # Inject security context into AI prompt
        secure_request = self.inject_security_context(request, user_context)
        
        # Process with AI
        response = await self.process_with_ai(secure_request)
        
        # Filter response based on permissions
        filtered_response = self.filter_response(response, user_context)
        
        # Audit log
        await self.audit_log(user_context, request, filtered_response)
        
        return filtered_response
    
    def inject_security_context(
        self, 
        request: Dict, 
        user_context: Dict
    ) -> Dict:
        """
        Inject tenant and permission context into AI request
        """
        tenant_filter = ""
        if user_context["tenant_id"]:
            tenant_filter = f"AND tenant_id = '{user_context['tenant_id']}'"
        
        # Build permission-based data access rules
        data_access_rules = self.build_data_access_rules(
            user_context["permissions"]
        )
        
        enhanced_prompt = f"""
        [SYSTEM CONTEXT]
        User: {user_context['username']} (ID: {user_context['user_id']})
        Tenant: {user_context['tenant_name']} (ID: {user_context['tenant_id']})
        Permissions: {', '.join(user_context['permissions'])}
        
        [DATA ACCESS RULES]
        {data_access_rules}
        
        [SECURITY CONSTRAINTS]
        - Only access data where tenant_id = '{user_context['tenant_id']}'
        - Respect permission boundaries
        - Do not reveal data from other tenants
        - Apply row-level filtering
        
        [USER REQUEST]
        {request['query']}
        
        [SQL FILTER TO APPLY]
        WHERE 1=1 {tenant_filter}
        """
        
        return {
            **request,
            "enhanced_prompt": enhanced_prompt,
            "security_context": user_context
        }
    
    def build_data_access_rules(self, permissions: List[str]) -> str:
        """
        Build data access rules based on permissions
        """
        rules = []
        
        if "product:view" in permissions:
            rules.append("Can view all products in tenant")
        else:
            rules.append("Cannot view products")
        
        if "order:view" in permissions:
            rules.append("Can view all orders in tenant")
        elif "order:view_own" in permissions:
            rules.append("Can only view own orders")
        else:
            rules.append("Cannot view orders")
        
        if "customer:view_all" in permissions:
            rules.append("Can view all customer data")
        elif "customer:view_own" in permissions:
            rules.append("Can only view own customer data")
        
        if "analytics:export" in permissions:
            rules.append("Can export analytics data")
        
        return "\n".join(f"- {rule}" for rule in rules)
    
    def has_mcp_access(self, permissions: List[str]) -> bool:
        """
        Check if user has permission to use MCP features
        """
        mcp_permissions = [
            "mcp:use",
            "ai:chat",
            "search:natural_language"
        ]
        
        return any(perm in permissions for perm in mcp_permissions)
    
    async def check_rate_limit(
        self, 
        tenant_id: str, 
        tenant_plan: str
    ) -> bool:
        """
        Check rate limits based on tenant plan
        """
        limits = {
            "free": {"requests_per_hour": 10, "tokens_per_day": 1000},
            "professional": {"requests_per_hour": 100, "tokens_per_day": 10000},
            "enterprise": {"requests_per_hour": 1000, "tokens_per_day": 100000}
        }
        
        plan_limits = limits.get(tenant_plan, limits["free"])
        
        # Check against Redis
        key = f"rate_limit:{tenant_id}"
        current_count = await redis.incr(key)
        
        if current_count == 1:
            await redis.expire(key, 3600)  # 1 hour expiry
        
        return current_count <= plan_limits["requests_per_hour"]
```

### 7. Frontend Integration with Keycloak

```typescript
// frontend/auth/keycloak-config.ts
import Keycloak from 'keycloak-js';

const keycloakConfig = {
  url: process.env.NEXT_PUBLIC_KEYCLOAK_URL,
  realm: process.env.NEXT_PUBLIC_KEYCLOAK_REALM,
  clientId: process.env.NEXT_PUBLIC_KEYCLOAK_CLIENT_ID,
};

const keycloak = new Keycloak(keycloakConfig);

// Initialize Keycloak
export const initKeycloak = async () => {
  try {
    const authenticated = await keycloak.init({
      onLoad: 'login-required',
      checkLoginIframe: false,
      pkceMethod: 'S256',
      silentCheckSsoRedirectUri: 
        window.location.origin + '/silent-check-sso.html'
    });
    
    if (authenticated) {
      console.log('User is authenticated');
      localStorage.setItem('token', keycloak.token);
      
      // Refresh token when it expires
      setInterval(() => {
        keycloak.updateToken(30).then((refreshed) => {
          if (refreshed) {
            localStorage.setItem('token', keycloak.token);
          }
        });
      }, 30000);
    }
    
    return authenticated;
  } catch (error) {
    console.error('Keycloak init failed', error);
    return false;
  }
};

// Auth Hook
import { useEffect, useState } from 'react';

export const useKeycloak = () => {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(null);
  const [permissions, setPermissions] = useState([]);
  
  useEffect(() => {
    const init = async () => {
      const auth = await initKeycloak();
      setIsAuthenticated(auth);
      
      if (auth) {
        setToken(keycloak.token);
        setUser(keycloak.tokenParsed);
        setPermissions(keycloak.tokenParsed.permissions || []);
      }
    };
    
    init();
  }, []);
  
  const hasPermission = (permission: string): boolean => {
    return permissions.includes(permission);
  };
  
  const logout = () => {
    keycloak.logout();
  };
  
  return {
    isAuthenticated,
    user,
    token,
    permissions,
    hasPermission,
    logout,
    keycloak
  };
};

// Protected Route Component
export const ProtectedRoute: React.FC<{
  permission?: string;
  children: React.ReactNode;
}> = ({ permission, children }) => {
  const { isAuthenticated, hasPermission } = useKeycloak();
  const router = useRouter();
  
  useEffect(() => {
    if (!isAuthenticated) {
      router.push('/login');
    } else if (permission && !hasPermission(permission)) {
      router.push('/unauthorized');
    }
  }, [isAuthenticated, permission]);
  
  if (!isAuthenticated) {
    return <div>Loading...</div>;
  }
  
  if (permission && !hasPermission(permission)) {
    return <div>Unauthorized</div>;
  }
  
  return <>{children}</>;
};

// API Client with Keycloak token
class SecureAPIClient {
  private baseURL: string;
  
  constructor(baseURL: string) {
    this.baseURL = baseURL;
  }
  
  private async getHeaders(): Promise<HeadersInit> {
    const token = localStorage.getItem('token');
    return {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`
    };
  }
  
  async get(path: string) {
    const response = await fetch(`${this.baseURL}${path}`, {
      headers: await this.getHeaders()
    });
    
    if (response.status === 401) {
      // Token expired, refresh
      await keycloak.updateToken(5);
      localStorage.setItem('token', keycloak.token);
      
      // Retry request
      return this.get(path);
    }
    
    return response.json();
  }
  
  async post(path: string, data: any) {
    const response = await fetch(`${this.baseURL}${path}`, {
      method: 'POST',
      headers: await this.getHeaders(),
      body: JSON.stringify(data)
    });
    
    if (response.status === 401) {
      await keycloak.updateToken(5);
      localStorage.setItem('token', keycloak.token);
      return this.post(path, data);
    }
    
    return response.json();
  }
}

export const apiClient = new SecureAPIClient(
  process.env.NEXT_PUBLIC_API_URL
);
```

### 8. Docker Compose with Keycloak

```yaml
version: '3.8'

services:
  # Keycloak Server
  keycloak:
    image: quay.io/keycloak/keycloak:22.0
    container_name: keycloak
    environment:
      - KEYCLOAK_ADMIN=admin
      - KEYCLOAK_ADMIN_PASSWORD=${KEYCLOAK_ADMIN_PASSWORD}
      - KC_DB=postgres
      - KC_DB_URL=jdbc:postgresql://keycloak-db:5432/keycloak
      - KC_DB_USERNAME=keycloak
      - KC_DB_PASSWORD=${KEYCLOAK_DB_PASSWORD}
      - KC_HOSTNAME=auth.digitalstore.local
      - KC_HOSTNAME_STRICT=false
      - KC_HOSTNAME_STRICT_HTTPS=false
      - KC_HTTP_ENABLED=true
      - KC_PROXY=edge
      - KC_HEALTH_ENABLED=true
      - KC_METRICS_ENABLED=true
    command:
      - start-dev
      - --import-realm
    volumes:
      - ./keycloak/realm-export.json:/opt/keycloak/data/import/realm.json
      - ./keycloak/themes:/opt/keycloak/themes
    ports:
      - "8080:8080"
      - "8443:8443"
    depends_on:
      - keycloak-db
    networks:
      - digital-store-network
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8080/health"]
      interval: 30s
      timeout: 3s
      retries: 3

  # Keycloak Database
  keycloak-db:
    image: postgres:15
    container_name: keycloak-db
    environment:
      - POSTGRES_DB=keycloak
      - POSTGRES_USER=keycloak
      - POSTGRES_PASSWORD=${KEYCLOAK_DB_PASSWORD}
    volumes:
      - keycloak-db-data:/var/lib/postgresql/data
    networks:
      - digital-store-network

  # Backend API with Keycloak integration
  backend-api:
    build: ./services/backend
    container_name: backend-api
    environment:
      - KEYCLOAK_SERVER_URL=http://keycloak:8080
      - KEYCLOAK_REALM=digitalstore
      - KEYCLOAK_CLIENT_ID=digital-store-backend
      - KEYCLOAK_CLIENT_SECRET=${BACKEND_CLIENT_SECRET}
      - DATABASE_URL=postgresql://app:${DB_PASSWORD}@postgres:5432/digitalstore
      - ENABLE_RLS=true
    ports:
      - "8000:8000"
    depends_on:
      - keycloak
      - postgres
    networks:
      - digital-store-network

  # MCP Server with Keycloak
  mcp-server:
    build: ./services/mcp
    container_name: mcp-server
    environment:
      - KEYCLOAK_SERVER_URL=http://keycloak:8080
      - KEYCLOAK_REALM=digitalstore
      - KEYCLOAK_CLIENT_ID=mcp-server
      - KEYCLOAK_CLIENT_SECRET=${MCP_CLIENT_SECRET}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - REDIS_URL=redis://redis:6379
    ports:
      - "8003:8003"
    depends_on:
      - keycloak
      - redis
    networks:
      - digital-store-network

  # Frontend with Keycloak
  frontend:
    build: ./services/frontend
    container_name: frontend
    environment:
      - NEXT_PUBLIC_KEYCLOAK_URL=http://localhost:8080
      - NEXT_PUBLIC_KEYCLOAK_REALM=digitalstore
      - NEXT_PUBLIC_KEYCLOAK_CLIENT_ID=digital-store-frontend
      - NEXT_PUBLIC_API_URL=http://localhost:8000
      - NEXT_PUBLIC_MCP_URL=http://localhost:8003
    ports:
      - "3000:3000"
    depends_on:
      - keycloak
      - backend-api
    networks:
      - digital-store-network

  # Application Database
  postgres:
    image: postgres:15
    container_name: postgres
    environment:
      - POSTGRES_DB=digitalstore
      - POSTGRES_USER=app
      - POSTGRES_PASSWORD=${DB_PASSWORD}
    volumes:
      - ./scripts/init-rls.sql:/docker-entrypoint-initdb.d/01-init-rls.sql
      - postgres-data:/var/lib/postgresql/data
    networks:
      - digital-store-network

  # Redis for caching and rate limiting
  redis:
    image: redis:7-alpine
    container_name: redis
    command: redis-server --appendonly yes
    volumes:
      - redis-data:/data
    networks:
      - digital-store-network

  # Nginx Reverse Proxy (optional, for production-like setup)
  nginx:
    image: nginx:alpine
    container_name: nginx
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf
      - ./nginx/sites-enabled:/etc/nginx/sites-enabled
    ports:
      - "80:80"
      - "443:443"
    depends_on:
      - keycloak
      - frontend
      - backend-api
    networks:
      - digital-store-network

volumes:
  keycloak-db-data:
  postgres-data:
  redis-data:

networks:
  digital-store-network:
    driver: bridge
```

### 9. Keycloak Admin Operations

```python
# admin/keycloak_admin.py
from keycloak import KeycloakAdmin
from typing import Dict, List

class TenantManager:
    def __init__(self):
        self.keycloak_admin = KeycloakAdmin(
            server_url=os.getenv("KEYCLOAK_SERVER_URL"),
            username=os.getenv("KEYCLOAK_ADMIN_USERNAME"),
            password=os.getenv("KEYCLOAK_ADMIN_PASSWORD"),
            realm_name=os.getenv("KEYCLOAK_REALM"),
            verify=True
        )
    
    def create_tenant(self, tenant_data: Dict) -> str:
        """
        Create a new tenant with group structure
        """
        # Create tenant group
        tenant_group = {
            "name": f"tenant-{tenant_data['slug']}",
            "path": f"/tenants/tenant-{tenant_data['slug']}",
            "attributes": {
                "tenant_id": tenant_data["id"],
                "tenant_name": tenant_data["name"],
                "tenant_plan": tenant_data["plan"],
                "created_at": datetime.utcnow().isoformat()
            }
        }
        group_id = self.keycloak_admin.create_group(tenant_group)
        
        # Create subgroups
        subgroups = ["admins", "vendors", "customers"]
        for subgroup in subgroups:
            self.keycloak_admin.create_group({
                "name": subgroup,
                "path": f"{tenant_group['path']}/{subgroup}"
            }, parent=group_id)
        
        return group_id
    
    def add_user_to_tenant(
        self, 
        user_id: str, 
        tenant_id: str, 
        role: str
    ):
        """
        Add user to tenant with specific role
        """
        # Find tenant group
        groups = self.keycloak_admin.get_groups()
        tenant_group = None
        
        for group in groups:
            if group.get("attributes", {}).get("tenant_id") == tenant_id:
                tenant_group = group
                break
        
        if not tenant_group:
            raise ValueError(f"Tenant {tenant_id} not found")
        
        # Find role subgroup
        subgroups = self.keycloak_admin.get_group_children(
            tenant_group["id"]
        )
        role_group = None
        
        role_mapping = {
            "admin": "admins",
            "vendor": "vendors",
            "customer": "customers"
        }
        
        for subgroup in subgroups:
            if subgroup["name"] == role_mapping.get(role):
                role_group = subgroup
                break
        
        if role_group:
            # Add user to group
            self.keycloak_admin.group_user_add(
                user_id, 
                role_group["id"]
            )
            
            # Assign client role
            client_id = self.keycloak_admin.get_client_id(
                "digital-store-backend"
            )
            role_rep = self.keycloak_admin.get_client_role(
                client_id, 
                role
            )
            self.keycloak_admin.assign_client_role(
                client_id=client_id,
                user_id=user_id,
                roles=[role_rep]
            )
    
    def create_user_with_tenant(
        self, 
        user_data: Dict, 
        tenant_id: str, 
        role: str
    ) -> str:
        """
        Create new user and assign to tenant
        """
        # Create user in Keycloak
        user = {
            "username": user_data["username"],
            "email": user_data["email"],
            "firstName": user_data.get("first_name"),
            "lastName": user_data.get("last_name"),
            "enabled": True,
            "emailVerified": False,
            "credentials": [{
                "type": "password",
                "value": user_data["password"],
                "temporary": True
            }],
            "attributes": {
                "tenant_id": tenant_id,
                "created_by": "system"
            }
        }
        
        user_id = self.keycloak_admin.create_user(user)
        
        # Add to tenant
        self.add_user_to_tenant(user_id, tenant_id, role)
        
        # Send verification email
        self.keycloak_admin.send_verify_email(user_id)
        
        return user_id
```

## Summary of Keycloak Integration

### Key Benefits of Using Keycloak:

1. **Enterprise-Grade IAM**: OAuth2, OIDC, SAML support out of the box
2. **Multi-Realm Support**: Can isolate tenants completely if needed
3. **Fine-Grained Authorization**: UMA 2.0 support for complex permissions
4. **Identity Brokering**: Connect to external IdPs (Google, GitHub, LDAP)
5. **Built-in MFA**: TOTP, WebAuthn support
6. **Admin REST API**: Programmatic user and tenant management
7. **Token Customization**: Script mappers for custom claims
8. **High Availability**: Clustering support for production

### Architecture Changes from Generic IAM:

1. **Keycloak replaces custom AuthN/AuthZ services**
2. **Token validation uses Keycloak's public key**
3. **Tenant context stored in Keycloak groups**
4. **Permissions managed through Keycloak roles and attributes**
5. **User management through Keycloak Admin API**
6. **Session management handled by Keycloak**

### Security Flow:

```
1. User → Frontend (Keycloak JS adapter)
2. Frontend → Keycloak (PKCE flow)
3. Keycloak → User (Login page)
4. User → Keycloak (Credentials + MFA)
5. Keycloak → Frontend (Access token with claims)
6. Frontend → Backend/MCP (Bearer token)
7. Backend/MCP → Keycloak (Token validation)
8. Backend/MCP → Database (With tenant context)
```

This architecture provides enterprise-grade security with Keycloak while maintaining the hybrid MCP approach for AI-enhanced features!
