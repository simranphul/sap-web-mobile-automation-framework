"""
Settings Screen Page Object

Page object model for the mobile app settings screen.
"""

from appium.webdriver.common.appiumby import AppiumBy
from page_objects.base_page import MobileBasePage


class SettingsScreen(MobileBasePage):
    """Page object for mobile app settings screen."""
    
    # Locators
    SETTINGS_TITLE = (AppiumBy.XPATH, "//android.widget.TextView[@text='Settings']")
    BACK_BUTTON = (AppiumBy.ID, "com.example.app:id/back_button")
    NOTIFICATIONS_SETTING = (AppiumBy.XPATH, "//android.widget.TextView[@text='Notifications']")
    PRIVACY_SETTING = (AppiumBy.XPATH, "//android.widget.TextView[@text='Privacy']")
    ABOUT_SETTING = (AppiumBy.XPATH, "//android.widget.TextView[@text='About']")
    LOGOUT_BUTTON = (AppiumBy.ID, "com.example.app:id/logout_button")
    SETTINGS_LIST = (AppiumBy.ID, "com.example.app:id/settings_list")
    
    # Notification settings
    NOTIFICATION_TOGGLE = (AppiumBy.ID, "com.example.app:id/notification_toggle")
    EMAIL_NOTIFICATIONS = (AppiumBy.ID, "com.example.app:id/email_notifications")
    PUSH_NOTIFICATIONS = (AppiumBy.ID, "com.example.app:id/push_notifications")
    
    def __init__(self, driver):
        """Initialize settings screen."""
        super().__init__(driver)
    
    def is_settings_screen_displayed(self) -> bool:
        """
        Check if settings screen is displayed.
        
        Returns:
            bool: True if settings screen is displayed
        """
        return self.is_element_present(self.SETTINGS_TITLE)
    
    def go_back(self):
        """Go back to previous screen."""
        self.tap(self.BACK_BUTTON)
    
    def open_notifications_settings(self):
        """Open notifications settings."""
        self.tap(self.NOTIFICATIONS_SETTING)
    
    def open_privacy_settings(self):
        """Open privacy settings."""
        self.tap(self.PRIVACY_SETTING)
    
    def open_about_section(self):
        """Open about section."""
        self.tap(self.ABOUT_SETTING)
    
    def logout(self):
        """Perform logout from settings."""
        # Scroll to logout button if needed
        self.scroll_to_element(self.LOGOUT_BUTTON)
        self.tap(self.LOGOUT_BUTTON)
    
    def toggle_notifications(self):
        """Toggle notification setting."""
        self.tap(self.NOTIFICATION_TOGGLE)
    
    def is_notifications_enabled(self) -> bool:
        """
        Check if notifications are enabled.
        
        Returns:
            bool: True if notifications are enabled
        """
        element = self.find_element(self.NOTIFICATION_TOGGLE)
        # Check if toggle is in 'on' state
        return element.get_attribute('checked') == 'true'
    
    def enable_email_notifications(self):
        """Enable email notifications."""
        if not self.is_email_notifications_enabled():
            self.tap(self.EMAIL_NOTIFICATIONS)
    
    def disable_email_notifications(self):
        """Disable email notifications."""
        if self.is_email_notifications_enabled():
            self.tap(self.EMAIL_NOTIFICATIONS)
    
    def is_email_notifications_enabled(self) -> bool:
        """
        Check if email notifications are enabled.
        
        Returns:
            bool: True if email notifications are enabled
        """
        element = self.find_element(self.EMAIL_NOTIFICATIONS)
        return element.get_attribute('checked') == 'true'
    
    def enable_push_notifications(self):
        """Enable push notifications."""
        if not self.is_push_notifications_enabled():
            self.tap(self.PUSH_NOTIFICATIONS)
    
    def disable_push_notifications(self):
        """Disable push notifications."""
        if self.is_push_notifications_enabled():
            self.tap(self.PUSH_NOTIFICATIONS)
    
    def is_push_notifications_enabled(self) -> bool:
        """
        Check if push notifications are enabled.
        
        Returns:
            bool: True if push notifications are enabled
        """
        element = self.find_element(self.PUSH_NOTIFICATIONS)
        return element.get_attribute('checked') == 'true'
    
    def get_all_settings_options(self) -> list:
        """
        Get all available settings options.
        
        Returns:
            list: List of settings option texts
        """
        settings_elements = self.find_elements(self.SETTINGS_LIST + "//android.widget.TextView")
        return [element.text for element in settings_elements if element.text]
    
    def scroll_to_setting(self, setting_name: str) -> bool:
        """
        Scroll to find a specific setting.
        
        Args:
            setting_name (str): Name of the setting to find
            
        Returns:
            bool: True if setting found
        """
        setting_locator = (AppiumBy.XPATH, f"//android.widget.TextView[@text='{setting_name}']")
        return self.scroll_to_element(setting_locator)
    
    def tap_setting_by_name(self, setting_name: str):
        """
        Tap on a setting by its name.
        
        Args:
            setting_name (str): Name of the setting to tap
        """
        setting_locator = (AppiumBy.XPATH, f"//android.widget.TextView[@text='{setting_name}']")
        self.tap(setting_locator)
    
    def wait_for_settings_load(self, timeout: int = 10):
        """
        Wait for settings screen to load completely.
        
        Args:
            timeout (int): Maximum wait time
        """
        self.find_element(self.SETTINGS_TITLE, timeout)
        self.find_element(self.SETTINGS_LIST, timeout)