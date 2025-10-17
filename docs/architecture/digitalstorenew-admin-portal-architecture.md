# Admin Portal & Service Management Architecture for DigitalStoreNew

## Complete Self-Service Admin System with Dynamic Service Creation

### High-Level Admin Portal Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     ADMIN PORTAL SYSTEM                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                  Admin UI Components                      │   │
│  ├─────────────────────────────────────────────────────────┤   │
│  │ Platform Admin │ Tenant Admin │ Developer Portal │ IAM   │   │
│  └──────┬──────────────┬──────────────┬─────────────┬──────┘   │
│         │              │              │             │           │
│  ┌──────▼──────────────▼──────────────▼─────────────▼──────┐   │
│  │                 Admin API Gateway                         │   │
│  │            (Role-based access control)                    │   │
│  └──────────────────────┬────────────────────────────────────┘   │
│                         │                                        │
│  ┌──────────────────────▼────────────────────────────────────┐   │
│  │                 Admin Service Layer                        │   │
│  ├────────────────────────────────────────────────────────────┤   │
│  │                                                             │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │   │
│  │  │ Role Manager │  │Service Builder│  │ App Creator   │   │   │
│  │  └──────────────┘  └──────────────┘  └──────────────┘   │   │
│  │                                                             │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │   │
│  │  │Tenant Manager│  │ API Registry  │  │Config Manager│   │   │
│  │  └──────────────┘  └──────────────┘  └──────────────┘   │   │
│  │                                                             │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │   │
│  │  │Billing Config│  │ Marketplace  │  │ Monitoring   │   │   │
│  │  └──────────────┘  └──────────────┘  └──────────────┘   │   │
│  │                                                             │   │
│  └──────────────────────┬────────────────────────────────────┘   │
│                         │                                        │
└─────────────────────────┼────────────────────────────────────────┘
                          │
          ┌───────────────▼────────────────────┐
          │   Service Orchestration Engine      │
          │  • Dynamic Service Deployment       │
          │  • Container Management (K8s)       │
          │  • Service Mesh Configuration      │
          │  • Auto-scaling & Load Balancing   │
          └────────────────────────────────────┘
```

## 1. Platform Admin Dashboard

### Super Admin Capabilities

```typescript
// admin-portal/src/pages/platform-admin/dashboard.tsx
import { useState, useEffect } from 'react';
import { useKeycloak } from '@/hooks/useKeycloak';
import { AdminAPI } from '@/services/admin-api';

export const PlatformAdminDashboard = () => {
  const { hasPermission } = useKeycloak();
  const [metrics, setMetrics] = useState(null);
  
  if (!hasPermission('platform:super_admin')) {
    return <Unauthorized />;
  }
  
  return (
    <AdminLayout>
      {/* Platform Overview */}
      <MetricsGrid>
        <MetricCard title="Total Tenants" value={metrics.totalTenants} />
        <MetricCard title="Active Services" value={metrics.activeServices} />
        <MetricCard title="API Calls Today" value={metrics.apiCalls} />
        <MetricCard title="Revenue MTD" value={metrics.revenue} />
      </MetricsGrid>
      
      {/* Quick Actions */}
      <QuickActions>
        <ActionButton icon="plus" onClick={() => navigate('/admin/tenants/new')}>
          Create Tenant
        </ActionButton>
        <ActionButton icon="service" onClick={() => navigate('/admin/services/new')}>
          Deploy Service
        </ActionButton>
        <ActionButton icon="users" onClick={() => navigate('/admin/roles')}>
          Manage Roles
        </ActionButton>
        <ActionButton icon="api" onClick={() => navigate('/admin/api-keys')}>
          API Management
        </ActionButton>
      </QuickActions>
      
      {/* Management Sections */}
      <TabPanel>
        <Tab label="Services" component={<ServiceManager />} />
        <Tab label="Tenants" component={<TenantManager />} />
        <Tab label="Apps" component={<AppManager />} />
        <Tab label="Billing" component={<BillingManager />} />
        <Tab label="Monitoring" component={<SystemMonitoring />} />
      </TabPanel>
    </AdminLayout>
  );
};
```

## 2. Role & Permission Management UI

### Dynamic Role Configuration System

```typescript
// admin-portal/src/components/RoleManager.tsx
interface RoleManagerProps {
  tenantId?: string;
}

