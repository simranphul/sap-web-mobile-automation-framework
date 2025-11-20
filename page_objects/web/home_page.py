"""
Home Page Object

Page object model for the home page.
"""

from selenium.webdriver.common.by import By
from page_objects.base_page import BasePage


class HomePage(BasePage):
    """Page object for home page."""
    
    # Locators
    USER_AVATAR = (By.CLASS_NAME, "user-avatar")
    WELCOME_MESSAGE = (By.CLASS_NAME, "welcome-message")
    LOGOUT_BUTTON = (By.ID, "logout")
    USER_MENU = (By.CLASS_NAME, "user-menu")
    PROFILE_LINK = (By.LINK_TEXT, "Profile")
    SETTINGS_LINK = (By.LINK_TEXT, "Settings")
    NAVIGATION_MENU = (By.CLASS_NAME, "main-navigation")
    DASHBOARD_LINK = (By.LINK_TEXT, "Dashboard")
    
    def __init__(self, driver):
        """Initialize home page."""
        super().__init__(driver)
    
    def is_user_logged_in(self) -> bool:
        """
        Check if user is logged in by looking for user avatar.
        
        Returns:
            bool: True if user is logged in
        """
        return self.is_element_visible(self.USER_AVATAR, timeout=10)
    
    def get_welcome_message(self) -> str:
        """
        Get the welcome message text.
        
        Returns:
            str: Welcome message text
        """
        return self.get_text(self.WELCOME_MESSAGE)
    
    def logout(self):
        """Perform logout operation."""
        # Open user menu first
        self.click(self.USER_AVATAR)
        # Click logout button
        self.click(self.LOGOUT_BUTTON)
    
    def go_to_profile(self):
        """Navigate to user profile page."""
        self.hover_over_element(self.USER_AVATAR)
        self.click(self.PROFILE_LINK)
    
    def go_to_settings(self):
        """Navigate to settings page."""
        self.hover_over_element(self.USER_AVATAR)
        self.click(self.SETTINGS_LINK)
    
    def go_to_dashboard(self):
        """Navigate to dashboard page."""
        self.click(self.DASHBOARD_LINK)
    
    def is_home_page_displayed(self) -> bool:
        """
        Check if home page is displayed.
        
        Returns:
            bool: True if home page is displayed
        """
        return (self.is_element_present(self.NAVIGATION_MENU) and 
                self.is_element_present(self.USER_AVATAR))
    
    def get_user_menu_items(self) -> list:
        """
        Get all user menu items.
        
        Returns:
            list: List of menu item texts
        """
        self.click(self.USER_AVATAR)
        menu_items = self.find_elements(self.USER_MENU + " li")
        return [item.text for item in menu_items]