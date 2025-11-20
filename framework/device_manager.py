"""
Mobile Device Manager Module

This module provides functionality for managing mobile device automation
using Appium for both Android and iOS devices.
"""

import json
import os
from appium import webdriver as appium_webdriver
from appium.options.android import UiAutomator2Options
from appium.options.ios import XCUITestOptions
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from typing import Dict, Any, Optional
import logging
import time

logger = logging.getLogger(__name__)


class DeviceManager:
    """
    Manager class for handling mobile device automation with Appium.
    """
    
    def __init__(self, config_path: str = "configs"):
        """
        Initialize the device manager.
        
        Args:
            config_path (str): Path to configuration files directory
        """
        self.config_path = config_path
        self.device_config = self._load_device_config()
        self.active_drivers = []
        self.appium_server_url = "http://localhost:4723"
    
    def _load_device_config(self) -> Dict[str, Any]:
        """Load device configuration from JSON file."""
        try:
            config_file = os.path.join(self.config_path, "devices.json")
            with open(config_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading device config: {str(e)}")
            return {}
    
    def _get_android_options(self, config: Dict[str, Any]) -> UiAutomator2Options:
        """
        Create Android UiAutomator2 options from configuration.
        
        Args:
            config (Dict[str, Any]): Android device configuration
            
        Returns:
            UiAutomator2Options: Configured Android options
        """
        options = UiAutomator2Options()
        
        # Set basic capabilities
        options.platform_name = config.get('platformName', 'Android')
        options.platform_version = config.get('platformVersion')
        options.device_name = config.get('deviceName')
        options.automation_name = config.get('automationName', 'UiAutomator2')
        
        # App configuration
        if config.get('appPackage'):
            options.app_package = config.get('appPackage')
        if config.get('appActivity'):
            options.app_activity = config.get('appActivity')
        if config.get('app'):
            options.app = config.get('app')
        
        # Reset configuration
        options.no_reset = config.get('noReset', False)
        options.full_reset = config.get('fullReset', False)
        
        # Timeout configuration
        options.new_command_timeout = config.get('newCommandTimeout', 300)
        
        # Additional capabilities
        additional_caps = config.get('capabilities', {})
        for cap_name, cap_value in additional_caps.items():
            setattr(options, cap_name, cap_value)
        
        return options
    
    def _get_ios_options(self, config: Dict[str, Any]) -> XCUITestOptions:
        """
        Create iOS XCUITest options from configuration.
        
        Args:
            config (Dict[str, Any]): iOS device configuration
            
        Returns:
            XCUITestOptions: Configured iOS options
        """
        options = XCUITestOptions()
        
        # Set basic capabilities
        options.platform_name = config.get('platformName', 'iOS')
        options.platform_version = config.get('platformVersion')
        options.device_name = config.get('deviceName')
        options.automation_name = config.get('automationName', 'XCUITest')
        
        # App configuration
        if config.get('bundleId'):
            options.bundle_id = config.get('bundleId')
        if config.get('app'):
            options.app = config.get('app')
        if config.get('udid'):
            options.udid = config.get('udid')
        
        # Reset configuration
        options.no_reset = config.get('noReset', False)
        options.full_reset = config.get('fullReset', False)
        
        # Timeout configuration
        options.new_command_timeout = config.get('newCommandTimeout', 300)
        
        # Additional capabilities
        additional_caps = config.get('capabilities', {})
        for cap_name, cap_value in additional_caps.items():
            setattr(options, cap_name, cap_value)
        
        return options
    
    def start_android_driver(self, device_config_name: str = "android") -> appium_webdriver.Remote:
        """
        Start an Android driver instance.
        
        Args:
            device_config_name (str): Device configuration name from devices.json
            
        Returns:
            appium_webdriver.Remote: Appium WebDriver instance
        """
        try:
            config = self.device_config.get(device_config_name)
            if not config:
                raise ValueError(f"Android device configuration '{device_config_name}' not found")
            
            options = self._get_android_options(config)
            
            # Create driver
            driver = appium_webdriver.Remote(self.appium_server_url, options=options)
            self.active_drivers.append(driver)
            
            # Set implicit wait
            driver.implicitly_wait(10)
            
            logger.info(f"Android driver started successfully for {device_config_name}")
            return driver
            
        except Exception as e:
            logger.error(f"Error starting Android driver: {str(e)}")
            raise
    
    def start_ios_driver(self, device_config_name: str = "ios") -> appium_webdriver.Remote:
        """
        Start an iOS driver instance.
        
        Args:
            device_config_name (str): Device configuration name from devices.json
            
        Returns:
            appium_webdriver.Remote: Appium WebDriver instance
        """
        try:
            config = self.device_config.get(device_config_name)
            if not config:
                raise ValueError(f"iOS device configuration '{device_config_name}' not found")
            
            options = self._get_ios_options(config)
            
            # Create driver
            driver = appium_webdriver.Remote(self.appium_server_url, options=options)
            self.active_drivers.append(driver)
            
            # Set implicit wait
            driver.implicitly_wait(10)
            
            logger.info(f"iOS driver started successfully for {device_config_name}")
            return driver
            
        except Exception as e:
            logger.error(f"Error starting iOS driver: {str(e)}")
            raise
    
    def get_driver(self, platform: str, device_config_name: str = None) -> appium_webdriver.Remote:
        """
        Get a mobile driver instance based on platform.
        
        Args:
            platform (str): Mobile platform ("android" or "ios")
            device_config_name (str, optional): Device configuration name
            
        Returns:
            appium_webdriver.Remote: Appium WebDriver instance
        """
        platform = platform.lower()
        
        if platform == "android":
            config_name = device_config_name or "android"
            return self.start_android_driver(config_name)
        elif platform == "ios":
            config_name = device_config_name or "ios"
            return self.start_ios_driver(config_name)
        else:
            raise ValueError(f"Unsupported platform: {platform}")
    
    def close_driver(self, driver: appium_webdriver.Remote):
        """
        Close a specific mobile driver instance.
        
        Args:
            driver (appium_webdriver.Remote): Appium WebDriver instance to close
        """
        try:
            if driver in self.active_drivers:
                driver.quit()
                self.active_drivers.remove(driver)
                logger.info("Mobile driver closed successfully")
        except Exception as e:
            logger.error(f"Error closing mobile driver: {str(e)}")
    
    def close_all_drivers(self):
        """Close all active mobile driver instances."""
        try:
            for driver in self.active_drivers.copy():
                driver.quit()
                self.active_drivers.remove(driver)
            logger.info("All mobile drivers closed successfully")
        except Exception as e:
            logger.error(f"Error closing mobile drivers: {str(e)}")
    
    def take_screenshot(self, driver: appium_webdriver.Remote, filename: str = None) -> str:
        """
        Take a screenshot of the current mobile app state.
        
        Args:
            driver (appium_webdriver.Remote): Appium WebDriver instance
            filename (str, optional): Screenshot filename
            
        Returns:
            str: Path to the saved screenshot
        """
        try:
            if not filename:
                from datetime import datetime
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"mobile_screenshot_{timestamp}.png"
            
            # Ensure screenshots directory exists
            screenshot_dir = "reports/screenshots"
            os.makedirs(screenshot_dir, exist_ok=True)
            
            screenshot_path = os.path.join(screenshot_dir, filename)
            driver.save_screenshot(screenshot_path)
            
            logger.info(f"Mobile screenshot saved: {screenshot_path}")
            return screenshot_path
            
        except Exception as e:
            logger.error(f"Error taking mobile screenshot: {str(e)}")
            raise
    
    def install_app(self, driver: appium_webdriver.Remote, app_path: str):
        """
        Install an application on the device.
        
        Args:
            driver (appium_webdriver.Remote): Appium WebDriver instance
            app_path (str): Path to the application file
        """
        try:
            driver.install_app(app_path)
            logger.info(f"App installed successfully: {app_path}")
        except Exception as e:
            logger.error(f"Error installing app: {str(e)}")
            raise
    
    def uninstall_app(self, driver: appium_webdriver.Remote, bundle_id: str):
        """
        Uninstall an application from the device.
        
        Args:
            driver (appium_webdriver.Remote): Appium WebDriver instance
            bundle_id (str): Bundle ID or package name of the app
        """
        try:
            driver.remove_app(bundle_id)
            logger.info(f"App uninstalled successfully: {bundle_id}")
        except Exception as e:
            logger.error(f"Error uninstalling app: {str(e)}")
            raise
    
    def launch_app(self, driver: appium_webdriver.Remote):
        """
        Launch the application.
        
        Args:
            driver (appium_webdriver.Remote): Appium WebDriver instance
        """
        try:
            driver.launch_app()
            logger.info("App launched successfully")
        except Exception as e:
            logger.error(f"Error launching app: {str(e)}")
            raise
    
    def close_app(self, driver: appium_webdriver.Remote):
        """
        Close the application.
        
        Args:
            driver (appium_webdriver.Remote): Appium WebDriver instance
        """
        try:
            driver.close_app()
            logger.info("App closed successfully")
        except Exception as e:
            logger.error(f"Error closing app: {str(e)}")
            raise
    
    def background_app(self, driver: appium_webdriver.Remote, duration: int = 5):
        """
        Put the application in background for specified duration.
        
        Args:
            driver (appium_webdriver.Remote): Appium WebDriver instance
            duration (int): Duration in seconds to keep app in background
        """
        try:
            driver.background_app(duration)
            logger.info(f"App backgrounded for {duration} seconds")
        except Exception as e:
            logger.error(f"Error backgrounding app: {str(e)}")
            raise
    
    def activate_app(self, driver: appium_webdriver.Remote, bundle_id: str):
        """
        Activate an application by its bundle ID.
        
        Args:
            driver (appium_webdriver.Remote): Appium WebDriver instance
            bundle_id (str): Bundle ID or package name of the app
        """
        try:
            driver.activate_app(bundle_id)
            logger.info(f"App activated: {bundle_id}")
        except Exception as e:
            logger.error(f"Error activating app: {str(e)}")
            raise
    
    def get_device_info(self, driver: appium_webdriver.Remote) -> Dict[str, Any]:
        """
        Get device information.
        
        Args:
            driver (appium_webdriver.Remote): Appium WebDriver instance
            
        Returns:
            Dict[str, Any]: Device information
        """
        try:
            device_info = {
                'platform_name': driver.capabilities.get('platformName'),
                'platform_version': driver.capabilities.get('platformVersion'),
                'device_name': driver.capabilities.get('deviceName'),
                'automation_name': driver.capabilities.get('automationName'),
                'udid': driver.capabilities.get('udid')
            }
            return device_info
        except Exception as e:
            logger.error(f"Error getting device info: {str(e)}")
            return {}
    
    def swipe(self, driver: appium_webdriver.Remote, start_x: int, start_y: int, 
             end_x: int, end_y: int, duration: int = 1000):
        """
        Perform swipe gesture on the device.
        
        Args:
            driver (appium_webdriver.Remote): Appium WebDriver instance
            start_x (int): Starting X coordinate
            start_y (int): Starting Y coordinate
            end_x (int): Ending X coordinate
            end_y (int): Ending Y coordinate
            duration (int): Duration of swipe in milliseconds
        """
        try:
            driver.swipe(start_x, start_y, end_x, end_y, duration)
            logger.info(f"Swipe performed from ({start_x}, {start_y}) to ({end_x}, {end_y})")
        except Exception as e:
            logger.error(f"Error performing swipe: {str(e)}")
            raise
    
    def tap(self, driver: appium_webdriver.Remote, x: int, y: int):
        """
        Perform tap gesture at specified coordinates.
        
        Args:
            driver (appium_webdriver.Remote): Appium WebDriver instance
            x (int): X coordinate
            y (int): Y coordinate
        """
        try:
            driver.tap([(x, y)])
            logger.info(f"Tap performed at ({x}, {y})")
        except Exception as e:
            logger.error(f"Error performing tap: {str(e)}")
            raise
    
    def scroll_to_element(self, driver: appium_webdriver.Remote, element_locator: tuple):
        """
        Scroll to find and return an element.
        
        Args:
            driver (appium_webdriver.Remote): Appium WebDriver instance
            element_locator (tuple): Element locator (By.ID, "element_id")
            
        Returns:
            WebElement: Found element
        """
        try:
            from selenium.webdriver.common.by import By
            
            # Try to find element first
            try:
                element = driver.find_element(*element_locator)
                return element
            except:
                pass
            
            # If not found, scroll down to find it
            for _ in range(5):  # Try scrolling 5 times
                size = driver.get_window_size()
                start_y = int(size['height'] * 0.8)
                end_y = int(size['height'] * 0.2)
                center_x = int(size['width'] / 2)
                
                driver.swipe(center_x, start_y, center_x, end_y, 1000)
                
                try:
                    element = driver.find_element(*element_locator)
                    logger.info("Element found after scrolling")
                    return element
                except:
                    continue
            
            raise Exception(f"Element not found after scrolling: {element_locator}")
            
        except Exception as e:
            logger.error(f"Error scrolling to element: {str(e)}")
            raise
    
    def wait_for_element(self, driver: appium_webdriver.Remote, element_locator: tuple, 
                        timeout: int = 10):
        """
        Wait for an element to be present and visible.
        
        Args:
            driver (appium_webdriver.Remote): Appium WebDriver instance
            element_locator (tuple): Element locator
            timeout (int): Maximum wait time in seconds
            
        Returns:
            WebElement: Found element
        """
        try:
            wait = WebDriverWait(driver, timeout)
            element = wait.until(EC.presence_of_element_located(element_locator))
            logger.info(f"Element found within {timeout} seconds")
            return element
        except Exception as e:
            logger.error(f"Element not found within {timeout} seconds: {str(e)}")
            raise
    
    def set_appium_server_url(self, url: str):
        """
        Set the Appium server URL.
        
        Args:
            url (str): Appium server URL
        """
        self.appium_server_url = url
        logger.info(f"Appium server URL set to: {url}")