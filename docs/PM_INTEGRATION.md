# AI DevOps Agents - Project Management Integration Guide

## Overview

This guide explains how to integrate Claude and the AI DevOps Agents system with project management tools like Jira, Linear, Asana, and GitHub Projects for enhanced visibility and collaboration.

---

## 🎯 Integration Strategies with Claude

### Current Claude Capabilities

**What Claude CAN do:**
1. **Generate** Jira tickets, epics, and stories in proper format
2. **Parse** Jira exports (CSV, JSON) when you provide them
3. **Create** status reports from your updates
4. **Suggest** ticket decomposition and story points
5. **Format** updates for Jira comments
6. **Generate** JQL queries for searching
7. **Create** automation rules and workflows

**What Claude CANNOT do (directly):**
- Make API calls to Jira
- Update tickets in real-time
- Access your Jira instance directly
- Receive webhooks from Jira

**Solution**: Use n8n as the bridge between Claude/AI Agents and Jira!

---

## 🔄 n8n + Jira Integration Architecture

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│                 │     │                 │     │                 │
│      Jira       │────▶│      n8n        │────▶│   AI Agents     │
│                 │◀────│   Workflows     │◀────│   + Claude      │
│                 │     │                 │     │                 │
└─────────────────┘     └─────────────────┘     └─────────────────┘
       ▲                         │                         │
       │                         │                         │
       └─────────────────────────┴─────────────────────────┘
                     Automated Updates Loop
```

---

## 🚀 Method 1: n8n + Jira Integration (Recommended)

### Setup Instructions

#### Step 1: Install n8n Jira Node
```bash
# In your n8n instance
npm install n8n-nodes-base
# Jira node is included by default
```

#### Step 2: Create Jira Integration Workflow
```json
{
  "name": "AI Agent Jira Integration",
  "nodes": [
    {
      "name": "Jira Trigger",
      "type": "n8n-nodes-base.jiraTrigger",
      "parameters": {
        "events": ["issue:created", "issue:updated"],
        "jql": "project = AIAGENT AND labels = ai-implementation"
      }
    },
    {
      "name": "Call AI Agent",
      "type": "n8n-nodes-base.httpRequest",
      "parameters": {
        "url": "http://agent-coordinator:8000/api/v1/tasks",
        "method": "POST",
        "bodyParametersJson": {
          "task": "implement",
          "agent_type": "code-generator",
          "inputs": {
            "jira_issue_key": "={{ $json.issue.key }}",
            "description": "={{ $json.issue.fields.description }}",
            "acceptance_criteria": "={{ $json.issue.fields.customfield_10100 }}"
          }
        }
      }
    },
    {
      "name": "Update Jira",
      "type": "n8n-nodes-base.jira",
      "parameters": {
        "operation": "update",
        "issueKey": "={{ $json.issue.key }}",
        "updateFields": {
          "status": "In Progress",
          "comment": "AI Agent started implementation. Task ID: {{ $json.task_id }}"
        }
      }
    }
  ]
}
```

#### Step 3: Create Monitoring Workflow
```json
{
  "name": "Sync Agent Progress to Jira",
  "nodes": [
    {
      "name": "Poll Agent Status",
      "type": "n8n-nodes-base.httpRequest",
      "parameters": {
        "url": "http://agent-coordinator:8000/api/v1/tasks/{{ $json.task_id }}"
      }
    },
    {
      "name": "Update Jira Progress",
      "type": "n8n-nodes-base.jira",
      "parameters": {
        "operation": "update",
        "updateFields": {
          "customfield_10105": "={{ $json.progress }}%",
          "comment": "Progress: {{ $json.status }}\nFiles created: {{ $json.files_created }}"
        }
      }
    }
  ]
}
```

---

## 📋 Method 2: GitHub Projects Integration

### Why GitHub Projects?
- Native integration with code repository
- Free for public repos
- Good API support
- Built-in automation rules

### Setup GitHub Project
```yaml
# .github/project.yml
name: AI DevOps Agents Development