export const RoleManager: React.FC<RoleManagerProps> = ({ tenantId }) => {
  const [roles, setRoles] = useState<Role[]>([]);
  const [permissions, setPermissions] = useState<Permission[]>([]);
  const [editingRole, setEditingRole] = useState<Role | null>(null);
  
  return (
    <div className="role-manager">
      <Header>
        <h2>Role & Permission Management</h2>
        <Button onClick={() => setEditingRole(new Role())}>
          Create New Role
        </Button>
      </Header>
      
      {/* Role List */}
      <RoleGrid>
        {roles.map(role => (
          <RoleCard key={role.id}>
            <h3>{role.name}</h3>
            <p>{role.description}</p>
            <PermissionBadges>
              {role.permissions.slice(0, 3).map(perm => (
                <Badge key={perm}>{perm}</Badge>
              ))}
              {role.permissions.length > 3 && (
                <Badge>+{role.permissions.length - 3} more</Badge>
              )}
            </PermissionBadges>
            <Actions>
              <IconButton icon="edit" onClick={() => editRole(role)} />
              <IconButton icon="copy" onClick={() => cloneRole(role)} />
              <IconButton icon="delete" onClick={() => deleteRole(role)} />
            </Actions>
          </RoleCard>
        ))}
      </RoleGrid>
      
      {/* Role Editor Modal */}
      {editingRole && (
        <RoleEditorModal
          role={editingRole}
          allPermissions={permissions}
          onSave={handleSaveRole}
          onClose={() => setEditingRole(null)}
        />
      )}
    </div>
  );
};

// Role Editor Component
const RoleEditorModal: React.FC<RoleEditorProps> = ({ 
  role, 
  allPermissions, 
  onSave 
}) => {
  const [formData, setFormData] = useState(role);
  const [selectedPermissions, setSelectedPermissions] = useState<Set<string>>(
    new Set(role.permissions)
  );
  
  // Group permissions by resource
  const permissionGroups = groupBy(allPermissions, 'resource');
  
  return (
    <Modal size="large" title={role.id ? 'Edit Role' : 'Create New Role'}>
      <Form onSubmit={handleSubmit}>
        <FormSection>
          <TextField
            label="Role Name"
            value={formData.name}
            onChange={(e) => setFormData({...formData, name: e.target.value})}
            required
          />
          
          <TextField
            label="Description"
            value={formData.description}
            onChange={(e) => setFormData({...formData, description: e.target.value})}
            multiline
          />
          
          <SelectField
            label="Role Type"
            value={formData.type}
            options={[
              { value: 'global', label: 'Global Role' },
              { value: 'tenant', label: 'Tenant Role' },
              { value: 'service', label: 'Service-Specific Role' }
            ]}
          />
        </FormSection>
        
        <FormSection>
          <h3>Permissions</h3>
          <PermissionSelector>
            {Object.entries(permissionGroups).map(([resource, perms]) => (
              <PermissionGroup key={resource}>
                <GroupHeader>
                  <Checkbox
                    checked={allSelected(resource)}
                    indeterminate={someSelected(resource)}
                    onChange={() => toggleResourcePermissions(resource)}
                  />
                  <span>{resource}</span>
                </GroupHeader>
                <PermissionList>
                  {perms.map(permission => (
                    <PermissionItem key={permission.id}>
                      <Checkbox
                        checked={selectedPermissions.has(permission.key)}
                        onChange={() => togglePermission(permission.key)}
                      />
                      <label>
                        <strong>{permission.action}</strong>
                        <small>{permission.description}</small>
                      </label>
                    </PermissionItem>
                  ))}
                </PermissionList>
              </PermissionGroup>
            ))}
          </PermissionSelector>
        </FormSection>
        
        <FormSection>
          <h3>Advanced Settings</h3>
          <JsonEditor
            label="Custom Attributes"
            value={formData.attributes}
            onChange={(value) => setFormData({...formData, attributes: value})}
            schema={roleAttributeSchema}
          />
        </FormSection>
        
        <FormActions>
          <Button variant="secondary" onClick={onClose}>Cancel</Button>
          <Button variant="primary" type="submit">Save Role</Button>
        </FormActions>
      </Form>
    </Modal>
  );
};
```

### Backend Role Management API

```python
# admin_service/role_manager.py
from fastapi import APIRouter, Depends, HTTPException
from typing import List, Dict, Optional
from keycloak import KeycloakAdmin

router = APIRouter(prefix="/api/admin/roles")

