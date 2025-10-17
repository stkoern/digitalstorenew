# Repository Organization

## Overview

This document explains how the AI DevOps Agents system is organized and how it integrates with the DoPlace project.

---

## Repository Structure

### ai-devops-agents (This Repository)

**Purpose**: Reusable AI agent system for autonomous software development and maintenance

**Location**: `/Users/steff/DEV/ai-devops-agents`

**GitHub**: `https://github.com/yourusername/ai-devops-agents` (ready to push)

**Contents**:
- Agent Coordinator service (FastAPI)
- 7 specialized AI agents (Code Generator, Test, Debug, Deploy, Documentation, Refactor, Monitoring)
- n8n workflow templates
- Docker configuration
- Comprehensive documentation

**Key Files**:
```
ai-devops-agents/
├── README.md                          # Project overview and quick start
├── docker-compose.yml                 # Local development setup
├── .env.example                       # Environment configuration template
├── docs/
│   ├── ARCHITECTURE.md                # System architecture (7 layers)
│   ├── AGENTS.md                      # Agent specifications
│   ├── N8N_INTEGRATION.md            # n8n workflow guide
│   └── SETUP.md                       # Installation guide
├── services/
│   ├── agent-coordinator/            # Main FastAPI service
│   └── git-operator/                 # Git operations service
└── n8n-workflows/                    # Pre-built workflow templates
```

---

### DoPlace

**Purpose**: Cloud service platform (replacement for IBM SpliceX)

**Location**: `/Users/steff/DEV/DoPlace`

**Contents**:
- Microservices (Rust core services, Python middleware, Next.js frontend)
- Implementation prompts for AI-assisted development
- Project-specific automation workflows
- Requirements documentation

**Key Files**:
```
DoPlace/
├── README.md                          # DoPlace project overview
├── docs/
│   ├── requirements/
│   │   └── REQUIREMENTS.md           # Functional requirements
│   ├── implementation/
│   │   ├── IMPLEMENTATION_PROMPTS.md # 40+ prompts for agents
│   │   └── PROMPT_VERSIONING.md      # Versioning system
│   ├── automation/
│   │   ├── AUTOMATION_WORKFLOWS.md   # n8n workflows (references ai-devops-agents)
│   │   └── AI_AGENT_SYSTEM_SETUP.md  # Agent setup (DoPlace-specific)
│   └── guides/
│       └── GETTING_STARTED.md        # Getting started guide
└── services/
    ├── core/                         # Rust microservices
    ├── middleware/                   # Python services
    └── frontend/                     # Next.js app
```

---

### digitalstoreold (Reference Only)

**Purpose**: IBM SpliceX reference system (DO NOT COPY CODE)

**Location**: `/Users/steff/DEV/digitalstoreold`

**Contents**:
- Legacy IBM SpliceX codebase
- Reference for understanding requirements only
- README_REFERENCE.md with usage warnings

**Important**: This contains proprietary IBM code. Only use it to understand functional requirements, never copy code.

---

## How They Work Together

### Development Workflow

1. **DoPlace** contains implementation prompts in `docs/implementation/`
2. **ai-devops-agents** receives prompts via API or n8n workflow
3. **Agents** generate code and place it in DoPlace service directories
4. **n8n workflows** orchestrate the entire process

### Example: Implementing a Feature

```
DoPlace/docs/implementation/prompts/catalog-service/v1.0.0.md
                    ↓
          n8n workflow triggers
                    ↓
   ai-devops-agents/services/agent-coordinator
                    ↓
        Code Generator Agent executes
                    ↓
   Generated code written to DoPlace/services/core/catalog-service/
                    ↓
            Git PR created automatically
```

### Integration Points

1. **Docker Compose Integration**
   - DoPlace's `docker-compose.yml` can include agent-coordinator service
   - Shared volumes allow agents to access DoPlace code

2. **n8n Workflows**
   - Workflows defined in both repositories
   - DoPlace-specific workflows reference ai-devops-agents API
   - Generic workflows live in ai-devops-agents/n8n-workflows/

3. **Documentation**
   - DoPlace docs reference ai-devops-agents for agent details
   - ai-devops-agents is generic and doesn't reference DoPlace

---

## Files Moved from DoPlace to ai-devops-agents

### Documentation Moved

The following content was **extracted and reorganized** into ai-devops-agents:

1. **AI_AGENT_SYSTEM_SETUP.md** → **docs/SETUP.md**
   - Repository setup instructions
   - Integration guide
   - Deployment instructions

2. **AI Agent Specifications** → **docs/AGENTS.md**
   - Created new comprehensive agent documentation
   - 7 agent types with detailed specifications
   - Context building, validation, error handling

3. **n8n Workflows** → **docs/N8N_INTEGRATION.md**
   - n8n installation on NixOS
   - 6 complete workflow examples
   - API reference
   - Best practices

### What Stayed in DoPlace

The following remain DoPlace-specific:

1. **REQUIREMENTS.md** - Functional requirements extracted from IBM system
2. **IMPLEMENTATION_PROMPTS.md** - 40+ prompts for building DoPlace
3. **PROMPT_VERSIONING.md** - Versioning system for prompts
4. **AUTOMATION_WORKFLOWS.md** - DoPlace-specific automation (now references ai-devops-agents)

