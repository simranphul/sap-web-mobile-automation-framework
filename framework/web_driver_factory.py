"""
WebDriver Factory Module

This module provides a factory for creating WebDriver instances for different browsers
and execution environments including local and BrowserStack execution.
"""

import json
import os
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.safari.options import Options as SafariOptions
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.edge.service import Service as EdgeService
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.firefox import GeckoDriverManager
from webdriver_manager.microsoft import EdgeChromiumDriverManager
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class WebDriverFactory:
    """
    Factory class for creating WebDriver instances with various configurations.
    """
    
    def __init__(self, config_path: str = "configs"):
        """
        Initialize the WebDriver factory.
        
        Args:
            config_path (str): Path to configuration files directory
        """
        self.config_path = config_path
        self.browser_config = self._load_browser_config()
        self.browserstack_config = self._load_browserstack_config()
    
    def _load_browser_config(self) -> Dict[str, Any]:
        """Load browser configuration from JSON file."""
        try:
            config_file = os.path.join(self.config_path, "browsers.json")
            with open(config_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading browser config: {str(e)}")
            return {}
    
    def _load_browserstack_config(self) -> Dict[str, Any]:
        """Load BrowserStack configuration from JSON file."""
        try:
            config_file = os.path.join(self.config_path, "browserstack.json")
            with open(config_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading BrowserStack config: {str(e)}")
            return {}
    
    def _get_chrome_options(self, config: Dict[str, Any]) -> ChromeOptions:
        """
        Create Chrome options from configuration.
        
        Args:
            config (Dict[str, Any]): Chrome configuration
            
        Returns:
            ChromeOptions: Configured Chrome options
        """
        options = ChromeOptions()
        
        # Set headless mode
        if config.get('headless', False):
            options.add_argument('--headless')
        
        # Add custom options
        for option in config.get('options', []):
            options.add_argument(option)
        
        # Set preferences
        prefs = config.get('prefs', {})
        if prefs:
            options.add_experimental_option('prefs', prefs)
        
        # Disable logging
        options.add_experimental_option('excludeSwitches', ['enable-logging'])
        options.add_experimental_option('useAutomationExtension', False)
        options.add_argument('--disable-blink-features=AutomationControlled')
        
        return options
    
    def _get_firefox_options(self, config: Dict[str, Any]) -> FirefoxOptions:
        """
        Create Firefox options from configuration.
        
        Args:
            config (Dict[str, Any]): Firefox configuration
            
        Returns:
            FirefoxOptions: Configured Firefox options
        """
        options = FirefoxOptions()
        
        # Set headless mode
        if config.get('headless', False):
            options.add_argument('--headless')
        
        # Add custom options
        for option in config.get('options', []):
            options.add_argument(option)
        
        # Set preferences
        prefs = config.get('prefs', {})
        for pref_name, pref_value in prefs.items():
            options.set_preference(pref_name, pref_value)
        
        return options
    
    def _get_edge_options(self, config: Dict[str, Any]) -> EdgeOptions:
        """
        Create Edge options from configuration.
        
        Args:
            config (Dict[str, Any]): Edge configuration
            
        Returns:
            EdgeOptions: Configured Edge options
        """
        options = EdgeOptions()
        
        # Set headless mode
        if config.get('headless', False):
            options.add_argument('--headless')
        
        # Add custom options
        for option in config.get('options', []):
            options.add_argument(option)
        
        # Set preferences
        prefs = config.get('prefs', {})
        if prefs:
            options.add_experimental_option('prefs', prefs)
        
        return options
    
    def create_local_driver(self, browser: str = "chrome") -> webdriver.Remote:
        """
        Create a local WebDriver instance.
        
        Args:
            browser (str): Browser name (chrome, firefox, edge, safari)
            
        Returns:
            webdriver.Remote: WebDriver instance
        """
        try:
            browser = browser.lower()
            config = self.browser_config.get(browser, {})
            
            if browser == "chrome":
                options = self._get_chrome_options(config)
                service = ChromeService(ChromeDriverManager().install())
                driver = webdriver.Chrome(service=service, options=options)
                
            elif browser == "firefox":
                options = self._get_firefox_options(config)
                service = FirefoxService(GeckoDriverManager().install())
                driver = webdriver.Firefox(service=service, options=options)
                
            elif browser == "edge":
                options = self._get_edge_options(config)
                service = EdgeService(EdgeChromiumDriverManager().install())
                driver = webdriver.Edge(service=service, options=options)
                
            elif browser == "safari":
                if os.name != 'posix':
                    raise ValueError("Safari is only supported on macOS")
                options = SafariOptions()
                driver = webdriver.Safari(options=options)
                
            else:
                raise ValueError(f"Unsupported browser: {browser}")
            
            # Set window size if specified
            window_size = config.get('window_size', '1920,1080')
            if window_size and ',' in window_size:
                width, height = map(int, window_size.split(','))
                driver.set_window_size(width, height)
            
            logger.info(f"Created local {browser} driver successfully")
            return driver
            
        except Exception as e:
            logger.error(f"Error creating local {browser} driver: {str(e)}")
            raise
    
    def create_browserstack_driver(self, browser_config_name: str) -> webdriver.Remote:
        """
        Create a BrowserStack WebDriver instance.
        
        Args:
            browser_config_name (str): Browser configuration name from browserstack.json
            
        Returns:
            webdriver.Remote: Remote WebDriver instance
        """
        try:
            # Get BrowserStack credentials
            username = self.browserstack_config.get('username')
            access_key = self.browserstack_config.get('access_key')
            
            if not username or not access_key:
                raise ValueError("BrowserStack username and access_key must be configured")
            
            # Get browser configuration
            browser_config = self.browserstack_config.get('browsers', {}).get(browser_config_name)
            if not browser_config:
                raise ValueError(f"Browser configuration '{browser_config_name}' not found")
            
            # Build desired capabilities
            desired_caps = {
                'browser': browser_config.get('browser'),
                'browser_version': browser_config.get('browser_version'),
                'os': browser_config.get('os'),
                'os_version': browser_config.get('os_version'),
                'resolution': browser_config.get('resolution'),
                'build': self.browserstack_config.get('build'),
                'project': self.browserstack_config.get('project'),
                'browserstack.debug': self.browserstack_config.get('debug', True),
                'browserstack.networkLogs': self.browserstack_config.get('networkLogs', True),
                'browserstack.console': self.browserstack_config.get('consoleLogs', 'info')
            }
            
            # Add local testing configuration if enabled
            if self.browserstack_config.get('local'):
                desired_caps['browserstack.local'] = True
                if self.browserstack_config.get('localIdentifier'):
                    desired_caps['browserstack.localIdentifier'] = self.browserstack_config.get('localIdentifier')
            
            # Create remote driver
            browserstack_url = f"https://{username}:{access_key}@hub-cloud.browserstack.com/wd/hub"
            driver = webdriver.Remote(command_executor=browserstack_url, desired_capabilities=desired_caps)
            
            logger.info(f"Created BrowserStack driver for {browser_config_name}")
            return driver
            
        except Exception as e:
            logger.error(f"Error creating BrowserStack driver: {str(e)}")
            raise
    
    def create_browserstack_mobile_driver(self, device_config_name: str) -> webdriver.Remote:
        """
        Create a BrowserStack mobile WebDriver instance.
        
        Args:
            device_config_name (str): Device configuration name from browserstack.json
            
        Returns:
            webdriver.Remote: Remote mobile WebDriver instance
        """
        try:
            # Get BrowserStack credentials
            username = self.browserstack_config.get('username')
            access_key = self.browserstack_config.get('access_key')
            
            if not username or not access_key:
                raise ValueError("BrowserStack username and access_key must be configured")
            
            # Get mobile device configuration
            device_config = self.browserstack_config.get('mobile_devices', {}).get(device_config_name)
            if not device_config:
                raise ValueError(f"Mobile device configuration '{device_config_name}' not found")
            
            # Build desired capabilities for mobile
            desired_caps = {
                'device': device_config.get('device'),
                'os_version': device_config.get('os_version'),
                'real_mobile': device_config.get('real_mobile', True),
                'build': self.browserstack_config.get('build'),
                'project': self.browserstack_config.get('project'),
                'browserstack.debug': self.browserstack_config.get('debug', True),
                'browserstack.networkLogs': self.browserstack_config.get('networkLogs', True)
            }
            
            # Create remote mobile driver
            browserstack_url = f"https://{username}:{access_key}@hub-cloud.browserstack.com/wd/hub"
            driver = webdriver.Remote(command_executor=browserstack_url, desired_capabilities=desired_caps)
            
            logger.info(f"Created BrowserStack mobile driver for {device_config_name}")
            return driver
            
        except Exception as e:
            logger.error(f"Error creating BrowserStack mobile driver: {str(e)}")
            raise
    
    def get_driver(self, browser: str = "chrome", execution: str = "local", 
                  config_name: str = None) -> webdriver.Remote:
        """
        Get a WebDriver instance based on execution type.
        
        Args:
            browser (str): Browser name for local execution
            execution (str): Execution type ("local" or "browserstack")
            config_name (str): Configuration name for BrowserStack execution
            
        Returns:
            webdriver.Remote: WebDriver instance
        """
        if execution.lower() == "local":
            return self.create_local_driver(browser)
        elif execution.lower() == "browserstack":
            if not config_name:
                config_name = f"{browser}_windows"  # Default config name
            return self.create_browserstack_driver(config_name)
        else:
            raise ValueError(f"Unsupported execution type: {execution}")


class BrowserManager:
    """
    Manager class for handling browser operations and configurations.
    """
    
    def __init__(self):
        """Initialize the browser manager."""
        self.driver_factory = WebDriverFactory()
        self.active_drivers = []
    
    def start_browser(self, browser: str = "chrome", execution: str = "local", 
                     config_name: str = None) -> webdriver.Remote:
        """
        Start a browser instance.
        
        Args:
            browser (str): Browser name
            execution (str): Execution type
            config_name (str): Configuration name for BrowserStack
            
        Returns:
            webdriver.Remote: WebDriver instance
        """
        try:
            driver = self.driver_factory.get_driver(browser, execution, config_name)
            self.active_drivers.append(driver)
            
            # Set implicit wait
            driver.implicitly_wait(10)
            
            logger.info(f"Browser started successfully: {browser} ({execution})")
            return driver
            
        except Exception as e:
            logger.error(f"Error starting browser: {str(e)}")
            raise
    
    def close_browser(self, driver: webdriver.Remote):
        """
        Close a specific browser instance.
        
        Args:
            driver (webdriver.Remote): WebDriver instance to close
        """
        try:
            if driver in self.active_drivers:
                driver.quit()
                self.active_drivers.remove(driver)
                logger.info("Browser closed successfully")
        except Exception as e:
            logger.error(f"Error closing browser: {str(e)}")
    
    def close_all_browsers(self):
        """Close all active browser instances."""
        try:
            for driver in self.active_drivers.copy():
                driver.quit()
                self.active_drivers.remove(driver)
            logger.info("All browsers closed successfully")
        except Exception as e:
            logger.error(f"Error closing browsers: {str(e)}")
    
    def take_screenshot(self, driver: webdriver.Remote, filename: str = None) -> str:
        """
        Take a screenshot of the current browser state.
        
        Args:
            driver (webdriver.Remote): WebDriver instance
            filename (str, optional): Screenshot filename
            
        Returns:
            str: Path to the saved screenshot
        """
        try:
            if not filename:
                from datetime import datetime
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"screenshot_{timestamp}.png"
            
            # Ensure screenshots directory exists
            screenshot_dir = "reports/screenshots"
            os.makedirs(screenshot_dir, exist_ok=True)
            
            screenshot_path = os.path.join(screenshot_dir, filename)
            driver.save_screenshot(screenshot_path)
            
            logger.info(f"Screenshot saved: {screenshot_path}")
            return screenshot_path
            
        except Exception as e:
            logger.error(f"Error taking screenshot: {str(e)}")
            raise
    
    def get_browser_logs(self, driver: webdriver.Remote) -> Dict[str, Any]:
        """
        Get browser console logs.
        
        Args:
            driver (webdriver.Remote): WebDriver instance
            
        Returns:
            Dict[str, Any]: Browser logs
        """
        try:
            logs = {
                'browser': driver.get_log('browser'),
                'driver': driver.get_log('driver')
            }
            return logs
        except Exception as e:
            logger.warning(f"Could not retrieve browser logs: {str(e)}")
            return {}