class RoleManagementService:
    def __init__(self):
        self.keycloak = KeycloakAdmin(...)
        
    async def create_custom_role(
        self,
        role_data: RoleCreate,
        user: User = Depends(require_admin)
    ) -> Role:
        """
        Create a new role with custom permissions
        """
        # Validate permissions exist
        valid_permissions = await self.validate_permissions(
            role_data.permissions
        )
        
        # Create role in Keycloak
        if role_data.scope == "realm":
            role_id = self.keycloak.create_realm_role({
                "name": role_data.name,
                "description": role_data.description,
                "attributes": {
                    "permissions": json.dumps(role_data.permissions),
                    "created_by": user.id,
                    "created_at": datetime.utcnow().isoformat()
                }
            })
        else:
            # Client-specific role
            client_id = self.keycloak.get_client_id(role_data.client)
            role_id = self.keycloak.create_client_role(
                client_id,
                {
                    "name": role_data.name,
                    "description": role_data.description,
                    "attributes": role_data.attributes
                }
            )
        
        # Store extended metadata in database
        db_role = await self.store_role_metadata(role_id, role_data)
        
        # Audit log
        await self.audit_log.record({
            "action": "role_created",
            "role_id": role_id,
            "created_by": user.id,
            "permissions_count": len(role_data.permissions)
        })
        
        return db_role
    
    async def create_composite_role(
        self,
        name: str,
        base_roles: List[str],
        additional_permissions: List[str]
    ) -> Role:
        """
        Create a composite role from existing roles
        """
        # Get all permissions from base roles
        all_permissions = set()
        for role_name in base_roles:
            role = self.keycloak.get_realm_role(role_name)
            role_perms = json.loads(
                role.get("attributes", {}).get("permissions", "[]")
            )
            all_permissions.update(role_perms)
        
        # Add additional permissions
        all_permissions.update(additional_permissions)
        
        # Create the composite role
        return await self.create_custom_role(
            RoleCreate(
                name=name,
                description=f"Composite role based on: {', '.join(base_roles)}",
                permissions=list(all_permissions),
                composite=True,
                composites=base_roles
            )
        )

@router.post("/roles")
async def create_role(
    role_data: RoleCreate,
    user: User = Depends(require_permission("role:create"))
):
    return await role_service.create_custom_role(role_data, user)

@router.put("/roles/{role_id}/permissions")
async def update_role_permissions(
    role_id: str,
    permissions: List[str],
    user: User = Depends(require_permission("role:edit"))
):
    """
    Update permissions for an existing role
    """
    # Get current role
    role = await role_service.get_role(role_id)
    
    # Calculate changes
    current_perms = set(role.permissions)
    new_perms = set(permissions)
    added = new_perms - current_perms
    removed = current_perms - new_perms
    
    # Update in Keycloak
    await role_service.update_role_permissions(role_id, permissions)
    
    # Audit log with changes
    await audit_log.record({
        "action": "role_permissions_updated",
        "role_id": role_id,
        "added_permissions": list(added),
        "removed_permissions": list(removed),
        "updated_by": user.id
    })
    
    return {"status": "updated", "permissions": permissions}
```

## 3. Service Builder & App Creator

### Visual Service Builder UI

```typescript
// admin-portal/src/components/ServiceBuilder.tsx
interface ServiceBuilderProps {
  tenantId: string;
}

export const ServiceBuilder: React.FC<ServiceBuilderProps> = ({ tenantId }) => {
  const [serviceConfig, setServiceConfig] = useState<ServiceConfig>({
    name: '',
    type: 'api',
    runtime: 'nodejs',
    resources: {},
    endpoints: [],
    dependencies: [],
    environment: {}
  });
  
  return (
    <ServiceBuilderContainer>
      <Header>
        <h2>Service Builder</h2>
        <ServiceTypeSelector>
          <TypeButton 
            active={serviceConfig.type === 'api'}
            onClick={() => setServiceType('api')}
          >
            <Icon name="api" />
            REST API
          </TypeButton>
          <TypeButton 
            active={serviceConfig.type === 'graphql'}
            onClick={() => setServiceType('graphql')}
          >
            <Icon name="graphql" />
            GraphQL
          </TypeButton>
          <TypeButton 
            active={serviceConfig.type === 'websocket'}
            onClick={() => setServiceType('websocket')}
          >
            <Icon name="websocket" />
            WebSocket
          </TypeButton>
          <TypeButton 
            active={serviceConfig.type === 'worker'}
            onClick={() => setServiceType('worker')}
          >
            <Icon name="worker" />
            Background Worker
          </TypeButton>
        </ServiceTypeSelector>
      </Header>
      
      <BuilderLayout>
        {/* Left Panel: Configuration */}
        <ConfigPanel>
          <Section title="Basic Configuration">
            <TextField
              label="Service Name"
              value={serviceConfig.name}
              onChange={(e) => updateConfig('name', e.target.value)}
              pattern="^[a-z][a-z0-9-]*$"
              helperText="Lowercase letters, numbers, and hyphens only"
            />
            
            <SelectField
              label="Runtime"
              value={serviceConfig.runtime}
              options={[
                { value: 'nodejs', label: 'Node.js 18' },
                { value: 'python', label: 'Python 3.11' },
                { value: 'rust', label: 'Rust' },
                { value: 'go', label: 'Go 1.21' },
                { value: 'java', label: 'Java 17' }
              ]}
            />
            
            <ResourceSelector
              label="Resources"
              value={serviceConfig.resources}
              onChange={(resources) => updateConfig('resources', resources)}
            >
              <ResourceOption name="CPU" min="0.1" max="4" unit="cores" />
              <ResourceOption name="Memory" min="128" max="8192" unit="MB" />
              <ResourceOption name="Storage" min="1" max="100" unit="GB" />
            </ResourceSelector>
          </Section>
          
          <Section title="Endpoints">
            <EndpointBuilder
              endpoints={serviceConfig.endpoints}
              onChange={(endpoints) => updateConfig('endpoints', endpoints)}
            />
          </Section>
          
          <Section title="Dependencies">
            <DependencyManager
              dependencies={serviceConfig.dependencies}
              availableServices={availableServices}
              onChange={(deps) => updateConfig('dependencies', deps)}
            />
          </Section>
          
          <Section title="Environment Variables">
            <EnvVarEditor
              variables={serviceConfig.environment}
              onChange={(env) => updateConfig('environment', env)}
              suggestions={getEnvSuggestions(serviceConfig.type)}
            />
          </Section>
        </ConfigPanel>
        
        {/* Center: Visual Designer */}
        <DesignerPanel>
          <ServiceDiagram
            config={serviceConfig}
            onEndpointClick={handleEndpointEdit}
            onDependencyClick={handleDependencyEdit}
          />
        </DesignerPanel>
        
        {/* Right Panel: Code Generation */}
        <CodePanel>
          <CodePreview
            language={getLanguage(serviceConfig.runtime)}
            code={generateServiceCode(serviceConfig)}
            editable={true}
            onChange={(code) => updateGeneratedCode(code)}
          />
        </CodePanel>
      </BuilderLayout>
      
      <BuilderActions>
        <Button variant="secondary" onClick={saveAsDraft}>
          Save as Draft
        </Button>
        <Button variant="secondary" onClick={validateConfig}>
          Validate
        </Button>
        <Button variant="primary" onClick={deployService}>
          Deploy Service
        </Button>
      </BuilderActions>
    </ServiceBuilderContainer>
  );
};