---

## Benefits of Separation

### ✅ Reusability
- ai-devops-agents can be used with **any project**, not just DoPlace
- Other developers can use the agent system for their projects
- Community contributions improve the system for everyone

### ✅ Independent Versioning
- ai-devops-agents has its own version (currently 0.1.0)
- DoPlace has its own version
- Breaking changes in one don't affect the other

### ✅ Focused Development
- Agent system development is separate from DoPlace development
- Different teams can work on each repository
- Clear separation of concerns

### ✅ Open Source Potential
- ai-devops-agents can be open-sourced (MIT/Apache 2.0)
- DoPlace configuration and prompts can remain private
- Wider adoption and community support

### ✅ Testing and Deployment
- ai-devops-agents can be tested independently
- Docker images published to container registry
- Easy to update agent system without touching DoPlace

---

## Current Status

### ai-devops-agents Repository

**Status**: Ready to push to GitHub

**Commits**:
1. Initial commit with project structure
2. Add FastAPI service skeleton
3. Add architecture documentation
4. **Add comprehensive AI agent and n8n integration documentation** (latest)

**Next Steps**:
1. Push to GitHub: `git push -u origin main`
2. Implement agent coordinator service
3. Implement Code Generator Agent
4. Create n8n workflow templates
5. Publish Docker images

### DoPlace Repository

**Status**: Documentation updated with references to ai-devops-agents

**Latest Commit**: Update automation documentation to reference AI DevOps Agents repo

**Next Steps**:
1. Push to GitHub (if using remote)
2. Start implementing prompts using agent system
3. Set up n8n instance
4. Test agent integration

---

## Usage Examples

### Using ai-devops-agents with DoPlace

#### 1. Add to docker-compose.yml

```yaml
# DoPlace/docker-compose.yml
services:
  # ... existing services ...

  agent-coordinator:
    image: ghcr.io/yourusername/ai-agent-coordinator:latest
    environment:
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
      - PROJECT_PATH=/workspace
    volumes:
      - ./:/workspace
      - ./docs/implementation:/app/prompts:ro
    ports:
      - "8000:8000"
```

#### 2. Trigger Agent via API

```bash
# From DoPlace directory
curl -X POST http://localhost:8000/api/v1/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "task": "implement",
    "agent_type": "code-generator",
    "inputs": {
      "prompt_path": "docs/implementation/prompts/catalog-service/v1.0.0.md",
      "language": "rust",
      "output_path": "services/core/catalog-service/"
    }
  }'
```

#### 3. Use n8n Workflow

1. Import workflow from `ai-devops-agents/n8n-workflows/implement-feature.json`
2. Configure agent coordinator endpoint
3. Configure DoPlace project path
4. Trigger workflow manually or via webhook

### Using ai-devops-agents with Other Projects

The same system works with any project:

```bash
# For a Python project
curl -X POST http://localhost:8000/api/v1/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "task": "implement",
    "agent_type": "code-generator",
    "inputs": {
      "prompt_content": "Build a FastAPI endpoint for user registration...",
      "language": "python",
      "output_path": "src/api/users.py"
    }
  }'
```

---

## Maintenance

### Updating ai-devops-agents

When you improve the agent system:

1. Make changes in ai-devops-agents repo
2. Commit and push
3. Update Docker image version
4. Update DoPlace's docker-compose.yml to use new version
5. Test integration

### Updating DoPlace Prompts

When you add or modify implementation prompts:

1. Edit files in `DoPlace/docs/implementation/`
2. Follow prompt versioning scheme (v1.0.0, v1.1.0, etc.)
3. Agents automatically use the specified version
4. No changes needed to ai-devops-agents

---

## Questions & Answers

**Q: Can I use ai-devops-agents without DoPlace?**
A: Yes! It's a standalone system that works with any project.

**Q: Can I use DoPlace without ai-devops-agents?**
A: Yes, but you'd lose the autonomous development capabilities.

**Q: Where should I report bugs in the agent system?**
A: In the ai-devops-agents repository issues.

**Q: Where should I report bugs in DoPlace services?**
A: In the DoPlace repository issues.

**Q: Can I contribute agents to the system?**
A: Yes! Once ai-devops-agents is open-sourced, contributions are welcome.

**Q: How do I keep my DoPlace prompts private while using public agents?**
A: Prompts stay in your private DoPlace repo. The agent system is generic and doesn't contain project-specific information.

---

## Summary

| Aspect | ai-devops-agents | DoPlace |
|--------|------------------|---------|
| **Purpose** | Generic AI agent system | Cloud platform project |
| **Scope** | Reusable across projects | DoPlace-specific |
| **Documentation** | Agent specs, n8n integration | Requirements, prompts |
| **Code** | Agent coordinator, agents | Microservices, frontend |
| **License** | MIT (open source ready) | Private or custom |
| **Dependencies** | None on DoPlace | Uses ai-devops-agents |

---

**This organization ensures**:
- ✅ Clean separation of concerns
- ✅ Maximum reusability
- ✅ Independent development cycles
- ✅ Clear ownership and maintenance
- ✅ Potential for open-source contribution

---

**Document Version**: 1.0.0
**Last Updated**: 2025-10-01
