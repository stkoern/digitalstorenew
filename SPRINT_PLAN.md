# AI DevOps Agents - Sprint Execution Plan

## Overview

This document provides a sprint-based execution plan optimized for working with Claude in focused sessions.

---

## 🚀 Sprint Structure

Each sprint represents a focused work session (2-4 hours) with clear deliverables.

---

## Sprint 1: Database Foundation
**Goal**: Set up database and create models
**Duration**: 3 hours
**Files to Create**:
```
services/agent-coordinator/
├── src/
│   ├── models/
│   │   ├── __init__.py
│   │   ├── database.py      # Database connection
│   │   ├── task.py          # Task model
│   │   └── enums.py         # Status enums
│   └── config.py            # Configuration management
└── alembic.ini              # Migration config
```

**Claude Prompt**:
```
Help me implement the database layer for AI DevOps Agents.
Need to create:
1. SQLAlchemy database connection with connection pooling
2. Task model with all fields from the spec
3. Alembic setup for migrations
4. Configuration management using pydantic-settings

Target: PostgreSQL database
Framework: FastAPI + SQLAlchemy
```

**Success Criteria**:
- [ ] Database connects successfully
- [ ] Can create and retrieve tasks
- [ ] Migrations work
- [ ] Tests pass

---

## Sprint 2: Task API Endpoints
**Goal**: Implement core API endpoints
**Duration**: 3 hours
**Files to Create**:
```
services/agent-coordinator/
├── src/
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes.py        # Route definitions
│   │   ├── tasks.py         # Task endpoints
│   │   └── schemas.py       # Pydantic schemas
│   └── main.py             # Update with routes
```

**Claude Prompt**:
```
Implement FastAPI endpoints for task management:
1. POST /api/v1/tasks - Create task
2. GET /api/v1/tasks/{id} - Get task
3. GET /api/v1/tasks - List tasks with pagination
4. DELETE /api/v1/tasks/{id} - Cancel task

Include proper validation, error handling, and response models.
```

**Success Criteria**:
- [ ] All endpoints respond correctly
- [ ] Validation works
- [ ] Error handling complete
- [ ] Can test with curl

---

## Sprint 3: Redis Queue Implementation
**Goal**: Add Redis task queue
**Duration**: 3 hours
**Files to Create**:
```
services/agent-coordinator/
├── src/
│   └── queue/
│       ├── __init__.py
│       ├── redis_queue.py   # Queue implementation
│       ├── worker.py         # Task worker
│       └── tasks.py          # Task definitions
```

**Claude Prompt**:
```
Implement Redis-based task queue:
1. Redis connection manager with connection pooling
2. Task queue with push/pop operations
3. Worker that processes tasks asynchronously
4. Task status updates and result storage

Use Redis for queue and caching.
Include retry logic and error handling.
```

**Success Criteria**:
- [ ] Tasks enqueue successfully
- [ ] Worker processes tasks
- [ ] Status updates work
- [ ] Results are cached

---

## Sprint 4: Context Builder
**Goal**: Build context aggregation system
**Duration**: 4 hours
**Files to Create**:
```
services/agent-coordinator/
├── src/
│   └── context/
│       ├── __init__.py
│       ├── builder.py       # Main context builder
│       ├── loaders.py       # File/prompt loaders
│       ├── scanner.py       # Project scanner
│       └── optimizer.py     # Context size optimizer
```

**Claude Prompt**:
```
Create context building system:
1. Load prompts from markdown files
2. Scan project directory for relevant files
3. Build context with code, config, and docs
4. Optimize context to fit token limits

Include smart truncation and prioritization.
```

**Success Criteria**:
- [ ] Loads prompts correctly
- [ ] Scans project files
- [ ] Builds complete context
- [ ] Stays within token limits

---

## Sprint 5: Anthropic Integration
**Goal**: Connect to Claude API
**Duration**: 3 hours
**Files to Create**:
```
services/agent-coordinator/
├── src/
│   └── providers/
│       ├── __init__.py
│       ├── base.py         # Abstract provider
│       ├── anthropic.py    # Claude implementation
│       └── utils.py        # Token counting, etc.
```

**Claude Prompt**:
```
Implement Anthropic Claude integration:
1. Base provider interface with retry logic
2. Claude client with proper authentication
3. Message formatting for Claude-3
4. Token counting and management
5. Streaming response support

Include rate limiting and error handling.
```

**Success Criteria**:
- [ ] Connects to Claude API
- [ ] Sends prompts successfully
- [ ] Handles responses properly
- [ ] Retry logic works

---