// Endpoint Builder Component
const EndpointBuilder: React.FC<EndpointBuilderProps> = ({ 
  endpoints, 
  onChange 
}) => {
  const [editingEndpoint, setEditingEndpoint] = useState<Endpoint | null>(null);
  
  return (
    <div className="endpoint-builder">
      <EndpointList>
        {endpoints.map(endpoint => (
          <EndpointItem key={endpoint.id}>
            <MethodBadge method={endpoint.method} />
            <Path>{endpoint.path}</Path>
            <Description>{endpoint.description}</Description>
            <Actions>
              <IconButton icon="edit" onClick={() => editEndpoint(endpoint)} />
              <IconButton icon="delete" onClick={() => removeEndpoint(endpoint)} />
            </Actions>
          </EndpointItem>
        ))}
      </EndpointList>
      
      <Button variant="dashed" onClick={addNewEndpoint}>
        + Add Endpoint
      </Button>
      
      {editingEndpoint && (
        <EndpointEditorModal
          endpoint={editingEndpoint}
          onSave={(endpoint) => {
            updateEndpoint(endpoint);
            setEditingEndpoint(null);
          }}
          onClose={() => setEditingEndpoint(null)}
        />
      )}
    </div>
  );
};
```

### Service Deployment Engine

```python
# admin_service/service_builder.py
from kubernetes import client, config
from typing import Dict, List, Optional
import yaml
import docker

