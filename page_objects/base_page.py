"""
Base Page Object Module

This module provides base page object classes for web and mobile applications.
"""

from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from appium import webdriver as appium_webdriver
from typing import List, Tuple, Any
import logging
import time

logger = logging.getLogger(__name__)


class BasePage:
    """
    Base page object class with common web element operations.
    """
    
    def __init__(self, driver: webdriver.Remote, timeout: int = 10):
        """
        Initialize base page.
        
        Args:
            driver (webdriver.Remote): WebDriver instance
            timeout (int): Default timeout for operations
        """
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)
        self.timeout = timeout
        self.actions = ActionChains(driver)
    
    def find_element(self, locator: Tuple[str, str], timeout: int = None):
        """
        Find an element with wait.
        
        Args:
            locator (Tuple[str, str]): Element locator (By, value)
            timeout (int, optional): Custom timeout
            
        Returns:
            WebElement: Found element
        """
        wait_time = timeout or self.timeout
        wait = WebDriverWait(self.driver, wait_time)
        return wait.until(EC.presence_of_element_located(locator))
    
    def find_elements(self, locator: Tuple[str, str], timeout: int = None) -> List:
        """
        Find multiple elements.
        
        Args:
            locator (Tuple[str, str]): Element locator
            timeout (int, optional): Custom timeout
            
        Returns:
            List[WebElement]: List of found elements
        """
        wait_time = timeout or self.timeout
        wait = WebDriverWait(self.driver, wait_time)
        wait.until(EC.presence_of_element_located(locator))
        return self.driver.find_elements(*locator)
    
    def is_element_present(self, locator: Tuple[str, str], timeout: int = 5) -> bool:
        """
        Check if element is present.
        
        Args:
            locator (Tuple[str, str]): Element locator
            timeout (int): Timeout for check
            
        Returns:
            bool: True if element is present
        """
        try:
            wait = WebDriverWait(self.driver, timeout)
            wait.until(EC.presence_of_element_located(locator))
            return True
        except TimeoutException:
            return False
    
    def is_element_visible(self, locator: Tuple[str, str], timeout: int = 5) -> bool:
        """
        Check if element is visible.
        
        Args:
            locator (Tuple[str, str]): Element locator
            timeout (int): Timeout for check
            
        Returns:
            bool: True if element is visible
        """
        try:
            wait = WebDriverWait(self.driver, timeout)
            wait.until(EC.visibility_of_element_located(locator))
            return True
        except TimeoutException:
            return False
    
    def wait_for_element_to_be_clickable(self, locator: Tuple[str, str], timeout: int = None):
        """
        Wait for element to be clickable.
        
        Args:
            locator (Tuple[str, str]): Element locator
            timeout (int, optional): Custom timeout
            
        Returns:
            WebElement: Clickable element
        """
        wait_time = timeout or self.timeout
        wait = WebDriverWait(self.driver, wait_time)
        return wait.until(EC.element_to_be_clickable(locator))
    
    def click(self, locator: Tuple[str, str], timeout: int = None):
        """
        Click on an element.
        
        Args:
            locator (Tuple[str, str]): Element locator
            timeout (int, optional): Custom timeout
        """
        element = self.wait_for_element_to_be_clickable(locator, timeout)
        element.click()
        logger.info(f"Clicked on element: {locator}")
    
    def send_keys(self, locator: Tuple[str, str], text: str, clear_first: bool = True, timeout: int = None):
        """
        Send text to an element.
        
        Args:
            locator (Tuple[str, str]): Element locator
            text (str): Text to send
            clear_first (bool): Whether to clear field first
            timeout (int, optional): Custom timeout
        """
        element = self.find_element(locator, timeout)
        if clear_first:
            element.clear()
        element.send_keys(text)
        logger.info(f"Sent text '{text}' to element: {locator}")
    
    def get_text(self, locator: Tuple[str, str], timeout: int = None) -> str:
        """
        Get text from an element.
        
        Args:
            locator (Tuple[str, str]): Element locator
            timeout (int, optional): Custom timeout
            
        Returns:
            str: Element text
        """
        element = self.find_element(locator, timeout)
        text = element.text
        logger.info(f"Got text '{text}' from element: {locator}")
        return text
    
    def get_attribute(self, locator: Tuple[str, str], attribute: str, timeout: int = None) -> str:
        """
        Get attribute value from an element.
        
        Args:
            locator (Tuple[str, str]): Element locator
            attribute (str): Attribute name
            timeout (int, optional): Custom timeout
            
        Returns:
            str: Attribute value
        """
        element = self.find_element(locator, timeout)
        value = element.get_attribute(attribute)
        logger.info(f"Got attribute '{attribute}' = '{value}' from element: {locator}")
        return value
    
    def select_dropdown_by_text(self, locator: Tuple[str, str], text: str, timeout: int = None):
        """
        Select dropdown option by visible text.
        
        Args:
            locator (Tuple[str, str]): Dropdown locator
            text (str): Option text
            timeout (int, optional): Custom timeout
        """
        dropdown = self.find_element(locator, timeout)
        select = Select(dropdown)
        select.select_by_visible_text(text)
        logger.info(f"Selected dropdown option '{text}' from: {locator}")
    
    def select_dropdown_by_value(self, locator: Tuple[str, str], value: str, timeout: int = None):
        """
        Select dropdown option by value.
        
        Args:
            locator (Tuple[str, str]): Dropdown locator
            value (str): Option value
            timeout (int, optional): Custom timeout
        """
        dropdown = self.find_element(locator, timeout)
        select = Select(dropdown)
        select.select_by_value(value)
        logger.info(f"Selected dropdown option with value '{value}' from: {locator}")
    
    def hover_over_element(self, locator: Tuple[str, str], timeout: int = None):
        """
        Hover over an element.
        
        Args:
            locator (Tuple[str, str]): Element locator
            timeout (int, optional): Custom timeout
        """
        element = self.find_element(locator, timeout)
        self.actions.move_to_element(element).perform()
        logger.info(f"Hovered over element: {locator}")
    
    def double_click(self, locator: Tuple[str, str], timeout: int = None):
        """
        Double click on an element.
        
        Args:
            locator (Tuple[str, str]): Element locator
            timeout (int, optional): Custom timeout
        """
        element = self.find_element(locator, timeout)
        self.actions.double_click(element).perform()
        logger.info(f"Double clicked on element: {locator}")
    
    def right_click(self, locator: Tuple[str, str], timeout: int = None):
        """
        Right click on an element.
        
        Args:
            locator (Tuple[str, str]): Element locator
            timeout (int, optional): Custom timeout
        """
        element = self.find_element(locator, timeout)
        self.actions.context_click(element).perform()
        logger.info(f"Right clicked on element: {locator}")
    
    def scroll_to_element(self, locator: Tuple[str, str], timeout: int = None):
        """
        Scroll to an element.
        
        Args:
            locator (Tuple[str, str]): Element locator
            timeout (int, optional): Custom timeout
        """
        element = self.find_element(locator, timeout)
        self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
        logger.info(f"Scrolled to element: {locator}")
    
    def execute_javascript(self, script: str, *args):
        """
        Execute JavaScript code.
        
        Args:
            script (str): JavaScript code
            *args: Arguments to pass to script
            
        Returns:
            Any: Script return value
        """
        result = self.driver.execute_script(script, *args)
        logger.info(f"Executed JavaScript: {script}")
        return result
    
    def take_screenshot(self, filename: str = None) -> str:
        """
        Take a screenshot.
        
        Args:
            filename (str, optional): Screenshot filename
            
        Returns:
            str: Path to screenshot file
        """
        if not filename:
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"page_screenshot_{timestamp}.png"
        
        import os
        screenshot_dir = "reports/screenshots"
        os.makedirs(screenshot_dir, exist_ok=True)
        
        screenshot_path = os.path.join(screenshot_dir, filename)
        self.driver.save_screenshot(screenshot_path)
        logger.info(f"Screenshot saved: {screenshot_path}")
        return screenshot_path
    
    def wait_for_page_load(self, timeout: int = 30):
        """
        Wait for page to load completely.
        
        Args:
            timeout (int): Timeout for page load
        """
        wait = WebDriverWait(self.driver, timeout)
        wait.until(lambda driver: driver.execute_script("return document.readyState") == "complete")
        logger.info("Page loaded completely")
    
    def switch_to_frame(self, locator: Tuple[str, str] = None, frame_id: str = None, timeout: int = None):
        """
        Switch to iframe.
        
        Args:
            locator (Tuple[str, str], optional): Frame element locator
            frame_id (str, optional): Frame ID or name
            timeout (int, optional): Custom timeout
        """
        if locator:
            frame = self.find_element(locator, timeout)
            self.driver.switch_to.frame(frame)
        elif frame_id:
            self.driver.switch_to.frame(frame_id)
        else:
            raise ValueError("Either locator or frame_id must be provided")
        
        logger.info("Switched to frame")
    
    def switch_to_default_content(self):
        """Switch back to default content from iframe."""
        self.driver.switch_to.default_content()
        logger.info("Switched to default content")
    
    def switch_to_window(self, window_handle: str):
        """
        Switch to a specific window.
        
        Args:
            window_handle (str): Window handle
        """
        self.driver.switch_to.window(window_handle)
        logger.info(f"Switched to window: {window_handle}")
    
    def get_current_url(self) -> str:
        """
        Get current page URL.
        
        Returns:
            str: Current URL
        """
        return self.driver.current_url
    
    def get_page_title(self) -> str:
        """
        Get current page title.
        
        Returns:
            str: Page title
        """
        return self.driver.title


