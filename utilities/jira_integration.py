"""
JIRA Integration Module

This module provides functionality for integrating with JIRA to automatically
create and manage defects based on test failures.
"""

import json
import os
from jira import JIRA
from typing import Dict, List, Any, Optional
import logging
from datetime import datetime
import base64

logger = logging.getLogger(__name__)


class JiraIntegration:
    """
    Class for managing JIRA integration and defect creation.
    """
    
    def __init__(self, config_path: str = "configs/jira_config.json"):
        """
        Initialize JIRA integration.
        
        Args:
            config_path (str): Path to JIRA configuration file
        """
        self.config_path = config_path
        self.config = self._load_config()
        self.jira = self._connect_to_jira()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load JIRA configuration from JSON file."""
        try:
            if os.path.exists(self.config_path):
                with open(self.config_path, 'r') as f:
                    return json.load(f)
            else:
                # Create default config if not exists
                default_config = {
                    "server": "https://your-domain.atlassian.net",
                    "username": "your-email@company.com",
                    "api_token": "your-api-token",
                    "project_key": "TEST",
                    "issue_type": "Bug",
                    "priority": "Medium",
                    "assignee": None,
                    "labels": ["automation", "test-failure"],
                    "components": [],
                    "custom_fields": {}
                }
                
                # Create config directory if it doesn't exist
                os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
                
                with open(self.config_path, 'w') as f:
                    json.dump(default_config, f, indent=4)
                
                logger.warning(f"Default JIRA config created at {self.config_path}. Please update with your credentials.")
                return default_config
                
        except Exception as e:
            logger.error(f"Error loading JIRA config: {str(e)}")
            return {}
    
    def _connect_to_jira(self) -> Optional[JIRA]:
        """
        Connect to JIRA using configured credentials.
        
        Returns:
            JIRA: JIRA client instance or None if connection fails
        """
        try:
            if not self.config.get('server') or not self.config.get('username') or not self.config.get('api_token'):
                logger.warning("JIRA credentials not configured. Defect creation will be disabled.")
                return None
            
            # Create JIRA client with API token authentication
            jira = JIRA(
                server=self.config['server'],
                basic_auth=(self.config['username'], self.config['api_token'])
            )
            
            # Test connection
            user = jira.current_user()
            logger.info(f"Connected to JIRA as {user}")
            return jira
            
        except Exception as e:
            logger.error(f"Failed to connect to JIRA: {str(e)}")
            return None
    
    def create_defect(self, test_name: str, error_message: str, test_details: Dict[str, Any],
                     screenshot_path: str = None, priority: str = None) -> Optional[str]:
        """
        Create a defect in JIRA for a failed test.
        
        Args:
            test_name (str): Name of the failed test
            error_message (str): Error message from the test failure
            test_details (Dict[str, Any]): Additional test execution details
            screenshot_path (str, optional): Path to screenshot file
            priority (str, optional): Defect priority (overrides default)
            
        Returns:
            str: JIRA issue key if created successfully, None otherwise
        """
        if not self.jira:
            logger.warning("JIRA not connected. Cannot create defect.")
            return None
        
        try:
            # Prepare issue summary and description
            summary = f"Automation Test Failure: {test_name}"
            
            description = self._build_description(test_name, error_message, test_details)
            
            # Prepare issue fields
            issue_fields = {
                'project': {'key': self.config['project_key']},
                'summary': summary,
                'description': description,
                'issuetype': {'name': self.config['issue_type']},
                'priority': {'name': priority or self.config['priority']},
                'labels': self.config['labels']
            }
            
            # Add assignee if specified
            if self.config.get('assignee'):
                issue_fields['assignee'] = {'name': self.config['assignee']}
            
            # Add components if specified
            if self.config.get('components'):
                issue_fields['components'] = [{'name': comp} for comp in self.config['components']]
            
            # Add custom fields
            for field_id, field_value in self.config.get('custom_fields', {}).items():
                issue_fields[field_id] = field_value
            
            # Create issue
            new_issue = self.jira.create_issue(fields=issue_fields)
            issue_key = new_issue.key
            
            logger.info(f"Defect created successfully: {issue_key}")
            
            # Attach screenshot if provided
            if screenshot_path and os.path.exists(screenshot_path):
                self._attach_screenshot(issue_key, screenshot_path)
            
            return issue_key
            
        except Exception as e:
            logger.error(f"Error creating JIRA defect: {str(e)}")
            return None
    
    def _build_description(self, test_name: str, error_message: str, 
                          test_details: Dict[str, Any]) -> str:
        """
        Build formatted description for JIRA issue.
        
        Args:
            test_name (str): Name of the failed test
            error_message (str): Error message
            test_details (Dict[str, Any]): Test execution details
            
        Returns:
            str: Formatted description
        """
        description = f"""