class ServiceDeploymentEngine:
    def __init__(self):
        # Initialize Kubernetes client
        config.load_incluster_config()  # For in-cluster deployment
        self.k8s_apps = client.AppsV1Api()
        self.k8s_core = client.CoreV1Api()
        self.k8s_networking = client.NetworkingV1Api()
        
        # Docker client for building images
        self.docker_client = docker.from_env()
        
    async def deploy_service(
        self,
        service_config: ServiceConfig,
        tenant_id: str,
        user: User
    ) -> DeploymentResult:
        """
        Deploy a new service from configuration
        """
        # Generate service artifacts
        artifacts = await self.generate_service_artifacts(service_config)
        
        # Build Docker image
        image_tag = await self.build_service_image(
            service_config,
            artifacts
        )
        
        # Create Kubernetes resources
        deployment = await self.create_k8s_deployment(
            service_config,
            image_tag,
            tenant_id
        )
        
        service = await self.create_k8s_service(
            service_config,
            tenant_id
        )
        
        ingress = await self.create_k8s_ingress(
            service_config,
            tenant_id
        )
        
        # Create database if needed
        if service_config.requires_database:
            db_config = await self.provision_database(
                service_config,
                tenant_id
            )
            
        # Set up monitoring
        await self.setup_monitoring(service_config, tenant_id)
        
        # Register in service registry
        await self.register_service(
            service_config,
            tenant_id,
            deployment.metadata.name
        )
        
        return DeploymentResult(
            service_id=deployment.metadata.uid,
            name=service_config.name,
            status="deployed",
            endpoints=self.get_service_endpoints(ingress),
            credentials=self.generate_service_credentials()
        )
    
    async def generate_service_artifacts(
        self,
        config: ServiceConfig
    ) -> Dict[str, str]:
        """
        Generate code and configuration files for the service
        """
        artifacts = {}
        
        # Generate main application code
        if config.runtime == "nodejs":
            artifacts["index.js"] = self.generate_nodejs_code(config)
            artifacts["package.json"] = self.generate_package_json(config)
            artifacts["Dockerfile"] = self.generate_nodejs_dockerfile()
            
        elif config.runtime == "python":
            artifacts["app.py"] = self.generate_python_code(config)
            artifacts["requirements.txt"] = self.generate_requirements(config)
            artifacts["Dockerfile"] = self.generate_python_dockerfile()
            
        # Generate Kubernetes manifests
        artifacts["deployment.yaml"] = self.generate_k8s_deployment_yaml(config)
        artifacts["service.yaml"] = self.generate_k8s_service_yaml(config)
        artifacts["ingress.yaml"] = self.generate_k8s_ingress_yaml(config)
        
        # Generate configuration
        artifacts["config.yaml"] = yaml.dump(config.dict())
        
        return artifacts
    
    def generate_nodejs_code(self, config: ServiceConfig) -> str:
        """
        Generate Node.js Express application code
        """
        code = f"""
const express = require('express');
const {{ v4: uuidv4 }} = require('uuid');
const app = express();

// Middleware
app.use(express.json());
app.use(express.urlencoded({{ extended: true }}));

// Health check
app.get('/health', (req, res) => {{
    res.json({{ status: 'healthy', service: '{config.name}' }});
}});

// Generated endpoints
"""
        
        for endpoint in config.endpoints:
            code += f"""
app.{endpoint.method.lower()}('{endpoint.path}', async (req, res) => {{
    try {{
        // {endpoint.description}
        {self.generate_endpoint_handler(endpoint)}
    }} catch (error) {{
        console.error(error);
        res.status(500).json({{ error: 'Internal server error' }});
    }}
}});
"""
        
        code += f"""
// Start server
const port = process.env.PORT || 3000;
app.listen(port, () => {{
    console.log(`{config.name} listening on port ${{port}}`);
}});
"""
        return code
    
    async def create_k8s_deployment(
        self,
        config: ServiceConfig,
        image_tag: str,
        tenant_id: str
    ):
        """
        Create Kubernetes deployment
        """
        deployment = client.V1Deployment(
            metadata=client.V1ObjectMeta(
                name=f"{config.name}-{tenant_id[:8]}",
                labels={
                    "app": config.name,
                    "tenant": tenant_id,
                    "managed-by": "service-builder"
                }
            ),
            spec=client.V1DeploymentSpec(
                replicas=config.replicas or 1,
                selector=client.V1LabelSelector(
                    match_labels={"app": config.name, "tenant": tenant_id}
                ),
                template=client.V1PodTemplateSpec(
                    metadata=client.V1ObjectMeta(
                        labels={"app": config.name, "tenant": tenant_id}
                    ),
                    spec=client.V1PodSpec(
                        containers=[
                            client.V1Container(
                                name=config.name,
                                image=image_tag,
                                ports=[
                                    client.V1ContainerPort(
                                        container_port=config.port or 3000
                                    )
                                ],
                                env=[
                                    client.V1EnvVar(
                                        name=key,
                                        value=value
                                    ) for key, value in config.environment.items()
                                ],
                                resources=client.V1ResourceRequirements(
                                    requests={
                                        "cpu": config.resources.cpu_request,
                                        "memory": config.resources.memory_request
                                    },
                                    limits={
                                        "cpu": config.resources.cpu_limit,
                                        "memory": config.resources.memory_limit
                                    }
                                )
                            )
                        ]
                    )
                )
            )
        )
        
        return self.k8s_apps.create_namespaced_deployment(
            namespace="tenant-services",
            body=deployment
        )