## Sprint 6: Code Generator Agent
**Goal**: Implement first agent
**Duration**: 4 hours
**Files to Create**:
```
services/agent-coordinator/
├── src/
│   └── agents/
│       ├── __init__.py
│       ├── base.py         # Base agent class
│       ├── code_generator.py
│       ├── prompts/        # Prompt templates
│       │   └── code_gen.md
│       └── validators.py   # Output validation
```

**Claude Prompt**:
```
Implement Code Generator Agent:
1. Base agent class with lifecycle
2. Code generator that creates files from prompts
3. Language-specific formatting (Rust, Python, JS)
4. Syntax validation before saving
5. Safety checks (no rm -rf, etc.)

Agent should generate complete, working code.
```

**Success Criteria**:
- [ ] Generates Rust code
- [ ] Generates Python code
- [ ] Creates proper file structure
- [ ] Safety checks work

---

## Sprint 7: Testing Framework
**Goal**: Add comprehensive tests
**Duration**: 3 hours
**Files to Create**:
```
services/agent-coordinator/
├── tests/
│   ├── conftest.py         # Test configuration
│   ├── test_api.py         # API tests
│   ├── test_models.py      # Model tests
│   ├── test_queue.py       # Queue tests
│   ├── test_agents.py      # Agent tests
│   └── fixtures/           # Test data
```

**Claude Prompt**:
```
Create comprehensive test suite:
1. Unit tests for all components
2. Integration tests for API
3. Mock Claude API for testing
4. Test fixtures and factories
5. Coverage reporting

Use pytest with async support.
```

**Success Criteria**:
- [ ] 80% code coverage
- [ ] All tests pass
- [ ] CI/CD ready
- [ ] Good test documentation

---

## Sprint 8: Git Operations
**Goal**: Add git functionality
**Duration**: 3 hours
**Files to Create**:
```
services/git-operator/
├── src/
│   ├── __init__.py
│   ├── main.py
│   ├── git_ops.py         # Git operations
│   └── github_ops.py      # GitHub API
```

**Claude Prompt**:
```
Implement git operations service:
1. Git operations (branch, commit, push)
2. GitHub API integration
3. PR creation with descriptions
4. Issue commenting
5. Status checks

Use GitPython and PyGithub.
```

**Success Criteria**:
- [ ] Can create branches
- [ ] Can commit changes
- [ ] Can create PRs
- [ ] GitHub integration works

---

## Sprint 9: n8n Workflows
**Goal**: Create n8n integration
**Duration**: 4 hours
**Files to Create**:
```
n8n-workflows/
├── feature-implementation.json
├── bug-fix.json
├── deployment.json
├── documentation-update.json
└── README.md
```

**Claude Prompt**:
```
Create n8n workflows:
1. Feature implementation workflow
2. Bug fix workflow  
3. Deployment pipeline
4. Documentation updates

Include webhook triggers and error handling.
Provide import instructions.
```

**Success Criteria**:
- [ ] Workflows import to n8n
- [ ] Trigger agents correctly
- [ ] Handle responses
- [ ] Create PRs automatically

---

## Sprint 10: Additional Agents
**Goal**: Implement remaining agents
**Duration**: 6 hours (can be split)
**Files to Create**:
```
services/agent-coordinator/src/agents/
├── test_agent.py
├── debug_agent.py
├── deploy_agent.py
└── doc_agent.py
```

**Claude Prompt**:
```
Implement additional agents:
1. Test Agent - generates tests
2. Debug Agent - fixes bugs
3. Deploy Agent - handles deployment
4. Documentation Agent - updates docs

Each should follow the base agent pattern.
```

**Success Criteria**:
- [ ] All agents functional
- [ ] Follow consistent pattern
- [ ] Proper validation
- [ ] Tests pass

---

## Sprint 11: Production Hardening
**Goal**: Prepare for production
**Duration**: 4 hours
**Files to Create**:
```
services/agent-coordinator/
├── src/
│   ├── middleware/
│   │   ├── auth.py        # Authentication
│   │   ├── logging.py     # Request logging
│   │   └── metrics.py     # Prometheus metrics
│   └── security/
│       ├── validation.py
│       └── rate_limit.py
```

**Claude Prompt**:
```
Add production features:
1. API key authentication
2. Request/response logging
3. Prometheus metrics
4. Rate limiting
5. Input sanitization
6. Error tracking

Make it production-ready.
```

**Success Criteria**:
- [ ] Authentication works
- [ ] Metrics exposed
- [ ] Rate limiting active
- [ ] Security hardened

---

