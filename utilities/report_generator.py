"""
Custom PDF Report Generator

This module creates comprehensive test reports in PDF format similar to professional audit reports.
"""

import os
import json
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, mm
from reportlab.lib.colors import HexColor, black, white, red, green, orange
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.platypus import Image as ReportLabImage
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
import logging
from io import BytesIO
import base64

logger = logging.getLogger(__name__)


class TestReportGenerator:
    """
    A comprehensive test report generator that creates professional PDF reports.
    """
    
    def __init__(self, report_title: str = "Test Automation Report"):
        """
        Initialize the report generator.
        
        Args:
            report_title (str): Title of the report
        """
        self.report_title = report_title
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
        self.report_data = {
            'summary': {},
            'test_results': [],
            'defects': [],
            'execution_details': {},
            'environment_info': {}
        }
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles for the report."""
        
        # Title style
        self.styles.add(ParagraphStyle(
            name='ReportTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=HexColor('#1f4e79')
        ))
        
        # Subtitle style
        self.styles.add(ParagraphStyle(
            name='ReportSubtitle',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceAfter=20,
            alignment=TA_CENTER,
            textColor=HexColor('#2f5597')
        ))
        
        # Section header
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceBefore=20,
            spaceAfter=12,
            textColor=HexColor('#1f4e79'),
            borderWidth=1,
            borderColor=HexColor('#1f4e79'),
            borderPadding=5
        ))
        
        # Summary text
        self.styles.add(ParagraphStyle(
            name='SummaryText',
            parent=self.styles['Normal'],
            fontSize=11,
            spaceAfter=12,
            alignment=TA_JUSTIFY
        ))
        
        # Footer style
        self.styles.add(ParagraphStyle(
            name='Footer',
            parent=self.styles['Normal'],
            fontSize=9,
            alignment=TA_CENTER,
            textColor=HexColor('#666666')
        ))
    
    def add_test_summary(self, total_tests: int, passed: int, failed: int, skipped: int, 
                        execution_time: float, start_time: str, end_time: str):
        """
        Add test execution summary data.
        
        Args:
            total_tests (int): Total number of tests executed
            passed (int): Number of passed tests
            failed (int): Number of failed tests
            skipped (int): Number of skipped tests
            execution_time (float): Total execution time in seconds
            start_time (str): Test execution start time
            end_time (str): Test execution end time
        """
        self.report_data['summary'] = {
            'total_tests': total_tests,
            'passed': passed,
            'failed': failed,
            'skipped': skipped,
            'pass_rate': round((passed / total_tests) * 100, 2) if total_tests > 0 else 0,
            'execution_time': execution_time,
            'start_time': start_time,
            'end_time': end_time
        }
    
    def add_test_result(self, test_name: str, status: str, duration: float, 
                       error_message: str = None, screenshot_path: str = None):
        """
        Add individual test result.
        
        Args:
            test_name (str): Name of the test
            status (str): Test status (PASSED/FAILED/SKIPPED)
            duration (float): Test execution time
            error_message (str, optional): Error message if test failed
            screenshot_path (str, optional): Path to screenshot if available
        """
        self.report_data['test_results'].append({
            'test_name': test_name,
            'status': status,
            'duration': duration,
            'error_message': error_message,
            'screenshot_path': screenshot_path
        })
    
    def add_defect(self, defect_id: str, title: str, priority: str, status: str, 
                  assignee: str, test_case: str):
        """
        Add defect information.
        
        Args:
            defect_id (str): JIRA defect ID
            title (str): Defect title
            priority (str): Defect priority
            status (str): Defect status
            assignee (str): Assignee name
            test_case (str): Related test case
        """
        self.report_data['defects'].append({
            'defect_id': defect_id,
            'title': title,
            'priority': priority,
            'status': status,
            'assignee': assignee,
            'test_case': test_case
        })
    
    def add_execution_details(self, browser: str, environment: str, build_version: str,
                            tester: str, platform: str):
        """
        Add execution environment details.
        
        Args:
            browser (str): Browser used for testing
            environment (str): Test environment
            build_version (str): Application build version
            tester (str): Name of the tester
            platform (str): Testing platform
        """
        self.report_data['execution_details'] = {
            'browser': browser,
            'environment': environment,
            'build_version': build_version,
            'tester': tester,
            'platform': platform
        }
    
    def _create_summary_chart(self) -> str:
        """
        Create a pie chart for test results summary.
        
        Returns:
            str: Path to the generated chart image
        """
        try:
            summary = self.report_data['summary']
            
            # Data for pie chart
            labels = []
            sizes = []
            colors = []
            
            if summary['passed'] > 0:
                labels.append(f"Passed ({summary['passed']})")
                sizes.append(summary['passed'])
                colors.append('#28a745')
            
            if summary['failed'] > 0:
                labels.append(f"Failed ({summary['failed']})")
                sizes.append(summary['failed'])
                colors.append('#dc3545')
            
            if summary['skipped'] > 0:
                labels.append(f"Skipped ({summary['skipped']})")
                sizes.append(summary['skipped'])
                colors.append('#ffc107')
            
            # Create pie chart
            plt.figure(figsize=(8, 6))
            plt.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
            plt.title('Test Execution Summary', fontsize=14, fontweight='bold')
            plt.axis('equal')
            
            # Save chart
            chart_path = 'reports/summary_chart.png'
            os.makedirs('reports', exist_ok=True)
            plt.savefig(chart_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            return chart_path
            
        except Exception as e:
            logger.error(f"Error creating summary chart: {str(e)}")
            return None
    
    def _create_report_header(self, story):
        """Create the report header section."""
        
        # Report title
        title = Paragraph(self.report_title, self.styles['ReportTitle'])
        story.append(title)
        story.append(Spacer(1, 12))
        
        # Report subtitle
        subtitle = Paragraph("Comprehensive Test Automation Report", self.styles['ReportSubtitle'])
        story.append(subtitle)
        story.append(Spacer(1, 20))
        
        # Report information table
        report_info = [
            ['Report Generated:', datetime.now().strftime("%B %d, %Y at %I:%M %p")],
            ['Test Environment:', self.report_data['execution_details'].get('environment', 'N/A')],
            ['Browser/Platform:', self.report_data['execution_details'].get('browser', 'N/A')],
            ['Build Version:', self.report_data['execution_details'].get('build_version', 'N/A')],
            ['Executed By:', self.report_data['execution_details'].get('tester', 'Automation Framework')]
        ]
        
        info_table = Table(report_info, colWidths=[2*inch, 4*inch])
        info_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), HexColor('#f8f9fa')),
            ('TEXTCOLOR', (0, 0), (-1, -1), black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, HexColor('#dee2e6')),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ]))
        
        story.append(info_table)
        story.append(Spacer(1, 30))
    
    def _create_executive_summary(self, story):
        """Create the executive summary section."""
        
        # Section header
        header = Paragraph("Executive Summary", self.styles['SectionHeader'])
        story.append(header)
        
        summary = self.report_data['summary']
        
        # Summary text
        summary_text = f"""
        This report presents the results of automated testing executed on {summary.get('start_time', 'N/A')}. 
        A total of {summary.get('total_tests', 0)} test cases were executed with a pass rate of {summary.get('pass_rate', 0)}%. 
        The testing covered critical functionality across web applications, mobile platforms, and SAP systems.
        
        Key findings include {summary.get('passed', 0)} successful test cases, {summary.get('failed', 0)} failures requiring attention, 
        and {summary.get('skipped', 0)} skipped tests. Total execution time was {summary.get('execution_time', 0):.2f} seconds.
        """
        
        story.append(Paragraph(summary_text, self.styles['SummaryText']))
        story.append(Spacer(1, 20))
        
        # Summary statistics table
        stats_data = [
            ['Metric', 'Value', 'Status'],
            ['Total Tests', str(summary.get('total_tests', 0)), '✓'],
            ['Passed Tests', str(summary.get('passed', 0)), '✓'],
            ['Failed Tests', str(summary.get('failed', 0)), '⚠' if summary.get('failed', 0) > 0 else '✓'],
            ['Pass Rate', f"{summary.get('pass_rate', 0)}%", '✓' if summary.get('pass_rate', 0) >= 90 else '⚠'],
            ['Execution Time', f"{summary.get('execution_time', 0):.2f} seconds", '✓']
        ]
        
        stats_table = Table(stats_data, colWidths=[2*inch, 2*inch, 1*inch])
        stats_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), HexColor('#1f4e79')),
            ('TEXTCOLOR', (0, 0), (-1, 0), white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, HexColor('#dee2e6')),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [HexColor('#f8f9fa'), white]),
        ]))
        
        story.append(stats_table)
        story.append(Spacer(1, 20))
        
        # Add summary chart
        chart_path = self._create_summary_chart()
        if chart_path and os.path.exists(chart_path):
            story.append(ReportLabImage(chart_path, width=4*inch, height=3*inch))
            story.append(Spacer(1, 20))
    
    def _create_detailed_results(self, story):
        """Create the detailed test results section."""
        
        # Section header
        header = Paragraph("Detailed Test Results", self.styles['SectionHeader'])
        story.append(header)
        
        if not self.report_data['test_results']:
            story.append(Paragraph("No test results available.", self.styles['SummaryText']))
            return
        
        # Test results table
        results_data = [['Test Case', 'Status', 'Duration (s)', 'Error Details']]
        
        for result in self.report_data['test_results']:
            status_symbol = '✓' if result['status'] == 'PASSED' else '✗' if result['status'] == 'FAILED' else '⊝'
            error_msg = result.get('error_message', '')[:50] + '...' if result.get('error_message') and len(result.get('error_message', '')) > 50 else result.get('error_message', 'N/A')
            
            results_data.append([
                result['test_name'],
                f"{status_symbol} {result['status']}",
                f"{result['duration']:.2f}",
                error_msg
            ])
        
        results_table = Table(results_data, colWidths=[3*inch, 1.5*inch, 1*inch, 2.5*inch])
        results_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), HexColor('#1f4e79')),
            ('TEXTCOLOR', (0, 0), (-1, 0), white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, HexColor('#dee2e6')),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [HexColor('#f8f9fa'), white]),
            ('WORDWRAP', (0, 0), (-1, -1), True),
        ]))
        
        story.append(results_table)
        story.append(Spacer(1, 20))
    
    def _create_defects_section(self, story):
        """Create the defects section."""
        
        # Section header
        header = Paragraph("Identified Defects", self.styles['SectionHeader'])
        story.append(header)
        
        if not self.report_data['defects']:
            story.append(Paragraph("No defects identified during testing.", self.styles['SummaryText']))
            return
        
        # Defects table
        defects_data = [['Defect ID', 'Title', 'Priority', 'Status', 'Assignee', 'Test Case']]
        
        for defect in self.report_data['defects']:
            defects_data.append([
                defect['defect_id'],
                defect['title'][:40] + '...' if len(defect['title']) > 40 else defect['title'],
                defect['priority'],
                defect['status'],
                defect['assignee'],
                defect['test_case']
            ])
        
        defects_table = Table(defects_data, colWidths=[1*inch, 2.5*inch, 0.8*inch, 0.8*inch, 1*inch, 1.9*inch])
        defects_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), HexColor('#dc3545')),
            ('TEXTCOLOR', (0, 0), (-1, 0), white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, HexColor('#dee2e6')),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [HexColor('#f8f9fa'), white]),
            ('WORDWRAP', (0, 0), (-1, -1), True),
        ]))
        
        story.append(defects_table)
        story.append(Spacer(1, 20))
    
    def _create_recommendations(self, story):
        """Create the recommendations section."""
        
        # Section header
        header = Paragraph("Recommendations", self.styles['SectionHeader'])
        story.append(header)
        
        summary = self.report_data['summary']
        recommendations = []
        
        # Generate recommendations based on results
        if summary.get('pass_rate', 0) < 80:
            recommendations.append("• Critical: Pass rate is below 80%. Immediate attention required for failed test cases.")
        
        if summary.get('failed', 0) > 0:
            recommendations.append(f"• Address {summary.get('failed', 0)} failed test case(s) before next release.")
        
        if len(self.report_data['defects']) > 0:
            recommendations.append(f"• Review and prioritize {len(self.report_data['defects'])} identified defects.")
        
        if summary.get('execution_time', 0) > 3600:  # More than 1 hour
            recommendations.append("• Consider optimizing test execution time through parallel execution.")
        
        recommendations.append("• Schedule regular test suite maintenance and updates.")
        recommendations.append("• Continue automated testing as part of CI/CD pipeline.")
        
        for rec in recommendations:
            story.append(Paragraph(rec, self.styles['SummaryText']))
        
        story.append(Spacer(1, 20))
    
    def generate_report(self, output_path: str = None) -> str:
        """
        Generate the complete PDF report.
        
        Args:
            output_path (str, optional): Path for the output PDF file
            
        Returns:
            str: Path to the generated PDF file
        """
        try:
            if not output_path:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                output_path = f"reports/test_report_{timestamp}.pdf"
            
            # Ensure reports directory exists
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            # Create PDF document
            doc = SimpleDocTemplate(output_path, pagesize=A4,
                                  rightMargin=72, leftMargin=72,
                                  topMargin=72, bottomMargin=72)
            
            # Build the story
            story = []
            
            # Add report sections
            self._create_report_header(story)
            self._create_executive_summary(story)
            story.append(PageBreak())
            self._create_detailed_results(story)
            story.append(PageBreak())
            self._create_defects_section(story)
            self._create_recommendations(story)
            
            # Add footer
            footer_text = f"Generated by Test Automation Framework | {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            story.append(Spacer(1, 30))
            story.append(Paragraph(footer_text, self.styles['Footer']))
            
            # Build PDF
            doc.build(story)
            
            logger.info(f"Test report generated successfully: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Error generating test report: {str(e)}")
            raise


# Example usage and test data
if __name__ == "__main__":
    # Create sample report
    report_gen = TestReportGenerator("Sample Automation Test Report")
    
    # Add sample data
    report_gen.add_test_summary(
        total_tests=25,
        passed=22,
        failed=2,
        skipped=1,
        execution_time=450.5,
        start_time="2024-01-15 10:30:00",
        end_time="2024-01-15 10:37:30"
    )
    
    report_gen.add_execution_details(
        browser="Chrome",
        environment="Staging",
        build_version="v2.1.0",
        tester="Automation Framework",
        platform="Windows 11"
    )
    
    # Add sample test results
    test_results = [
        ("Login with valid credentials", "PASSED", 2.5),
        ("Search functionality", "PASSED", 3.2),
        ("User profile update", "FAILED", 8.1, "Element not found: #save-button"),
        ("Data export feature", "PASSED", 15.3),
        ("Payment processing", "FAILED", 12.7, "Connection timeout after 30 seconds")
    ]
    
    for result in test_results:
        report_gen.add_test_result(result[0], result[1], result[2], 
                                 result[3] if len(result) > 3 else None)
    
    # Add sample defects
    report_gen.add_defect("BUG-123", "Save button not clickable in user profile", 
                         "High", "Open", "John Doe", "User profile update")
    report_gen.add_defect("BUG-124", "Payment timeout needs optimization", 
                         "Medium", "In Progress", "Jane Smith", "Payment processing")
    
    # Generate report
    report_path = report_gen.generate_report("reports/sample_test_report.pdf")
    print(f"Sample report generated: {report_path}")