columns:
  - name: Backlog
    automation:
      - add_issue: true
      - add_pr: false
  
  - name: Sprint Ready
    automation:
      - filter: "label:sprint-ready"
  
  - name: In AI Development
    automation:
      - filter: "label:ai-agent-active"
  
  - name: Testing
    automation:
      - filter: "label:testing"
  
  - name: Done
    automation:
      - closed_issue: true
      - merged_pr: true

automation_rules:
  - name: "Move to AI Development when agent starts"
    trigger: "label:ai-agent-active added"
    action: "move_to_column:In AI Development"
  
  - name: "Create PR when implementation complete"
    trigger: "comment contains 'AI: Implementation complete'"
    action: "create_pr"
```

### GitHub Actions Integration
```yaml
# .github/workflows/sync-with-agents.yml
name: Sync with AI Agents

on:
  issues:
    types: [labeled]

jobs:
  trigger-agent:
    if: contains(github.event.label.name, 'ai-implement')
    runs-on: ubuntu-latest
    steps:
      - name: Parse Issue
        id: parse
        run: |
          echo "sprint=$(echo '${{ github.event.issue.body }}' | grep 'Sprint:' | cut -d' ' -f2)" >> $GITHUB_OUTPUT
          echo "story_points=$(echo '${{ github.event.issue.body }}' | grep 'Points:' | cut -d' ' -f2)" >> $GITHUB_OUTPUT
      
      - name: Trigger AI Agent
        run: |
          curl -X POST http://your-agent-coordinator/api/v1/tasks \
            -H "Content-Type: application/json" \
            -d '{
              "task": "implement",
              "agent_type": "code-generator",
              "inputs": {
                "github_issue": "${{ github.event.issue.number }}",
                "sprint": "${{ steps.parse.outputs.sprint }}",
                "story_points": "${{ steps.parse.outputs.story_points }}"
              }
            }'
      
      - name: Update Project Card
        uses: actions/github-script@v6
        with:
          script: |
            await github.rest.projects.moveCard({
              card_id: ${{ github.event.project_card.id }},
              position: 'top',
              column_id: ${{ github.event.project.in_development_column_id }}
            });
```

---

## 🔧 Method 3: Linear Integration

### Why Linear?
- Modern, fast interface
- Excellent API
- Built-in cycles (sprints)
- Good automation support

### Linear Webhook to n8n
```javascript
// n8n Function Node: Process Linear Webhook
const linearPayload = items[0].json;

if (linearPayload.type === 'Issue' && linearPayload.action === 'create') {
  const issue = linearPayload.data;
  
  // Check if it's an AI implementation task
  if (issue.labels?.some(label => label.name === 'ai-implementation')) {
    // Trigger AI Agent
    const agentTask = {
      task: 'implement',
      agent_type: 'code-generator',
      inputs: {
        linear_issue_id: issue.id,
        title: issue.title,
        description: issue.description,
        priority: issue.priority,
        estimate: issue.estimate,
        cycle: issue.cycle?.name
      }
    };
    
    // Call agent coordinator
    const response = await $helpers.request({
      method: 'POST',
      url: 'http://agent-coordinator:8000/api/v1/tasks',
      body: agentTask,
      json: true
    });
    
    // Update Linear issue
    await $helpers.request({
      method: 'POST',
      url: 'https://api.linear.app/graphql',
      headers: {
        'Authorization': `Bearer ${process.env.LINEAR_API_KEY}`
      },
      body: {
        query: `
          mutation UpdateIssue($id: String!, $input: IssueUpdateInput!) {
            issueUpdate(id: $id, input: $input) {
              issue {
                id
                title
                state {
                  name
                }
              }
            }
          }
        `,
        variables: {
          id: issue.id,
          input: {
            stateId: 'in-progress-state-id',
            description: issue.description + '\n\n---\nAI Agent Task ID: ' + response.task_id
          }
        }
      }
    });
  }
}

return items;
```

---

## 📊 Method 4: Claude Session Management with PM Tools

### Best Practice: Structured Updates

Create a template for Claude sessions that includes PM tool updates:

```markdown
# Session Start Template

