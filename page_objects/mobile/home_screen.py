"""
Home Screen Page Object

Page object model for the mobile app home screen.
"""

from appium.webdriver.common.appiumby import AppiumBy
from page_objects.base_page import MobileBasePage


class HomeScreen(MobileBasePage):
    """Page object for mobile app home screen."""
    
    # Locators
    APP_LOGO = (AppiumBy.ID, "com.example.app:id/logo")
    MENU_BUTTON = (AppiumBy.ID, "com.example.app:id/menu_button")
    SEARCH_BUTTON = (AppiumBy.ID, "com.example.app:id/search_button")
    SEARCH_FIELD = (AppiumBy.ID, "com.example.app:id/search_field")
    SEARCH_SUBMIT = (AppiumBy.ID, "com.example.app:id/search_submit")
    MAIN_CONTENT = (AppiumBy.ID, "com.example.app:id/main_content")
    NAVIGATION_DRAWER = (AppiumBy.ID, "com.example.app:id/navigation_drawer")
    SETTINGS_OPTION = (AppiumBy.XPATH, "//android.widget.TextView[@text='Settings']")
    SEARCH_RESULTS = (AppiumBy.ID, "com.example.app:id/search_results")
    
    def __init__(self, driver):
        """Initialize home screen."""
        super().__init__(driver)
    
    def is_logo_displayed(self) -> bool:
        """
        Check if app logo is displayed.
        
        Returns:
            bool: True if logo is displayed
        """
        return self.is_element_present(self.APP_LOGO)
    
    def is_menu_button_displayed(self) -> bool:
        """
        Check if menu button is displayed.
        
        Returns:
            bool: True if menu button is displayed
        """
        return self.is_element_present(self.MENU_BUTTON)
    
    def is_main_content_displayed(self) -> bool:
        """
        Check if main content area is displayed.
        
        Returns:
            bool: True if main content is displayed
        """
        return self.is_element_present(self.MAIN_CONTENT)
    
    def open_menu(self):
        """Open the navigation menu."""
        self.tap(self.MENU_BUTTON)
    
    def navigate_to_settings(self):
        """Navigate to settings screen from menu."""
        self.tap(self.SETTINGS_OPTION)
    
    def open_search(self):
        """Open search functionality."""
        self.tap(self.SEARCH_BUTTON)
    
    def enter_search_term(self, search_term: str):
        """
        Enter text in search field.
        
        Args:
            search_term (str): Text to search for
        """
        self.send_keys(self.SEARCH_FIELD, search_term)
    
    def execute_search(self):
        """Execute the search."""
        self.tap(self.SEARCH_SUBMIT)
        # Alternative: hide keyboard and search
        # self.hide_keyboard()
    
    def are_search_results_displayed(self) -> bool:
        """
        Check if search results are displayed.
        
        Returns:
            bool: True if search results are shown
        """
        return self.is_element_present(self.SEARCH_RESULTS, timeout=10)
    
    def swipe_to_next_page(self):
        """Swipe to navigate to next page."""
        self.swipe_left()
    
    def swipe_to_previous_page(self):
        """Swipe to navigate to previous page."""
        self.swipe_right()
    
    def scroll_down_main_content(self):
        """Scroll down in main content area."""
        self.swipe_up()
    
    def scroll_up_main_content(self):
        """Scroll up in main content area."""
        self.swipe_down()
    
    def is_home_screen_displayed(self) -> bool:
        """
        Check if home screen is fully loaded.
        
        Returns:
            bool: True if home screen is displayed
        """
        return (self.is_logo_displayed() and 
                self.is_menu_button_displayed() and 
                self.is_main_content_displayed())
    
    def get_main_content_text(self) -> str:
        """
        Get text from main content area.
        
        Returns:
            str: Main content text
        """
        return self.get_text(self.MAIN_CONTENT)
    
    def wait_for_home_screen_load(self, timeout: int = 15):
        """
        Wait for home screen to fully load.
        
        Args:
            timeout (int): Maximum wait time
        """
        # Wait for key elements to be present
        self.find_element(self.APP_LOGO, timeout)
        self.find_element(self.MENU_BUTTON, timeout)
        self.find_element(self.MAIN_CONTENT, timeout)