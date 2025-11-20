"""
Base Test Class Module

This module provides base classes for all test implementations.
"""

import pytest
import allure
from selenium import webdriver
from appium import webdriver as appium_webdriver
from typing import Dict, Any, Optional
import os
from datetime import datetime
import logging

from framework.web_driver_factory import BrowserManager
from framework.device_manager import DeviceManager
from utilities.data_reader import TestDataManager
from utilities.jira_integration import JiraIntegration
from utilities.logger import TestLogger


class BaseTest:
    """
    Base class for all test implementations.
    """
    
    def __init__(self):
        """Initialize base test."""
        self.browser_manager = BrowserManager()
        self.device_manager = DeviceManager()
        self.data_manager = TestDataManager()
        self.jira = JiraIntegration()
        self.driver = None
        self.test_logger = None
        self.test_start_time = None
        self.test_data = {}
        
    def setup_method(self, method):
        """Setup method called before each test method."""
        test_name = method.__name__
        self.test_logger = TestLogger(test_name)
        self.test_start_time = datetime.now()
        
        self.test_logger.info(f"Starting test: {test_name}")
        
        # Set Allure test information
        allure.dynamic.test_case(test_name)
        allure.dynamic.description(f"Automated test: {test_name}")
    
    def teardown_method(self, method):
        """Teardown method called after each test method."""
        test_name = method.__name__
        test_duration = (datetime.now() - self.test_start_time).total_seconds()
        
        self.test_logger.info(f"Test completed: {test_name} - Duration: {test_duration:.2f}s")
        
        # Take screenshot if driver exists
        if self.driver:
            try:
                self._take_screenshot(f"teardown_{test_name}")
            except Exception as e:
                self.test_logger.warning(f"Could not take teardown screenshot: {str(e)}")
        
        # Close all browser instances
        if hasattr(self, 'browser_manager'):
            self.browser_manager.close_all_browsers()
        
        # Close all mobile drivers
        if hasattr(self, 'device_manager'):
            self.device_manager.close_all_drivers()
    
    def _take_screenshot(self, name: str = None) -> str:
        """
        Take a screenshot and attach to Allure report.
        
        Args:
            name (str, optional): Screenshot name
            
        Returns:
            str: Path to screenshot file
        """
        try:
            if not name:
                name = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            screenshot_path = None
            
            if isinstance(self.driver, webdriver.Remote):
                screenshot_path = self.browser_manager.take_screenshot(self.driver, f"{name}.png")
            elif isinstance(self.driver, appium_webdriver.Remote):
                screenshot_path = self.device_manager.take_screenshot(self.driver, f"{name}.png")
            
            if screenshot_path and os.path.exists(screenshot_path):
                # Attach to Allure report
                with open(screenshot_path, "rb") as image_file:
                    allure.attach(
                        image_file.read(),
                        name=name,
                        attachment_type=allure.attachment_type.PNG
                    )
                
                self.test_logger.info(f"Screenshot taken: {screenshot_path}")
                return screenshot_path
            
        except Exception as e:
            self.test_logger.error(f"Error taking screenshot: {str(e)}")
            return None
    
    def _handle_test_failure(self, test_name: str, error_message: str):
        """
        Handle test failure by taking screenshot and creating JIRA defect.
        
        Args:
            test_name (str): Name of the failed test
            error_message (str): Error message
        """
        try:
            # Take failure screenshot
            screenshot_path = self._take_screenshot(f"failure_{test_name}")
            
            # Get test execution details
            test_details = {
                'browser': getattr(self, 'browser', 'Unknown'),
                'environment': getattr(self, 'environment', 'Unknown'),
                'build_version': getattr(self, 'build_version', 'Unknown'),
                'platform': getattr(self, 'platform', 'Unknown'),
                'test_suite': self.__class__.__name__,
                'duration': (datetime.now() - self.test_start_time).total_seconds(),
                'test_data': str(self.test_data)
            }
            
            # Create JIRA defect
            if self.jira.is_connected():
                defect_key = self.jira.create_defect(
                    test_name=test_name,
                    error_message=error_message,
                    test_details=test_details,
                    screenshot_path=screenshot_path
                )
                
                if defect_key:
                    self.test_logger.info(f"JIRA defect created: {defect_key}")
                    
                    # Attach defect link to Allure
                    allure.dynamic.link(
                        url=f"{self.jira.config['server']}/browse/{defect_key}",
                        name=f"JIRA: {defect_key}"
                    )
        
        except Exception as e:
            self.test_logger.error(f"Error handling test failure: {str(e)}")


class WebTest(BaseTest):
    """
    Base class for web application tests.
    """
    
    def start_browser(self, browser: str = "chrome", execution: str = "local", 
                     config_name: str = None) -> webdriver.Remote:
        """
        Start a browser for web testing.
        
        Args:
            browser (str): Browser name
            execution (str): Execution type (local/browserstack)
            config_name (str): BrowserStack configuration name
            
        Returns:
            webdriver.Remote: WebDriver instance
        """
        self.driver = self.browser_manager.start_browser(browser, execution, config_name)
        self.browser = browser
        self.execution = execution
        
        # Add browser info to Allure
        allure.dynamic.parameter("Browser", browser)
        allure.dynamic.parameter("Execution", execution)
        
        self.test_logger.info(f"Browser started: {browser} ({execution})")
        return self.driver
    
    def navigate_to(self, url: str):
        """
        Navigate to a URL.
        
        Args:
            url (str): URL to navigate to
        """
        self.test_logger.step(f"Navigate to: {url}")
        self.driver.get(url)
        
        # Add URL to Allure
        allure.dynamic.parameter("URL", url)