## Current Sprint: Sprint 3 (from Jira/Linear)
**Sprint Goal**: Implement Redis Queue
**Story Points Completed**: 13/21
**Current Ticket**: AIAGENT-15

## Today's Tickets
1. AIAGENT-15: Implement Redis connection manager (3 points)
2. AIAGENT-16: Create task queue abstractions (5 points)
3. AIAGENT-17: Add worker process (3 points)

## Updates from Last Session
- Completed: AIAGENT-12, AIAGENT-13
- Blocked: None
- PR Created: #24

---

Let's work on AIAGENT-15: Redis connection manager
[paste ticket description]
```

### Generate Jira Updates with Claude

Ask Claude to format updates:
```
Based on our session, generate a Jira comment for ticket AIAGENT-15:
- Work completed
- Files changed
- Tests added
- Remaining work
```

Claude will format it properly:
```
h3. Progress Update

*Status*: 70% Complete

*Completed Today:*
- ✅ Implemented Redis connection pool
- ✅ Added connection retry logic
- ✅ Created queue abstractions
- ✅ Unit tests for connection manager

*Files Modified:*
{code}
services/agent-coordinator/src/queue/redis_queue.py
services/agent-coordinator/src/queue/worker.py
services/agent-coordinator/tests/test_queue.py
{code}

*Remaining Work:*
- [ ] Add integration tests
- [ ] Implement dead letter queue
- [ ] Add monitoring metrics

*Branch*: feature/AIAGENT-15-redis-queue
*PR*: Ready for review tomorrow
```

---

## 🤖 Method 5: Custom Integration Service

Create a dedicated service that bridges Claude/AI Agents with your PM tool:

```python
# services/pm-bridge/src/main.py
from fastapi import FastAPI, BackgroundTasks
from typing import Optional
import httpx
from jira import JIRA

app = FastAPI(title="PM Bridge Service")

# Initialize Jira client
jira = JIRA(
    server="https://your-company.atlassian.net",
    basic_auth=("email@example.com", "api_token")
)

@app.post("/sync/task-to-jira")
async def sync_task_to_jira(
    task_id: str,
    jira_issue_key: str,
    background_tasks: BackgroundTasks
):
    """Sync AI Agent task progress to Jira"""
    
    # Get task status from Agent Coordinator
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"http://agent-coordinator:8000/api/v1/tasks/{task_id}"
        )
        task_data = response.json()
    
    # Update Jira
    jira_issue = jira.issue(jira_issue_key)
    
    # Add comment with progress
    comment = f"""
    AI Agent Progress Update:
    - Status: {task_data['status']}
    - Progress: {task_data['progress']}%
    - Files Created: {len(task_data.get('files_created', []))}
    - Tests Passed: {task_data.get('tests_passed', 0)}
    """
    
    jira.add_comment(jira_issue, comment)
    
    # Update custom fields
    jira_issue.update(
        fields={
            'customfield_10100': task_data['progress'],  # Progress field
            'customfield_10101': task_data['status'],    # AI Status field
        }
    )
    
    # Transition issue if complete
    if task_data['status'] == 'completed':
        jira.transition_issue(jira_issue, 'Done')
    
    return {"status": "synced", "jira_issue": jira_issue_key}

@app.post("/create/jira-from-sprint")
async def create_jira_from_sprint(sprint_number: int):
    """Create Jira tickets from sprint plan"""
    
    # Read sprint plan
    with open("/workspace/SPRINT_PLAN.md", "r") as f:
        sprint_plan = f.read()
    
    # Parse sprint details (simplified)
    sprint_data = parse_sprint(sprint_plan, sprint_number)
    
    # Create epic for sprint
    epic = jira.create_issue(
        project='AIAGENT',
        summary=f"Sprint {sprint_number}: {sprint_data['name']}",
        description=sprint_data['goal'],
        issuetype={'name': 'Epic'}
    )
    
    # Create tasks for each deliverable
    for task in sprint_data['tasks']:
        issue = jira.create_issue(
            project='AIAGENT',
            summary=task['name'],
            description=task['description'],
            issuetype={'name': 'Task'},
            parent={'key': epic.key},
            customfield_10100=task['estimated_hours'],  # Story points
            labels=['ai-implementation', f'sprint-{sprint_number}']
        )
    
    return {"epic": epic.key, "tasks_created": len(sprint_data['tasks'])}
