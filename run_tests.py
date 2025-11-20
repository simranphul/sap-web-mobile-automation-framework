"""
Test Runner Script

This script provides a convenient way to run tests with various configurations.
"""

import argparse
import subprocess
import sys
import os
from datetime import datetime
from utilities.report_generator import TestReportGenerator
from utilities.logger import setup_logging


def run_tests(args):
    """
    Run tests with specified parameters.
    
    Args:
        args: Parsed command line arguments
    """
    # Setup logging
    setup_logging(args.log_level)
    
    # Build pytest command
    pytest_cmd = [
        "python", "-m", "pytest",
        args.test_path,
        f"--browser={args.browser}",
        f"--execution={args.execution}",
        f"--environment={args.environment}",
        f"--platform={args.platform}",
        "-v"
    ]
    
    # Add markers if specified
    if args.marker:
        pytest_cmd.extend(["-m", args.marker])
    
    # Add parallel execution if specified
    if args.parallel > 1:
        pytest_cmd.extend(["-n", str(args.parallel)])
    
    # Add additional pytest arguments
    if args.pytest_args:
        pytest_cmd.extend(args.pytest_args.split())
    
    print(f"Running command: {' '.join(pytest_cmd)}")
    
    # Run tests
    try:
        result = subprocess.run(pytest_cmd, capture_output=True, text=True)
        
        print("STDOUT:")
        print(result.stdout)
        
        if result.stderr:
            print("STDERR:")
            print(result.stderr)
        
        return result.returncode
        
    except Exception as e:
        print(f"Error running tests: {str(e)}")
        return 1


def generate_reports():
    """Generate custom PDF report after test execution."""
    try:
        # This is a sample report generation
        # In real implementation, you would parse pytest results
        report_gen = TestReportGenerator("Automation Test Execution Report")
        
        # Add sample data (replace with actual test results parsing)
        report_gen.add_test_summary(
            total_tests=10,
            passed=8,
            failed=1,
            skipped=1,
            execution_time=120.5,
            start_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            end_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
        
        report_gen.add_execution_details(
            browser="Chrome",
            environment="Development",
            build_version="v1.0.0",
            tester="Automation Framework",
            platform="Web"
        )
        
        # Generate report
        report_path = report_gen.generate_report()
        print(f"Custom PDF report generated: {report_path}")
        
    except Exception as e:
        print(f"Error generating custom report: {str(e)}")


def generate_allure_report():
    """Generate Allure report."""
    try:
        print("Generating Allure report...")
        subprocess.run([
            "allure", "generate", "reports/allure-results",
            "--clean", "-o", "reports/allure-report"
        ], check=True)
        
        print("Allure report generated in: reports/allure-report")
        print("To view report, run: allure open reports/allure-report")
        
    except subprocess.CalledProcessError:
        print("Error generating Allure report. Make sure Allure is installed.")
    except FileNotFoundError:
        print("Allure command not found. Please install Allure CLI.")


def main():
    """Main function to handle command line arguments and execute tests."""
    parser = argparse.ArgumentParser(description="Test Automation Framework Runner")
    
    # Test execution arguments
    parser.add_argument(
        "--test-path",
        default="tests/",
        help="Path to test files or directory (default: tests/)"
    )
    
    parser.add_argument(
        "--browser",
        default="chrome",
        choices=["chrome", "firefox", "edge", "safari"],
        help="Browser to run tests on (default: chrome)"
    )
    
    parser.add_argument(
        "--execution",
        default="local",
        choices=["local", "browserstack"],
        help="Execution type (default: local)"
    )
    
    parser.add_argument(
        "--environment",
        default="development",
        choices=["development", "staging", "production"],
        help="Test environment (default: development)"
    )
    
    parser.add_argument(
        "--platform",
        default="web",
        choices=["web", "android", "ios"],
        help="Platform to test (default: web)"
    )
    
    parser.add_argument(
        "--marker",
        help="Pytest marker to filter tests (e.g., smoke, regression)"
    )
    
    parser.add_argument(
        "--parallel",
        type=int,
        default=1,
        help="Number of parallel processes (default: 1)"
    )
    
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging level (default: INFO)"
    )
    
    parser.add_argument(
        "--generate-reports",
        action="store_true",
        help="Generate custom PDF report after test execution"
    )
    
    parser.add_argument(
        "--allure-report",
        action="store_true",
        help="Generate Allure report after test execution"
    )
    
    parser.add_argument(
        "--pytest-args",
        help="Additional pytest arguments (quoted string)"
    )
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("Test Automation Framework")
    print("=" * 60)
    print(f"Test Path: {args.test_path}")
    print(f"Browser: {args.browser}")
    print(f"Execution: {args.execution}")
    print(f"Environment: {args.environment}")
    print(f"Platform: {args.platform}")
    print(f"Log Level: {args.log_level}")
    if args.marker:
        print(f"Marker: {args.marker}")
    print("=" * 60)
    
    # Run tests
    exit_code = run_tests(args)
    
    # Generate reports if requested
    if args.generate_reports:
        generate_reports()
    
    if args.allure_report:
        generate_allure_report()
    
    print("=" * 60)
    print(f"Test execution completed with exit code: {exit_code}")
    print("=" * 60)
    
    sys.exit(exit_code)


if __name__ == "__main__":
    main()