## Sprint 12: DoPlace Integration
**Goal**: Test with DoPlace
**Duration**: 3 hours
**Tasks**:
- Configure DoPlace docker-compose
- Set up prompts
- Run first agent task
- Verify code generation
- Test full workflow

**Claude Prompt**:
```
Help integrate AI agents with DoPlace:
1. Update docker-compose.yml
2. Configure environment
3. Test catalog-service prompt
4. Verify generated code
5. Create PR automatically

Test end-to-end workflow.
```

**Success Criteria**:
- [ ] DoPlace triggers agents
- [ ] Code generated correctly
- [ ] PR created
- [ ] Tests pass

---

## 📅 Execution Calendar

### Week 1 (Foundation)
- **Monday**: Sprint 1 (Database)
- **Tuesday**: Sprint 2 (API)
- **Wednesday**: Sprint 3 (Queue)
- **Thursday**: Sprint 4 (Context)
- **Friday**: Sprint 5 (Anthropic)

### Week 2 (Core Agents)
- **Monday**: Sprint 6 (Code Generator)
- **Tuesday**: Sprint 7 (Testing)
- **Wednesday**: Sprint 8 (Git)
- **Thursday**: Sprint 9 (n8n)
- **Friday**: Buffer/Catch-up

### Week 3 (Completion)
- **Monday-Tuesday**: Sprint 10 (Agents)
- **Wednesday**: Sprint 11 (Production)
- **Thursday**: Sprint 12 (Integration)
- **Friday**: Final testing

---

## 🎯 Daily Checklist

### Before Starting
- [ ] Open PROJECT_PLAN.md
- [ ] Review sprint goal
- [ ] Set up environment
- [ ] Clear 2-4 hour block

### During Sprint
- [ ] Follow sprint guide
- [ ] Test incrementally
- [ ] Commit frequently
- [ ] Document decisions

### After Sprint
- [ ] Update progress
- [ ] Run all tests
- [ ] Commit final changes
- [ ] Note blockers

---

## 💬 Claude Session Management

### Session Start Template
```
Starting Sprint [N]: [Sprint Name]
Goal: [Sprint goal]
Duration: [X] hours
Previous sprint completed: [what was done]

Please help me implement [specific deliverable].
Current directory: /Users/steff/DEV/ai-devops-agents

Let's begin with [first task].
```

### Mid-Sprint Check-in
```
Sprint [N] progress update:
Completed:
- [task 1]
- [task 2]

Currently working on: [current task]
Issue: [any blocker]

Please help with [specific need].
```

### Sprint Completion
```
Sprint [N] complete!
Delivered:
- [deliverable 1]
- [deliverable 2]

Tests status: [pass/fail]
Next sprint: [N+1] - [name]

Please review and suggest improvements.
```

---

## 🚦 Progress Tracker

### Sprint Status
| Sprint | Name | Status | Completion | Notes |
|--------|------|--------|------------|-------|
| 1 | Database | 🔴 Not Started | 0% | |
| 2 | API | 🔴 Not Started | 0% | |
| 3 | Queue | 🔴 Not Started | 0% | |
| 4 | Context | 🔴 Not Started | 0% | |
| 5 | Anthropic | 🔴 Not Started | 0% | |
| 6 | Code Gen | 🔴 Not Started | 0% | |
| 7 | Testing | 🔴 Not Started | 0% | |
| 8 | Git | 🔴 Not Started | 0% | |
| 9 | n8n | 🔴 Not Started | 0% | |
| 10 | Agents | 🔴 Not Started | 0% | |
| 11 | Production | 🔴 Not Started | 0% | |
| 12 | Integration | 🔴 Not Started | 0% | |

### Legend
- 🔴 Not Started
- 🟡 In Progress
- 🟢 Complete
- ⚠️ Blocked

---

## 🎯 Quick Reference

### Key Commands
```bash
# Start services
cd /Users/steff/DEV/ai-devops-agents
docker-compose up -d

# Run tests
cd services/agent-coordinator
pytest

# Check logs
docker-compose logs -f agent-coordinator

# Database migrations
alembic upgrade head
```

### Important Files
- Configuration: `.env`
- API Routes: `src/api/routes.py`
- Task Model: `src/models/task.py`
- Main Agent: `src/agents/code_generator.py`

### API Endpoints
- Health: `GET /health`
- Create Task: `POST /api/v1/tasks`
- Get Task: `GET /api/v1/tasks/{id}`
- List Tasks: `GET /api/v1/tasks`

---

**Sprint Plan Version**: 1.0.0
**Created**: 2025-10-02
**Estimated Completion**: 3 weeks (aggressive) | 6 weeks (realistic)