```

---

## 📱 Method 6: Asana Integration

### Asana Webhook to n8n
```json
{
  "name": "Asana AI Agent Integration",
  "nodes": [
    {
      "name": "Asana Trigger",
      "type": "n8n-nodes-base.asanaTrigger",
      "parameters": {
        "resource": "task",
        "event": "added",
        "filters": {
          "project": "AI DevOps Agents",
          "tag": "ai-implementation"
        }
      }
    },
    {
      "name": "Process Asana Task",
      "type": "n8n-nodes-base.function",
      "parameters": {
        "functionCode": "// Extract Asana task details\nconst task = items[0].json;\nconst customFields = {};\n\ntask.custom_fields.forEach(field => {\n  customFields[field.name] = field.text_value || field.number_value;\n});\n\nreturn [{\n  json: {\n    asana_gid: task.gid,\n    name: task.name,\n    notes: task.notes,\n    sprint: customFields['Sprint'],\n    story_points: customFields['Story Points'],\n    agent_type: customFields['Agent Type'] || 'code-generator'\n  }\n}];"
      }
    },
    {
      "name": "Trigger AI Agent",
      "type": "n8n-nodes-base.httpRequest",
      "parameters": {
        "url": "http://agent-coordinator:8000/api/v1/tasks",
        "method": "POST"
      }
    },
    {
      "name": "Update Asana",
      "type": "n8n-nodes-base.asana",
      "parameters": {
        "operation": "update",
        "id": "={{ $json.asana_gid }}",
        "updateFields": {
          "completed": false,
          "notes": "={{ $json.notes }}\n\n---\nAI Agent Task ID: {{ $json.task_id }}\nStatus: In Progress"
        }
      }
    }
  ]
}
```

---

## 📈 Method 7: Progress Tracking Dashboard

### Create a Unified Dashboard
```html
<!-- dashboard.html -->
<!DOCTYPE html>
<html>
<head>
    <title>AI DevOps Agents - Project Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
</head>
<body>
    <div id="dashboard">
        <h1>AI Agents Project Status</h1>
        
        <!-- Sprint Progress -->
        <div class="sprint-progress">
            <h2>Current Sprint: <span id="sprint-name"></span></h2>
            <canvas id="sprint-chart"></canvas>
        </div>
        
        <!-- Jira Integration Status -->
        <div class="jira-status">
            <h2>Jira Tickets</h2>
            <table id="jira-tickets">
                <thead>
                    <tr>
                        <th>Key</th>
                        <th>Summary</th>
                        <th>AI Status</th>
                        <th>Progress</th>
                    </tr>
                </thead>
                <tbody></tbody>
            </table>
        </div>
        
        <!-- Agent Activity -->
        <div class="agent-activity">
            <h2>Agent Activity</h2>
            <canvas id="agent-chart"></canvas>
        </div>
    </div>
    
    <script>
    // Fetch data from both Jira and Agent Coordinator
    async function updateDashboard() {
        // Get sprint data
        const sprintResponse = await fetch('/api/current-sprint');
        const sprintData = await sprintResponse.json();
        
        // Get Jira tickets
        const jiraResponse = await fetch('/api/jira-tickets');
        const jiraTickets = await jiraResponse.json();
        
        // Get agent tasks
        const agentResponse = await fetch('http://agent-coordinator:8000/api/v1/tasks');
        const agentTasks = await agentResponse.json();
        
        // Update UI
        updateSprintChart(sprintData);
        updateJiraTable(jiraTickets, agentTasks);
        updateAgentChart(agentTasks);
    }
    
    // Refresh every 30 seconds
    setInterval(updateDashboard, 30000);
    updateDashboard();
    </script>
