# AI DevOps Agents - Usage Examples

## Overview

This document provides practical examples of using the AI DevOps Agents system for real-world development tasks.

---

## 📖 Table of Contents

1. [Complete Feature Implementation](#complete-feature-implementation)
2. [Bug Fix Workflow](#bug-fix-workflow)
3. [Refactoring Legacy Code](#refactoring-legacy-code)
4. [Emergency Hotfix](#emergency-hotfix)
5. [Documentation Generation](#documentation-generation)
6. [Performance Optimization](#performance-optimization)
7. [Security Patch](#security-patch)
8. [Database Migration](#database-migration)

---

## 🚀 Complete Feature Implementation

### Scenario
Implement a new user authentication service with JWT tokens, OAuth2 support, and rate limiting.

### Step 1: Create Implementation Prompt
```markdown
# prompts/auth-service/v1.0.0.md

## User Authentication Service

### Requirements
- JWT token generation and validation
- OAuth2 integration (Google, GitHub)
- Password hashing with bcrypt
- Rate limiting per IP
- Session management
- Password reset flow
- Two-factor authentication

### API Endpoints
- POST /api/auth/register
- POST /api/auth/login
- POST /api/auth/logout
- POST /api/auth/refresh
- POST /api/auth/forgot-password
- POST /api/auth/reset-password
- POST /api/auth/verify-2fa
- GET /api/auth/oauth/:provider
- GET /api/auth/oauth/:provider/callback

### Database Schema
CREATE TABLE users (
  id UUID PRIMARY KEY,
  email VARCHAR(255) UNIQUE NOT NULL,
  password_hash VARCHAR(255),
  created_at TIMESTAMP,
  updated_at TIMESTAMP
);
```

### Step 2: Trigger Code Generator Agent
```bash
curl -X POST http://localhost:8000/api/v1/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "task": "implement",
    "agent_type": "code-generator",
    "inputs": {
      "prompt_id": "auth-service",
      "prompt_version": "1.0.0",
      "language": "rust",
      "framework": "actix-web",
      "target_path": "services/auth-service",
      "include_tests": true,
      "include_docs": true
    }
  }'
```

### Step 3: Agent Response
```json
{
  "task_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "completed",
  "result": {
    "files_created": [
      {
        "path": "services/auth-service/src/main.rs",
        "content": "use actix_web::{web, App, HttpServer};\n..."
      },
      {
        "path": "services/auth-service/src/handlers/auth.rs",
        "content": "use actix_web::{web, HttpResponse};\n..."
      }
    ],
    "commands": [
      "cd services/auth-service && cargo build",
      "cargo test"
    ]
  }
}
```

---

## 🐛 Bug Fix Workflow

### Scenario
Production error: "NullPointerException in catalog service when product has no categories"

### Step 1: Analyze Error
```bash
curl -X POST http://localhost:8000/api/v1/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "task": "debug",
    "agent_type": "debug",
    "inputs": {
      "error_log": "NullPointerException at CatalogService:145",
      "service": "catalog-service",
      "create_test": true,
      "fix_strategy": "defensive"
    }
  }'
```

### Step 2: Debug Agent Analysis & Fix
The agent analyzes the error, identifies the root cause, and generates a fix with regression tests.

---

## 🔨 Refactoring Legacy Code

### Scenario
Refactor a monolithic order processing service into microservices

### Step 1: Analyze Current Code
```bash
curl -X POST http://localhost:8000/api/v1/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "task": "analyze",
    "agent_type": "refactor",
    "inputs": {
      "target_path": "services/legacy/order-processor",
      "metrics": ["complexity", "coupling", "cohesion"]
    }
  }'
```

### Step 2: Execute Refactoring
The agent splits the monolith into separate services with proper boundaries and APIs.

---

## 🚨 Emergency Hotfix

### Scenario
Critical security vulnerability needs immediate patch

```bash
curl -X POST http://localhost:8000/api/v1/tasks \
  -H "Content-Type: application/json" \
  -H "X-Priority: CRITICAL" \
  -d '{
    "task": "security-fix",
    "agent_type": "debug",
    "inputs": {
      "vulnerability": {
        "type": "SQL_INJECTION",
        "severity": "CRITICAL"
      },
      "immediate_deploy": true
    }
  }'
```

---

## 📚 Documentation Generation

Generate comprehensive documentation for the entire platform:

```bash
curl -X POST http://localhost:8000/api/v1/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "task": "document",
    "agent_type": "documentation",
    "inputs": {
      "type": "api",
      "scope": "all-services",
      "format": ["openapi", "markdown"],
      "include_examples": true
    }
  }'
```

---

## ⚡ Performance Optimization

Optimize slow service response times:

```bash
curl -X POST http://localhost:8000/api/v1/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "task": "optimize",
    "agent_type": "refactor",
    "inputs": {
      "service": "catalog-service",
      "issue": "slow_response",
      "target_p95": 500
    }
  }'
```

---

## 🎯 Complete Workflow Script

### End-to-End Feature Development Pipeline

```bash
#!/bin/bash

# AI Agent-Driven Development Pipeline
SERVICE="recommendation-service"
VERSION="1.0.0"

echo "🚀 Starting AI-driven development for $SERVICE"

# Step 1: Generate code
echo "📝 Generating code..."
TASK_ID=$(curl -s -X POST http://localhost:8000/api/v1/tasks \
  -H "Content-Type: application/json" \
  -d "{
    \"task\": \"implement\",
    \"agent_type\": \"code-generator\",
    \"inputs\": {
      \"prompt_id\": \"$SERVICE\",
      \"prompt_version\": \"$VERSION\",
      \"language\": \"python\",
      \"framework\": \"fastapi\"
    }
  }" | jq -r '.task_id')

# Wait for completion
while true; do
  STATUS=$(curl -s http://localhost:8000/api/v1/tasks/$TASK_ID | jq -r '.status')
  if [ "$STATUS" = "completed" ]; then
    echo "✅ Code generation completed"
    break
  fi
  sleep 5
done

# Step 2: Generate tests
echo "🧪 Generating tests..."
TEST_TASK=$(curl -s -X POST http://localhost:8000/api/v1/tasks \
  -H "Content-Type: application/json" \
  -d "{
    \"task\": \"test\",
    \"agent_type\": \"test\",
    \"inputs\": {
      \"target_path\": \"services/$SERVICE\",
      \"test_type\": \"comprehensive\",
      \"coverage_target\": 90
    }
  }" | jq -r '.task_id')

# Step 3: Generate documentation
echo "📚 Generating documentation..."
DOC_TASK=$(curl -s -X POST http://localhost:8000/api/v1/tasks \
  -H "Content-Type: application/json" \
  -d "{
    \"task\": \"document\",
    \"agent_type\": \"documentation\",
    \"inputs\": {
      \"type\": \"all\",
      \"service\": \"$SERVICE\"
    }
  }" | jq -r '.task_id')

# Step 4: Deploy to staging
echo "🚢 Deploying to staging..."
DEPLOY_TASK=$(curl -s -X POST http://localhost:8000/api/v1/tasks \
  -H "Content-Type: application/json" \
  -d "{
    \"task\": \"deploy\",
    \"agent_type\": \"deploy\",
    \"inputs\": {
      \"service\": \"$SERVICE\",
      \"environment\": \"staging\",
      \"version\": \"$VERSION\"
    }
  }" | jq -r '.task_id')

echo "✅ AI-driven development pipeline complete!"
echo "📊 View results at: http://localhost:8000/api/v1/tasks"
```

---

## 🔗 Integration with CI/CD

### GitHub Actions Workflow

```yaml
name: AI Agent Development

on:
  issues:
    types: [opened, labeled]

jobs:
  ai-development:
    if: contains(github.event.label.name, 'ai-implement')
    runs-on: ubuntu-latest
    
    steps:
      - uses: actions/checkout@v3
      
      - name: Extract Prompt ID
        id: prompt
        run: |
          echo "prompt_id=$(echo '${{ github.event.issue.title }}' | grep -oP '\[(.*?)\]' | tr -d '[]')" >> $GITHUB_OUTPUT
      
      - name: Trigger AI Agent
        run: |
          curl -X POST ${{ secrets.AGENT_COORDINATOR_URL }}/api/v1/tasks \
            -H "Authorization: Bearer ${{ secrets.AGENT_API_KEY }}" \
            -H "Content-Type: application/json" \
            -d '{
              "task": "implement",
              "agent_type": "code-generator",
              "inputs": {
                "prompt_id": "${{ steps.prompt.outputs.prompt_id }}",
                "issue_number": "${{ github.event.issue.number }}"
              }
            }'
      
      - name: Create Pull Request
        uses: peter-evans/create-pull-request@v5
        with:
          title: "AI: ${{ steps.prompt.outputs.prompt_id }}"
          body: "Automated implementation by AI Agent"
          branch: "ai/${{ steps.prompt.outputs.prompt_id }}"
```

---

## 📊 Monitoring Agent Responses

### Real-time Monitoring Dashboard

```javascript
// Connect to Agent Coordinator WebSocket
const ws = new WebSocket('ws://localhost:8000/ws');

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  
  switch(data.type) {
    case 'task_started':
      console.log(`🚀 Task ${data.task_id} started`);
      break;
      
    case 'task_progress':
      console.log(`📊 Progress: ${data.progress}%`);
      break;
      
    case 'task_completed':
      console.log(`✅ Task completed: ${data.result}`);
      break;
      
    case 'task_failed':
      console.error(`❌ Task failed: ${data.error}`);
      break;
  }
};

// Subscribe to specific task
ws.send(JSON.stringify({
  action: 'subscribe',
  task_id: 'your-task-id'
}));
```

---

## 🎓 Best Practices

### 1. Prompt Engineering
- Be specific and detailed in prompts
- Include examples when possible
- Define constraints and requirements clearly
- Specify the expected output format

### 2. Error Handling
```python
async def safe_agent_call(task, agent_type, inputs, max_retries=3):
    """Safely call an agent with retry logic"""
    for attempt in range(max_retries):
        try:
            response = await call_agent(task, agent_type, inputs)
            if response.status == "completed":
                return response.result
        except Exception as e:
            if attempt == max_retries - 1:
                raise
            await asyncio.sleep(2 ** attempt)  # Exponential backoff
```

### 3. Validation
Always validate agent outputs before applying to production:
- Run generated code through linters
- Execute test suites
- Perform security scans
- Review changes in staging first

### 4. Monitoring
Track key metrics:
- Task success rate
- Average completion time
- Token usage
- Error rates by agent type

---

**Version**: 1.0.0
**Last Updated**: 2025-10-01