h2. Test Failure Details

*Test Name:* {test_name}
*Execution Time:* {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

h3. Error Information
{{code}}
{error_message}
{{code}}

h3. Environment Details
*Browser:* {test_details.get('browser', 'N/A')}
*Environment:* {test_details.get('environment', 'N/A')}
*Build Version:* {test_details.get('build_version', 'N/A')}
*Platform:* {test_details.get('platform', 'N/A')}
*Test Suite:* {test_details.get('test_suite', 'N/A')}

h3. Reproduction Steps
1. Execute automated test: {test_name}
2. Verify test environment configuration
3. Check application state and data

h3. Expected vs Actual Result
*Expected:* Test should pass successfully
*Actual:* Test failed with error: {error_message[:100]}...

h3. Additional Information
*Test Duration:* {test_details.get('duration', 'N/A')} seconds
*Retry Attempts:* {test_details.get('retry_count', 0)}
*Test Data Used:* {test_details.get('test_data', 'N/A')}

_This defect was automatically created by the Test Automation Framework._
"""
        return description.strip()
    
    def _attach_screenshot(self, issue_key: str, screenshot_path: str):
        """
        Attach screenshot to JIRA issue.
        
        Args:
            issue_key (str): JIRA issue key
            screenshot_path (str): Path to screenshot file
        """
        try:
            with open(screenshot_path, 'rb') as f:
                self.jira.add_attachment(
                    issue=issue_key,
                    attachment=f,
                    filename=os.path.basename(screenshot_path)
                )
            logger.info(f"Screenshot attached to {issue_key}: {screenshot_path}")
            
        except Exception as e:
            logger.error(f"Error attaching screenshot to {issue_key}: {str(e)}")
    
    def update_defect(self, issue_key: str, status: str = None, comment: str = None,
                     assignee: str = None) -> bool:
        """
        Update an existing JIRA defect.
        
        Args:
            issue_key (str): JIRA issue key
            status (str, optional): New status for the issue
            comment (str, optional): Comment to add
            assignee (str, optional): New assignee
            
        Returns:
            bool: True if update successful, False otherwise
        """
        if not self.jira:
            logger.warning("JIRA not connected. Cannot update defect.")
            return False
        
        try:
            issue = self.jira.issue(issue_key)
            
            # Add comment if provided
            if comment:
                self.jira.add_comment(issue, comment)
                logger.info(f"Comment added to {issue_key}")
            
            # Update assignee if provided
            if assignee:
                issue.update(assignee={'name': assignee})
                logger.info(f"Assignee updated for {issue_key}: {assignee}")
            
            # Update status if provided
            if status:
                transitions = self.jira.transitions(issue)
                transition_id = None
                
                for transition in transitions:
                    if transition['name'].lower() == status.lower():
                        transition_id = transition['id']
                        break
                
                if transition_id:
                    self.jira.transition_issue(issue, transition_id)
                    logger.info(f"Status updated for {issue_key}: {status}")
                else:
                    logger.warning(f"Transition '{status}' not found for {issue_key}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error updating JIRA defect {issue_key}: {str(e)}")
            return False
    
    def search_defects(self, test_name: str = None, status: str = None,
                      created_date: str = None) -> List[Dict[str, Any]]:
        """
        Search for defects based on criteria.
        
        Args:
            test_name (str, optional): Filter by test name
            status (str, optional): Filter by status
            created_date (str, optional): Filter by creation date (YYYY-MM-DD)
            
        Returns:
            List[Dict[str, Any]]: List of matching defects
        """
        if not self.jira:
            logger.warning("JIRA not connected. Cannot search defects.")
            return []
        
        try:
            # Build JQL query
            jql_parts = [f"project = {self.config['project_key']}"]
            
            if test_name:
                jql_parts.append(f'summary ~ "{test_name}"')
            
            if status:
                jql_parts.append(f'status = "{status}"')
            
            if created_date:
                jql_parts.append(f'created >= "{created_date}"')
            
            # Add automation label filter
            jql_parts.append('labels in (automation)')
            
            jql_query = ' AND '.join(jql_parts)
            
            # Execute search
            issues = self.jira.search_issues(jql_query, maxResults=100)
            
            # Format results
            defects = []
            for issue in issues:
                defect = {
                    'key': issue.key,
                    'summary': issue.fields.summary,
                    'status': issue.fields.status.name,
                    'priority': issue.fields.priority.name,
                    'created': issue.fields.created,
                    'assignee': issue.fields.assignee.displayName if issue.fields.assignee else None,
                    'url': f"{self.config['server']}/browse/{issue.key}"
                }
                defects.append(defect)
            
            logger.info(f"Found {len(defects)} matching defects")
            return defects
            
        except Exception as e:
            logger.error(f"Error searching JIRA defects: {str(e)}")
            return []
    
    def get_defect_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about automation-related defects.
        
        Returns:
            Dict[str, Any]: Defect statistics
        """
        if not self.jira:
            logger.warning("JIRA not connected. Cannot get statistics.")
            return {}
        
        try:
            # Search for all automation defects
            jql_query = f"project = {self.config['project_key']} AND labels in (automation)"
            issues = self.jira.search_issues(jql_query, maxResults=1000)
            
            # Calculate statistics
            total_defects = len(issues)
            status_counts = {}
            priority_counts = {}
            
            for issue in issues:
                # Count by status
                status = issue.fields.status.name
                status_counts[status] = status_counts.get(status, 0) + 1
                
                # Count by priority
                priority = issue.fields.priority.name
                priority_counts[priority] = priority_counts.get(priority, 0) + 1
            
            statistics = {
                'total_defects': total_defects,
                'status_breakdown': status_counts,
                'priority_breakdown': priority_counts,
                'project': self.config['project_key'],
                'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
            logger.info(f"Retrieved defect statistics: {total_defects} total defects")
            return statistics
            
        except Exception as e:
            logger.error(f"Error getting defect statistics: {str(e)}")
            return {}
    
    def close_defect(self, issue_key: str, resolution: str = "Fixed",
                    comment: str = None) -> bool:
        """
        Close a defect with specified resolution.
        
        Args:
            issue_key (str): JIRA issue key
            resolution (str): Resolution reason
            comment (str, optional): Closing comment
            
        Returns:
            bool: True if closed successfully, False otherwise
        """
        if not self.jira:
            logger.warning("JIRA not connected. Cannot close defect.")
            return False
        
        try:
            issue = self.jira.issue(issue_key)
            
            # Add closing comment
            closing_comment = comment or f"Defect resolved: {resolution}. Verified by automation testing."
            self.jira.add_comment(issue, closing_comment)
            
            # Find close/resolve transition
            transitions = self.jira.transitions(issue)
            close_transition = None
            
            for transition in transitions:
                if transition['name'].lower() in ['close', 'resolve', 'done']:
                    close_transition = transition['id']
                    break
            
            if close_transition:
                # Close the issue with resolution
                self.jira.transition_issue(
                    issue, 
                    close_transition,
                    resolution={'name': resolution}
                )
                logger.info(f"Defect {issue_key} closed with resolution: {resolution}")
                return True
            else:
                logger.warning(f"No close transition found for {issue_key}")
                return False
            
        except Exception as e:
            logger.error(f"Error closing defect {issue_key}: {str(e)}")
            return False
    
    def is_connected(self) -> bool:
        """
        Check if JIRA connection is active.
        
        Returns:
            bool: True if connected, False otherwise
        """
        return self.jira is not None
    
    def get_project_info(self) -> Dict[str, Any]:
        """
        Get information about the configured JIRA project.
        
        Returns:
            Dict[str, Any]: Project information
        """
        if not self.jira:
            return {}
        
        try:
            project = self.jira.project(self.config['project_key'])
            return {
                'key': project.key,
                'name': project.name,
                'description': project.description,
                'lead': project.lead.displayName if project.lead else None,
                'url': f"{self.config['server']}/browse/{project.key}"
            }
        except Exception as e:
            logger.error(f"Error getting project info: {str(e)}")
            return {}