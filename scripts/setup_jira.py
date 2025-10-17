#!/usr/bin/env python3
"""
Jira Setup Script for AI DevOps Agents Project
This script creates all Jira issues with proper hierarchy and dependencies
"""

import os
import sys
import csv
from datetime import datetime, timedelta
from typing import Dict, List, Optional

# Check if jira library is installed
try:
    from jira import JIRA
except ImportError:
    print("❌ Error: jira library not installed")
    print("Install with: pip install jira")
    sys.exit(1)

class JiraProjectSetup:
    def __init__(self, server: str, email: str, api_token: str, project_key: str = "AIAGENT"):
        """Initialize Jira connection"""
        self.server = server
        self.project_key = project_key
        
        try:
            self.jira = JIRA(
                server=server,
                basic_auth=(email, api_token)
            )
            print(f"✅ Connected to Jira: {server}")
        except Exception as e:
            print(f"❌ Failed to connect to Jira: {e}")
            sys.exit(1)
        
        # Storage for created issues
        self.epics = {}
        self.stories = {}
        self.tasks = {}
        self.all_issues = []
        
    def create_project_if_not_exists(self):
        """Create project if it doesn't exist"""
        try:
            project = self.jira.project(self.project_key)
            print(f"✅ Project {self.project_key} already exists")
            return project
        except:
            print(f"Creating project {self.project_key}...")
            # Note: Creating projects requires admin permissions
            # You may need to create the project manually in Jira
            print(f"⚠️ Please create project '{self.project_key}' manually in Jira with:")
            print(f"   - Name: AI DevOps Agents")
            print(f"   - Key: {self.project_key}")
            print(f"   - Type: Scrum")
            return None
    
    def create_issues_from_csv(self, csv_file: str = "jira_import.csv"):
        """Create all issues from CSV file"""
        print(f"\n📋 Reading issues from {csv_file}...")
        
        with open(csv_file, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            issues = list(reader)
            
        print(f"Found {len(issues)} issues to create\n")
        
        # Create issues in order: Epics -> Stories -> Tasks
        for issue_type in ['Epic', 'Story', 'Task']:
            for row in issues:
                if row['Issue Type'] == issue_type:
                    self.create_single_issue(row)
        
        print(f"\n✅ Created {len(self.all_issues)} issues total")
        return self.all_issues
    
    def create_single_issue(self, row: Dict):
        """Create a single Jira issue"""
        try:
            # Build issue fields
            issue_dict = {
                'project': {'key': self.project_key},
                'summary': row['Summary'],
                'description': row['Description'],
                'issuetype': {'name': row['Issue Type']},
            }
            
            # Add priority if specified
            if row.get('Priority'):
                issue_dict['priority'] = {'name': row['Priority']}
            
            # Add labels
            if row.get('Labels'):
                issue_dict['labels'] = row['Labels'].split()
            
            # Add fix version
            if row.get('Fix Version'):
                # You may need to create versions first
                try:
                    issue_dict['fixVersions'] = [{'name': row['Fix Version']}]
                except:
                    pass
            
            # Add story points (custom field - adjust field ID as needed)
            if row.get('Story Points') and row['Story Points']:
                # Common field IDs: customfield_10016, customfield_10004, customfield_10001
                issue_dict['customfield_10016'] = float(row['Story Points'])
            
            # Create the issue
            new_issue = self.jira.create_issue(fields=issue_dict)
            print(f"✅ Created {new_issue.key}: {row['Summary'][:50]}...")
            
            # Store reference
            self.all_issues.append(new_issue)
            
            # Store by type for linking
            if row['Issue Type'] == 'Epic':
                self.epics[row['Summary']] = new_issue
            elif row['Issue Type'] == 'Story':
                self.stories[row['Summary']] = new_issue
                # Link to Epic if specified
                if row.get('Epic Name') and row['Epic Name'] in self.epics:
                    self.link_to_epic(new_issue, self.epics[row['Epic Name']])
            elif row['Issue Type'] == 'Task':
                self.tasks[row['Summary']] = new_issue
                # Link to Story if it's a subtask
                if row.get('Epic Name') and row['Epic Name'] in self.stories:
                    self.link_to_story(new_issue, self.stories[row['Epic Name']])
            
            return new_issue
            
        except Exception as e:
            print(f"❌ Failed to create '{row['Summary']}': {e}")
            return None
    
    def link_to_epic(self, issue, epic):
        """Link an issue to an epic"""
        try:
            self.jira.add_issues_to_epic(epic.key, [issue.key])
            print(f"   └─ Linked {issue.key} to Epic {epic.key}")
        except Exception as e:
            print(f"   └─ Failed to link to Epic: {e}")
    
    def link_to_story(self, task, story):
        """Link a task as subtask to a story"""
        try:
            # Try to convert to subtask
            # Note: This might require specific Jira configuration
            self.jira.create_issue_link(
                type="Subtask",
                inwardIssue=story.key,
                outwardIssue=task.key
            )
            print(f"   └─ Linked {task.key} as subtask of {story.key}")
        except:
            # Fallback to regular link
            try:
                self.jira.create_issue_link(
                    type="Relates",
                    inwardIssue=story.key,
                    outwardIssue=task.key
                )
                print(f"   └─ Linked {task.key} to {story.key}")
            except Exception as e:
                print(f"   └─ Failed to link: {e}")
    
    def create_sprints(self, board_id: Optional[int] = None):
        """Create sprint structure"""
        if not board_id:
            print("\n⚠️ Please provide board_id to create sprints")
            print("Find your board ID in Jira URL: .../boards/[BOARD_ID]/...")
            return
        
        print("\n🏃 Creating Sprints...")
        
        sprints = [
            ("Sprint 1: Foundation", "Database, API, and Queue foundation"),
            ("Sprint 2: AI Integration", "Context builder and AI provider integration"),
            ("Sprint 3: First Agent", "Code Generator Agent operational"),
            ("Sprint 4: Extended Features", "Testing, Git, n8n integration"),
            ("Sprint 5: Production", "Additional agents and production readiness")
        ]
        
        start_date = datetime.now() + timedelta(days=(7 - datetime.now().weekday()))  # Next Monday
        
        for i, (name, goal) in enumerate(sprints):
            sprint_name = f"{self.project_key} {name}"
            sprint_start = start_date + timedelta(weeks=i)
            sprint_end = sprint_start + timedelta(days=5)  # 5-day sprints
            
            try:
                sprint = self.jira.create_sprint(
                    name=sprint_name,
                    board_id=board_id,
                    startDate=sprint_start.isoformat(),
                    endDate=sprint_end.isoformat(),
                    goal=goal
                )
                print(f"✅ Created {sprint_name}")
            except Exception as e:
                print(f"❌ Failed to create sprint: {e}")
    
    def set_dependencies(self):
        """Set up issue dependencies"""
        print("\n🔗 Setting up dependencies...")
        
        dependencies = [
            ("Sprint 2 - Task API Endpoints", "Sprint 1 - Database Foundation"),
            ("Sprint 3 - Redis Queue", "Sprint 2 - Task API Endpoints"),
            ("Sprint 4 - Context Builder", "Sprint 3 - Redis Queue"),
            ("Sprint 5 - Anthropic Integration", "Sprint 4 - Context Builder"),
            ("Sprint 6 - Code Generator Agent", "Sprint 5 - Anthropic Integration"),
            ("Sprint 7 - Testing Framework", "Sprint 6 - Code Generator Agent"),
            ("Sprint 8 - Git Operations", "Sprint 6 - Code Generator Agent"),
            ("Sprint 9 - n8n Workflows", "Sprint 6 - Code Generator Agent"),
            ("Sprint 10 - Additional Agents", "Sprint 7 - Testing Framework"),
            ("Sprint 11 - Production Hardening", "Sprint 10 - Additional Agents"),
            ("Sprint 12 - DoPlace Integration", "Sprint 11 - Production Hardening"),
        ]
        
        for dependent, blocker in dependencies:
            if dependent in self.stories and blocker in self.stories:
                try:
                    self.jira.create_issue_link(
                        type="Blocks",
                        inwardIssue=self.stories[dependent].key,
                        outwardIssue=self.stories[blocker].key
                    )
                    print(f"✅ {self.stories[blocker].key} blocks {self.stories[dependent].key}")
                except Exception as e:
                    print(f"❌ Failed to create dependency: {e}")
    
    def create_dashboard(self):
        """Create project dashboard"""
        print("\n📊 Creating Dashboard...")
        
        # Create saved filters first
        filters = [
            ("Current Sprint Work", f'project = {self.project_key} AND Sprint in openSprints() ORDER BY priority DESC'),
            ("All Epics", f'project = {self.project_key} AND issuetype = Epic ORDER BY summary'),
            ("High Priority", f'project = {self.project_key} AND priority = High AND resolution = Unresolved'),
            ("My Tasks", f'project = {self.project_key} AND assignee = currentUser() AND resolution = Unresolved'),
            ("Blocked Items", f'project = {self.project_key} AND labels = blocked'),
        ]
        
        created_filters = []
        for name, jql in filters:
            try:
                filter_obj = self.jira.create_filter(
                    name=f"{self.project_key} - {name}",
                    jql=jql,
                    description=f"Filter for {name}",
                    favourite=True
                )
                created_filters.append(filter_obj)
                print(f"✅ Created filter: {name}")
            except Exception as e:
                print(f"❌ Failed to create filter '{name}': {e}")
        
        print("\n📈 Dashboard widgets to add manually:")
        print("1. Sprint Burndown Chart")
        print("2. Epic Progress Pie Chart")
        print("3. Sprint Velocity Chart")
        print("4. Two-dimensional Statistics (Status vs Priority)")
        print("5. Filter Results (My Tasks)")
        print("6. Activity Stream")
    
    def generate_report(self):
        """Generate summary report"""
        print("\n" + "="*60)
        print("📊 AI DEVOPS AGENTS - JIRA SETUP COMPLETE")
        print("="*60)
        
        print(f"\n✅ Created Issues Summary:")
        print(f"   • Epics: {len(self.epics)}")
        print(f"   • Stories: {len(self.stories)}")
        print(f"   • Tasks: {len(self.tasks)}")
        print(f"   • Total: {len(self.all_issues)}")
        
        print(f"\n🔗 Quick Links:")
        print(f"   • Project: {self.server}/projects/{self.project_key}")
        print(f"   • Board: {self.server}/secure/RapidBoard.jspa?projectKey={self.project_key}")
        print(f"   • Backlog: {self.server}/secure/RapidBoard.jspa?projectKey={self.project_key}&view=planning")
        
        print(f"\n📝 Next Steps:")
        print(f"   1. Assign issues to sprints in the backlog")
        print(f"   2. Set team members and capacity")
        print(f"   3. Start Sprint 1")
        print(f"   4. Begin implementation!")
        
        print(f"\n🚀 Ready to start development!")
        print("="*60)


def main():
    """Main execution function"""
    print("="*60)
    print("🚀 AI DEVOPS AGENTS - JIRA PROJECT SETUP")
    print("="*60)
    
    # Get configuration
    server = input("\n📍 Jira Server URL (e.g., https://company.atlassian.net): ").strip()
    if not server:
        print("❌ Server URL is required")
        sys.exit(1)
    
    email = input("📧 Your Jira email: ").strip()
    if not email:
        print("❌ Email is required")
        sys.exit(1)
    
    # Get API token (hidden input)
    print("🔑 API Token (get from https://id.atlassian.com/manage-profile/security/api-tokens)")
    api_token = input("   Token: ").strip()
    if not api_token:
        print("❌ API token is required")
        sys.exit(1)
    
    project_key = input("📁 Project Key (default: AIAGENT): ").strip() or "AIAGENT"
    
    # Initialize Jira setup
    setup = JiraProjectSetup(server, email, api_token, project_key)
    
    # Check if project exists
    setup.create_project_if_not_exists()
    
    # Create issues
    setup.create_issues_from_csv()
    
    # Set up dependencies
    setup.set_dependencies()
    
    # Create dashboard elements
    setup.create_dashboard()
    
    # Ask about sprints
    board_id = input("\n🏃 Enter Board ID to create sprints (or press Enter to skip): ").strip()
    if board_id and board_id.isdigit():
        setup.create_sprints(int(board_id))
    
    # Generate report
    setup.generate_report()


if __name__ == "__main__":
    main()