class MobileTest(BaseTest):
    """
    Base class for mobile application tests.
    """
    
    def start_mobile_driver(self, platform: str, device_config_name: str = None) -> appium_webdriver.Remote:
        """
        Start a mobile driver for mobile testing.
        
        Args:
            platform (str): Mobile platform (android/ios)
            device_config_name (str): Device configuration name
            
        Returns:
            appium_webdriver.Remote: Appium WebDriver instance
        """
        self.driver = self.device_manager.get_driver(platform, device_config_name)
        self.platform = platform
        self.device_config = device_config_name
        
        # Add platform info to Allure
        allure.dynamic.parameter("Platform", platform)
        allure.dynamic.parameter("Device Config", device_config_name)
        
        self.test_logger.info(f"Mobile driver started: {platform}")
        return self.driver


class SAPTest(BaseTest):
    """
    Base class for SAP application tests.
    """
    
    def __init__(self):
        """Initialize SAP test."""
        super().__init__()
        self.sap_session = None
    
    def connect_to_sap(self, system: str, client: str, user: str, password: str):
        """
        Connect to SAP system.
        
        Args:
            system (str): SAP system
            client (str): SAP client
            user (str): SAP username
            password (str): SAP password
        """
        self.test_logger.step(f"Connect to SAP system: {system}")
        
        # Add SAP connection info to Allure
        allure.dynamic.parameter("SAP System", system)
        allure.dynamic.parameter("SAP Client", client)
        allure.dynamic.parameter("SAP User", user)
        
        # SAP connection implementation would go here
        # This is a placeholder for SAP-specific connection logic
        self.test_logger.info(f"Connected to SAP: {system}")
    
    def execute_transaction(self, transaction_code: str):
        """
        Execute SAP transaction.
        
        Args:
            transaction_code (str): SAP transaction code
        """
        self.test_logger.step(f"Execute SAP transaction: {transaction_code}")
        
        # SAP transaction execution implementation would go here
        self.test_logger.info(f"Executed transaction: {transaction_code}")


# Pytest fixtures
@pytest.fixture(scope="session")
def test_config():
    """Test configuration fixture."""
    config = {
        'browser': pytest.config.getoption("--browser", default="chrome"),
        'execution': pytest.config.getoption("--execution", default="local"),
        'environment': pytest.config.getoption("--environment", default="development"),
        'platform': pytest.config.getoption("--platform", default="web")
    }
    return config


@pytest.fixture(scope="function")
def web_driver(test_config):
    """Web driver fixture."""
    browser_manager = BrowserManager()
    driver = browser_manager.start_browser(
        test_config['browser'],
        test_config['execution']
    )
    yield driver
    browser_manager.close_all_browsers()


@pytest.fixture(scope="function")
def mobile_driver(test_config):
    """Mobile driver fixture."""
    if test_config['platform'] not in ['android', 'ios']:
        pytest.skip("Mobile driver not required for this test")
    
    device_manager = DeviceManager()
    driver = device_manager.get_driver(test_config['platform'])
    yield driver
    device_manager.close_all_drivers()


# Pytest hooks
def pytest_addoption(parser):
    """Add custom command line options."""
    parser.addoption(
        "--browser",
        action="store",
        default="chrome",
        help="Browser to run tests on: chrome, firefox, edge, safari"
    )
    parser.addoption(
        "--execution",
        action="store",
        default="local",
        help="Execution type: local or browserstack"
    )
    parser.addoption(
        "--environment",
        action="store",
        default="development",
        help="Test environment: development, staging, production"
    )
    parser.addoption(
        "--platform",
        action="store",
        default="web",
        help="Platform: web, android, ios"
    )


def pytest_configure(config):
    """Configure pytest."""
    # Set up Allure environment info
    allure_env_path = os.path.join("reports", "allure-results", "environment.properties")
    os.makedirs(os.path.dirname(allure_env_path), exist_ok=True)
    
    with open(allure_env_path, "w") as f:
        f.write(f"Browser={config.getoption('--browser')}\n")
        f.write(f"Execution={config.getoption('--execution')}\n")
        f.write(f"Environment={config.getoption('--environment')}\n")
        f.write(f"Platform={config.getoption('--platform')}\n")
        f.write(f"Test.Run.Date={datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Hook to capture test results for reporting."""
    outcome = yield
    report = outcome.get_result()
    
    if report.when == "call":
        # Attach logs to Allure report
        if hasattr(item.instance, 'test_logger'):
            test_logs = item.instance.test_logger.get_test_logs()
            log_content = '\n'.join(test_logs)
            
            allure.attach(
                log_content,
                name="Test Logs",
                attachment_type=allure.attachment_type.TEXT
            )
        
        # Handle test failure
        if report.failed and hasattr(item.instance, '_handle_test_failure'):
            item.instance._handle_test_failure(
                test_name=item.name,
                error_message=str(report.longrepr)
            )