</body>
</html>
```

---

## 🎯 Recommended Setup for AI DevOps Agents

### Optimal Configuration
1. **Primary**: GitHub Projects (native integration with code)
2. **Bridge**: n8n workflows for automation
3. **Optional**: Jira/Linear for enterprise teams
4. **Dashboard**: Custom web dashboard for real-time status

### Implementation Steps
1. **Week 1**: Use GitHub Projects + manual Claude updates
2. **Week 2**: Add n8n automation workflows
3. **Week 3**: Integrate with team's PM tool (if needed)
4. **Week 4**: Deploy monitoring dashboard

---

## 📝 Claude Session Templates for PM Integration

### Starting Session with Jira Context
```
I'm working on the AI DevOps Agents project.
Current Jira Sprint: AIAGENT Sprint 3
Tickets for today:
- AIAGENT-15: Redis Queue Implementation (3 points)
- AIAGENT-16: Worker Process (5 points)

Starting with AIAGENT-15.
[paste ticket description]

Please help implement this following our SPRINT_PLAN.md for Sprint 3.
```

### Ending Session with Status Update
```
Session complete. Please generate:
1. Jira comment for AIAGENT-15
2. Git commit message
3. PR description
4. Update for tomorrow's standup

Work completed:
- [list what was done]
```

---

## 🚀 Quick Start Commands

### Create All Jira Tickets from Sprint Plan
```python
# create_jira_tickets.py
import os
from jira import JIRA
import re

# Connect to Jira
jira = JIRA(
    server=os.getenv('JIRA_SERVER'),
    basic_auth=(os.getenv('JIRA_EMAIL'), os.getenv('JIRA_TOKEN'))
)

# Read sprint plan
with open('SPRINT_PLAN.md', 'r') as f:
    content = f.read()

# Parse sprints
sprints = re.findall(r'## Sprint (\d+): (.*?)\n.*?Goal\*\*: (.*?)\n', content)

# Create epic
epic = jira.create_issue(
    project='AIAGENT',
    summary='AI DevOps Agents Implementation',
    issuetype={'name': 'Epic'}
)

# Create tickets for each sprint
for sprint_num, sprint_name, sprint_goal in sprints:
    issue = jira.create_issue(
        project='AIAGENT',
        summary=f"Sprint {sprint_num}: {sprint_name}",
        description=sprint_goal,
        issuetype={'name': 'Story'},
        parent={'key': epic.key},
        labels=['ai-implementation', f'sprint-{sprint_num}']
    )
    print(f"Created {issue.key}: Sprint {sprint_num}")
```

---

## 📊 Metrics to Track

### Key Performance Indicators
1. **Sprint Velocity**: Story points completed per sprint
2. **Agent Success Rate**: Successful tasks / Total tasks
3. **Code Quality**: Test coverage, lint scores
4. **Time Saved**: Hours automated vs manual coding
5. **PR Approval Time**: Time from creation to merge

### Sample Jira Dashboard Queries (JQL)
```sql
-- Current sprint work
project = AIAGENT AND sprint in openSprints()

-- AI Agent tasks
project = AIAGENT AND labels = "ai-implementation"

-- Blocked items
project = AIAGENT AND status = Blocked

-- Completed by AI
project = AIAGENT AND labels = "ai-completed" AND resolved >= -7d

-- Performance metrics
project = AIAGENT AND "Story Points" is not EMPTY 
  ORDER BY "Story Points" DESC
```

---

## 🔄 Continuous Improvement

### Weekly Retrospective Template
```markdown
# Week [N] Retrospective

## Metrics
- Stories Completed: X/Y
- AI Agent Tasks: Successful: X, Failed: Y
- Code Generated: X files, Y lines
- Tests Written: X unit, Y integration
- PRs Merged: X

## What Went Well
- [List successes]

## What Could Improve
- [List challenges]

## Action Items
- [ ] [Specific improvement]
- [ ] [Process change]
- [ ] [Tool update]

## Next Week's Goals
- Complete Sprint [N]
- Target: X story points
- Focus: [specific area]
```

---

**Version**: 1.0.0
**Last Updated**: 2025-10-02
**Tools Covered**: Jira, GitHub Projects, Linear, Asana, Custom Integration