class MobileBasePage:
    """
    Base page object class for mobile applications.
    """
    
    def __init__(self, driver: appium_webdriver.Remote, timeout: int = 10):
        """
        Initialize mobile base page.
        
        Args:
            driver (appium_webdriver.Remote): Appium WebDriver instance
            timeout (int): Default timeout
        """
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)
        self.timeout = timeout
    
    def find_element(self, locator: Tuple[str, str], timeout: int = None):
        """
        Find a mobile element.
        
        Args:
            locator (Tuple[str, str]): Element locator
            timeout (int, optional): Custom timeout
            
        Returns:
            WebElement: Found element
        """
        wait_time = timeout or self.timeout
        wait = WebDriverWait(self.driver, wait_time)
        return wait.until(EC.presence_of_element_located(locator))
    
    def tap(self, locator: Tuple[str, str], timeout: int = None):
        """
        Tap on a mobile element.
        
        Args:
            locator (Tuple[str, str]): Element locator
            timeout (int, optional): Custom timeout
        """
        element = self.find_element(locator, timeout)
        element.click()
        logger.info(f"Tapped on element: {locator}")
    
    def send_keys(self, locator: Tuple[str, str], text: str, timeout: int = None):
        """
        Send text to mobile element.
        
        Args:
            locator (Tuple[str, str]): Element locator
            text (str): Text to send
            timeout (int, optional): Custom timeout
        """
        element = self.find_element(locator, timeout)
        element.clear()
        element.send_keys(text)
        logger.info(f"Sent text '{text}' to mobile element: {locator}")
    
    def swipe_up(self, duration: int = 1000):
        """
        Swipe up on the screen.
        
        Args:
            duration (int): Swipe duration in milliseconds
        """
        size = self.driver.get_window_size()
        start_y = int(size['height'] * 0.8)
        end_y = int(size['height'] * 0.2)
        center_x = int(size['width'] / 2)
        
        self.driver.swipe(center_x, start_y, center_x, end_y, duration)
        logger.info("Swiped up")
    
    def swipe_down(self, duration: int = 1000):
        """
        Swipe down on the screen.
        
        Args:
            duration (int): Swipe duration in milliseconds
        """
        size = self.driver.get_window_size()
        start_y = int(size['height'] * 0.2)
        end_y = int(size['height'] * 0.8)
        center_x = int(size['width'] / 2)
        
        self.driver.swipe(center_x, start_y, center_x, end_y, duration)
        logger.info("Swiped down")
    
    def swipe_left(self, duration: int = 1000):
        """
        Swipe left on the screen.
        
        Args:
            duration (int): Swipe duration in milliseconds
        """
        size = self.driver.get_window_size()
        start_x = int(size['width'] * 0.8)
        end_x = int(size['width'] * 0.2)
        center_y = int(size['height'] / 2)
        
        self.driver.swipe(start_x, center_y, end_x, center_y, duration)
        logger.info("Swiped left")
    
    def swipe_right(self, duration: int = 1000):
        """
        Swipe right on the screen.
        
        Args:
            duration (int): Swipe duration in milliseconds
        """
        size = self.driver.get_window_size()
        start_x = int(size['width'] * 0.2)
        end_x = int(size['width'] * 0.8)
        center_y = int(size['height'] / 2)
        
        self.driver.swipe(start_x, center_y, end_x, center_y, duration)
        logger.info("Swiped right")
    
    def scroll_to_element(self, locator: Tuple[str, str], max_scrolls: int = 5) -> bool:
        """
        Scroll to find an element.
        
        Args:
            locator (Tuple[str, str]): Element locator
            max_scrolls (int): Maximum scroll attempts
            
        Returns:
            bool: True if element found
        """
        for i in range(max_scrolls):
            if self.is_element_present(locator, timeout=2):
                logger.info(f"Element found after {i} scrolls: {locator}")
                return True
            self.swipe_up()
        
        logger.warning(f"Element not found after {max_scrolls} scrolls: {locator}")
        return False
    
    def is_element_present(self, locator: Tuple[str, str], timeout: int = 5) -> bool:
        """
        Check if mobile element is present.
        
        Args:
            locator (Tuple[str, str]): Element locator
            timeout (int): Timeout for check
            
        Returns:
            bool: True if element is present
        """
        try:
            wait = WebDriverWait(self.driver, timeout)
            wait.until(EC.presence_of_element_located(locator))
            return True
        except TimeoutException:
            return False
    
    def get_text(self, locator: Tuple[str, str], timeout: int = None) -> str:
        """
        Get text from mobile element.
        
        Args:
            locator (Tuple[str, str]): Element locator
            timeout (int, optional): Custom timeout
            
        Returns:
            str: Element text
        """
        element = self.find_element(locator, timeout)
        text = element.text
        logger.info(f"Got text '{text}' from mobile element: {locator}")
        return text
    
    def hide_keyboard(self):
        """Hide mobile keyboard if present."""
        try:
            self.driver.hide_keyboard()
            logger.info("Keyboard hidden")
        except Exception as e:
            logger.debug(f"Keyboard not present or couldn't hide: {str(e)}")
    
    def background_app(self, duration: int = 5):
        """
        Put app in background.
        
        Args:
            duration (int): Duration in seconds
        """
        self.driver.background_app(duration)
        logger.info(f"App backgrounded for {duration} seconds")
    
    def take_screenshot(self, filename: str = None) -> str:
        """
        Take a mobile screenshot.
        
        Args:
            filename (str, optional): Screenshot filename
            
        Returns:
            str: Path to screenshot file
        """
        if not filename:
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"mobile_screenshot_{timestamp}.png"
        
        import os
        screenshot_dir = "reports/screenshots"
        os.makedirs(screenshot_dir, exist_ok=True)
        
        screenshot_path = os.path.join(screenshot_dir, filename)
        self.driver.save_screenshot(screenshot_path)
        logger.info(f"Mobile screenshot saved: {screenshot_path}")
        return screenshot_path