```

## 4. App Marketplace & Template System

### App Marketplace UI

```typescript
// admin-portal/src/pages/marketplace/index.tsx
export const AppMarketplace: React.FC = () => {
  const [apps, setApps] = useState<MarketplaceApp[]>([]);
  const [filters, setFilters] = useState<FilterState>({
    category: 'all',
    pricing: 'all',
    rating: 0,
    search: ''
  });
  
  return (
    <MarketplaceContainer>
      <MarketplaceHeader>
        <h1>App Marketplace</h1>
        <p>Extend your platform with pre-built apps and services</p>
      </MarketplaceHeader>
      
      <FiltersBar>
        <SearchInput
          placeholder="Search apps..."
          value={filters.search}
          onChange={(e) => updateFilter('search', e.target.value)}
        />
        
        <CategoryFilter
          value={filters.category}
          options={[
            'all', 'analytics', 'crm', 'marketing', 
            'finance', 'logistics', 'ai-tools'
          ]}
          onChange={(cat) => updateFilter('category', cat)}
        />
        
        <PricingFilter
          value={filters.pricing}
          options={['all', 'free', 'freemium', 'paid', 'enterprise']}
          onChange={(pricing) => updateFilter('pricing', pricing)}
        />
      </FiltersBar>
      
      <AppsGrid>
        {filteredApps.map(app => (
          <AppCard key={app.id}>
            <AppIcon src={app.icon} alt={app.name} />
            <AppInfo>
              <AppName>{app.name}</AppName>
              <AppVendor>by {app.vendor}</AppVendor>
              <AppDescription>{app.shortDescription}</AppDescription>
              <AppStats>
                <Rating value={app.rating} count={app.reviewCount} />
                <InstallCount>{app.installs}+ installs</InstallCount>
              </AppStats>
              <AppPricing>
                {app.pricing.type === 'free' ? (
                  <PriceBadge>Free</PriceBadge>
                ) : (
                  <PriceBadge>From ${app.pricing.startingPrice}/mo</PriceBadge>
                )}
              </AppPricing>
            </AppInfo>
            <AppActions>
              <Button variant="secondary" onClick={() => viewDetails(app)}>
                View Details
              </Button>
              <Button variant="primary" onClick={() => installApp(app)}>
                Install
              </Button>
            </AppActions>
          </AppCard>
        ))}
      </AppsGrid>
    </MarketplaceContainer>
  );
};

