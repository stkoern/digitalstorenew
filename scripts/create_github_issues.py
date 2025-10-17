#!/usr/bin/env python3
"""
Quick script to create GitHub Issues from the Sprint Plan
Run this to instantly populate GitHub Projects with all sprints
"""

import re
import subprocess
import json

def parse_sprint_plan():
    """Parse SPRINT_PLAN.md and extract sprint information"""
    with open('SPRINT_PLAN.md', 'r') as f:
        content = f.read()
    
    # Extract sprints using regex
    sprint_pattern = r'## Sprint (\d+): ([^\n]+)\n\*\*Goal\*\*: ([^\n]+)\n\*\*Duration\*\*: ([^\n]+)'
    sprints = re.findall(sprint_pattern, content)
    
    return sprints

def create_github_issue(sprint_num, title, goal, duration):
    """Create a GitHub issue for a sprint"""
    
    # Format the issue body
    body = f"""## Sprint {sprint_num}: {title}

**Goal**: {goal}
**Duration**: {duration}

### Tasks
See SPRINT_PLAN.md for detailed tasks.

### Labels
- `sprint-{sprint_num}`
- `ai-implementation`
- `documentation`

### Acceptance Criteria
- [ ] All sprint tasks completed
- [ ] Tests passing
- [ ] Documentation updated
- [ ] Code committed

---
*This issue was auto-generated from SPRINT_PLAN.md*
"""
    
    # Create issue using GitHub CLI
    cmd = [
        'gh', 'issue', 'create',
        '--title', f'Sprint {sprint_num}: {title}',
        '--body', body,
        '--label', 'enhancement',
        '--label', f'sprint-{sprint_num}',
        '--project', 'AI DevOps Agents'
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Created issue for Sprint {sprint_num}: {title}")
            return result.stdout.strip()
        else:
            print(f"❌ Failed to create issue for Sprint {sprint_num}: {result.stderr}")
            return None
    except Exception as e:
        print(f"❌ Error creating issue: {e}")
        return None

def main():
    """Main function"""
    print("🚀 Creating GitHub Issues from Sprint Plan...")
    print("-" * 50)
    
    # Check if gh CLI is installed
    try:
        subprocess.run(['gh', '--version'], capture_output=True, check=True)
    except:
        print("❌ GitHub CLI (gh) not installed!")
        print("Install with: brew install gh")
        print("Then auth with: gh auth login")
        return
    
    # Parse sprints
    sprints = parse_sprint_plan()
    print(f"📋 Found {len(sprints)} sprints in SPRINT_PLAN.md\n")
    
    # Create issues
    created_issues = []
    for sprint_num, title, goal, duration in sprints:
        issue_url = create_github_issue(sprint_num, title, goal, duration)
        if issue_url:
            created_issues.append({
                'sprint': sprint_num,
                'title': title,
                'url': issue_url
            })
    
    # Summary
    print("\n" + "=" * 50)
    print(f"✅ Created {len(created_issues)} GitHub issues")
    
    if created_issues:
        print("\n📋 Created Issues:")
        for issue in created_issues:
            print(f"  Sprint {issue['sprint']}: {issue['url']}")
        
        print("\n🎯 Next Steps:")
        print("1. Visit: https://github.com/yourusername/ai-devops-agents/issues")
        print("2. Add to GitHub Project board")
        print("3. Start with Sprint 1!")

if __name__ == "__main__":
    main()