// App Installation Wizard
const AppInstallationWizard: React.FC<{app: MarketplaceApp}> = ({ app }) => {
  const [step, setStep] = useState(1);
  const [config, setConfig] = useState<AppConfig>({});
  
  const steps = [
    { title: 'Review Permissions', component: <PermissionReview app={app} /> },
    { title: 'Configuration', component: <AppConfiguration app={app} config={config} /> },
    { title: 'Select Tenant', component: <TenantSelector /> },
    { title: 'Billing Setup', component: <BillingSetup app={app} /> },
    { title: 'Confirmation', component: <InstallConfirmation /> }
  ];
  
  return (
    <WizardModal>
      <WizardHeader>
        <h2>Install {app.name}</h2>
        <StepIndicator currentStep={step} totalSteps={steps.length} />
      </WizardHeader>
      
      <WizardBody>
        {steps[step - 1].component}
      </WizardBody>
      
      <WizardFooter>
        <Button 
          variant="secondary" 
          onClick={() => setStep(step - 1)}
          disabled={step === 1}
        >
          Previous
        </Button>
        
        {step < steps.length ? (
          <Button variant="primary" onClick={() => setStep(step + 1)}>
            Next
          </Button>
        ) : (
          <Button variant="primary" onClick={handleInstall}>
            Install App
          </Button>
        )}
      </WizardFooter>
    </WizardModal>
  );
};
```

## 5. Tenant Self-Service Portal

### Tenant Admin Dashboard

```typescript
// admin-portal/src/pages/tenant-admin/dashboard.tsx
export const TenantAdminDashboard: React.FC = () => {
  const { tenant } = useTenant();
  const [config, setConfig] = useState<TenantConfig>(null);
  
  return (
    <TenantAdminLayout>
      {/* Tenant Overview */}
      <TenantHeader>
        <TenantLogo src={tenant.logo} />
        <TenantInfo>
          <h1>{tenant.name}</h1>
          <PlanBadge>{tenant.plan}</PlanBadge>
          <TenantId>ID: {tenant.id}</TenantId>
        </TenantInfo>
        <TenantActions>
          <Button onClick={() => navigate('/tenant/settings')}>
            Settings
          </Button>
          <Button onClick={() => navigate('/tenant/billing')}>
            Billing
          </Button>
        </TenantActions>
      </TenantHeader>
      
      {/* Quick Stats */}
      <StatsRow>
        <StatCard title="Active Users" value={stats.activeUsers} />
        <StatCard title="API Calls Today" value={stats.apiCalls} />
        <StatCard title="Storage Used" value={`${stats.storage}GB`} />
        <StatCard title="Monthly Cost" value={`$${stats.monthlyCost}`} />
      </StatsRow>
      
      {/* Management Panels */}
      <ManagementGrid>
        {/* User Management */}
        <Panel title="User Management">
          <UserList>
            {users.map(user => (
              <UserRow key={user.id}>
                <Avatar src={user.avatar} />
                <UserInfo>
                  <UserName>{user.name}</UserName>
                  <UserEmail>{user.email}</UserEmail>
                </UserInfo>
                <RoleBadge>{user.role}</RoleBadge>
                <UserActions>
                  <IconButton icon="edit" onClick={() => editUser(user)} />
                  <IconButton icon="key" onClick={() => resetPassword(user)} />
                  <IconButton icon="delete" onClick={() => removeUser(user)} />
                </UserActions>
              </UserRow>
            ))}
          </UserList>
          <Button onClick={() => setShowInviteModal(true)}>
            Invite User
          </Button>
        </Panel>
        
        {/* Service Configuration */}
        <Panel title="Services & Apps">
          <ServiceList>
            {services.map(service => (
              <ServiceItem key={service.id}>
                <ServiceStatus status={service.status} />
                <ServiceName>{service.name}</ServiceName>
                <ServiceType>{service.type}</ServiceType>
                <Toggle
                  checked={service.enabled}
                  onChange={() => toggleService(service.id)}
                />
              </ServiceItem>
            ))}
          </ServiceList>
          <Button onClick={() => navigate('/marketplace')}>
            Browse Marketplace
          </Button>
        </Panel>
        
        {/* API Configuration */}
        <Panel title="API Access">
          <ApiKeyList>
            {apiKeys.map(key => (
              <ApiKeyRow key={key.id}>
                <KeyName>{key.name}</KeyName>
                <KeyValue>{maskApiKey(key.value)}</KeyValue>
                <KeyPermissions>
                  {key.permissions.map(p => (
                    <PermissionChip key={p}>{p}</PermissionChip>
                  ))}
                </KeyPermissions>
                <IconButton icon="refresh" onClick={() => rotateKey(key)} />
                <IconButton icon="delete" onClick={() => revokeKey(key)} />
              </ApiKeyRow>
            ))}
          </ApiKeyList>
          <Button onClick={() => setShowCreateKeyModal(true)}>
            Create API Key
          </Button>
        </Panel>
        
        {/* Customization */}
        <Panel title="Customization">
          <CustomizationOptions>
            <Option>
              <label>Brand Colors</label>
              <ColorPicker
                value={config.brandColors}
                onChange={(colors) => updateConfig('brandColors', colors)}
              />
            </Option>
            <Option>
              <label>Custom Domain</label>
              <DomainInput
                value={config.customDomain}
                onChange={(domain) => updateConfig('customDomain', domain)}
                onVerify={() => verifyDomain(config.customDomain)}
              />
            </Option>
            <Option>
              <label>White Label</label>
              <Toggle
                checked={config.whiteLabel}
                onChange={(enabled) => updateConfig('whiteLabel', enabled)}
              />
            </Option>
          </CustomizationOptions>
        </Panel>
      </ManagementGrid>
    </TenantAdminLayout>
  );
};
```

## 6. Monitoring & Analytics Dashboard

### Platform Monitoring

```typescript
// admin-portal/src/components/monitoring/SystemMonitoring.tsx
export const SystemMonitoring: React.FC = () => {
  const [timeRange, setTimeRange] = useState('1h');
  const [metrics, setMetrics] = useState<SystemMetrics>(null);
  
  return (
    <MonitoringDashboard>
      <TimeRangeSelector
        value={timeRange}
        options={['1h', '6h', '24h', '7d', '30d']}
        onChange={setTimeRange}
      />
      
      {/* Service Health Grid */}
      <ServiceHealthGrid>
        {services.map(service => (
          <ServiceHealthCard key={service.id}>
            <ServiceHeader>
              <ServiceName>{service.name}</ServiceName>
              <HealthIndicator status={service.health} />
            </ServiceHeader>
            <MetricsRow>
              <Metric label="Uptime" value={`${service.uptime}%`} />
              <Metric label="Response Time" value={`${service.responseTime}ms`} />
              <Metric label="Error Rate" value={`${service.errorRate}%`} />
              <Metric label="RPS" value={service.requestsPerSecond} />
            </MetricsRow>
            <SparklineChart
              data={service.metrics}
              height={50}
              color={getHealthColor(service.health)}
            />
          </ServiceHealthCard>
        ))}
      </ServiceHealthGrid>
      
      {/* Detailed Metrics */}
      <MetricsPanels>
        <Panel title="System Resources">
          <Chart
            type="line"
            data={{
              cpu: metrics.cpu,
              memory: metrics.memory,
              disk: metrics.disk,
              network: metrics.network
            }}
            options={{
              stacked: false,
              showLegend: true
            }}
          />
        </Panel>
        
        <Panel title="API Performance">
          <Chart
            type="bar"
            data={{
              endpoints: metrics.apiEndpoints,
              responseTime: metrics.responseTimeByEndpoint
            }}
          />
        </Panel>
        
        <Panel title="Error Analysis">
          <ErrorBreakdown>
            {metrics.errors.map(error => (
              <ErrorItem key={error.code}>
                <ErrorCode>{error.code}</ErrorCode>
                <ErrorMessage>{error.message}</ErrorMessage>
                <ErrorCount>{error.count}</ErrorCount>
                <ErrorTrend trend={error.trend} />
              </ErrorItem>
            ))}
          </ErrorBreakdown>
        </Panel>
        
        <Panel title="Active Alerts">
          <AlertList>
            {alerts.map(alert => (
              <Alert key={alert.id} severity={alert.severity}>
                <AlertIcon severity={alert.severity} />
                <AlertContent>
                  <AlertTitle>{alert.title}</AlertTitle>
                  <AlertDescription>{alert.description}</AlertDescription>
                  <AlertTime>{formatTime(alert.triggeredAt)}</AlertTime>
                </AlertContent>
                <AlertActions>
                  <Button size="small" onClick={() => acknowledgeAlert(alert)}>
                    Acknowledge
                  </Button>
                  <Button size="small" onClick={() => resolveAlert(alert)}>
                    Resolve
                  </Button>
                </AlertActions>
              </Alert>
            ))}
          </AlertList>
        </Panel>
      </MetricsPanels>
    </MonitoringDashboard>
  );
};
```

## 7. Billing & Subscription Management

### Billing Configuration

```typescript
// admin-portal/src/components/billing/BillingManager.tsx
export const BillingManager: React.FC = () => {
  const [plans, setPlans] = useState<BillingPlan[]>([]);
  const [editingPlan, setEditingPlan] = useState<BillingPlan | null>(null);
  
  return (
    <BillingManagement>
      <Header>
        <h2>Billing & Subscription Plans</h2>
        <Button onClick={() => setEditingPlan(new BillingPlan())}>
          Create Plan
        </Button>
      </Header>
      
      {/* Plan Cards */}
      <PlanGrid>
        {plans.map(plan => (
          <PlanCard key={plan.id} featured={plan.featured}>
            <PlanHeader>
              <PlanName>{plan.name}</PlanName>
              <PlanPrice>
                ${plan.price}
                <PricePeriod>/{plan.interval}</PricePeriod>
              </PlanPrice>
            </PlanHeader>
            
            <FeatureList>
              {plan.features.map(feature => (
                <Feature key={feature.id}>
                  <CheckIcon />
                  <FeatureName>{feature.name}</FeatureName>
                  {feature.limit && (
                    <FeatureLimit>{feature.limit}</FeatureLimit>
                  )}
                </Feature>
              ))}
            </FeatureList>
            
            <ResourceLimits>
              <Limit>
                <LimitIcon name="users" />
                <LimitValue>{plan.limits.users} users</LimitValue>
              </Limit>
              <Limit>
                <LimitIcon name="api" />
                <LimitValue>{plan.limits.apiCalls}/mo API calls</LimitValue>
              </Limit>
              <Limit>
                <LimitIcon name="storage" />
                <LimitValue>{plan.limits.storage}GB storage</LimitValue>
              </Limit>
            </ResourceLimits>
            
            <PlanActions>
              <Button variant="secondary" onClick={() => editPlan(plan)}>
                Edit
              </Button>
              <Toggle
                checked={plan.active}
                onChange={() => togglePlanStatus(plan.id)}
                label="Active"
              />
            </PlanActions>
          </PlanCard>
        ))}
      </PlanGrid>
      
      {/* Plan Editor */}
      {editingPlan && (
        <PlanEditorModal
          plan={editingPlan}
          onSave={handleSavePlan}
          onClose={() => setEditingPlan(null)}
        />
      )}
    </BillingManagement>
  );
};
```

## Summary

This comprehensive admin system provides:

### ✅ **Platform Admin Features**
- Complete role and permission management with visual editor
- Dynamic service builder with code generation
- App marketplace for extending functionality
- System-wide monitoring and analytics
- Billing plan configuration

### ✅ **Tenant Admin Features**
- User management within tenant
- Service configuration and enablement
- API key management
- White-label customization
- Usage monitoring and cost tracking

### ✅ **Developer Portal**
- Visual service builder with multiple runtime support
- API endpoint designer
- Dependency management
- Environment configuration
- One-click deployment to Kubernetes

### ✅ **Service Management**
- Dynamic service creation without coding
- Container orchestration with Kubernetes
- Automatic scaling and load balancing
- Health monitoring and alerts
- Service mesh integration

### ✅ **Security & Compliance**
- Granular permission system
- Audit logging for all admin actions
- Tenant isolation at every level
- API rate limiting and quotas
- Compliance reporting

The architecture allows authorized users to:
1. **Create custom roles** with specific permissions
2. **Build and deploy new services** visually
3. **Install apps** from marketplace
4. **Configure billing plans** and resource limits
5. **Monitor system health** in real-time
6. **Manage tenant isolation** and customization

All of this integrates with Keycloak for authentication and maintains complete tenant isolation throughout the platform!
