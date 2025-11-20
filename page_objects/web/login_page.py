"""
Login Page Object

Page object model for the login page.
"""

from selenium.webdriver.common.by import By
from page_objects.base_page import BasePage


class LoginPage(BasePage):
    """Page object for login page."""
    
    # Locators
    USERNAME_FIELD = (By.ID, "username")
    PASSWORD_FIELD = (By.ID, "password")
    LOGIN_BUTTON = (By.ID, "login-button")
    REMEMBER_ME_CHECKBOX = (By.ID, "remember-me")
    ERROR_MESSAGE = (By.CLASS_NAME, "error-message")
    USERNAME_ERROR = (By.ID, "username-error")
    PASSWORD_ERROR = (By.ID, "password-error")
    FORGOT_PASSWORD_LINK = (By.LINK_TEXT, "Forgot Password?")
    
    def __init__(self, driver):
        """Initialize login page."""
        super().__init__(driver)
        self.wait_for_page_load()
    
    def enter_username(self, username: str):
        """
        Enter username in the username field.
        
        Args:
            username (str): Username to enter
        """
        self.send_keys(self.USERNAME_FIELD, username)
    
    def enter_password(self, password: str):
        """
        Enter password in the password field.
        
        Args:
            password (str): Password to enter
        """
        self.send_keys(self.PASSWORD_FIELD, password)
    
    def click_login_button(self):
        """Click the login button."""
        self.click(self.LOGIN_BUTTON)
    
    def check_remember_me(self):
        """Check the remember me checkbox."""
        if not self.is_remember_me_checked():
            self.click(self.REMEMBER_ME_CHECKBOX)
    
    def uncheck_remember_me(self):
        """Uncheck the remember me checkbox."""
        if self.is_remember_me_checked():
            self.click(self.REMEMBER_ME_CHECKBOX)
    
    def is_remember_me_checked(self) -> bool:
        """
        Check if remember me checkbox is checked.
        
        Returns:
            bool: True if checked, False otherwise
        """
        element = self.find_element(self.REMEMBER_ME_CHECKBOX)
        return element.is_selected()
    
    def get_error_message(self) -> str:
        """
        Get the general error message.
        
        Returns:
            str: Error message text
        """
        return self.get_text(self.ERROR_MESSAGE)
    
    def get_username_error(self) -> str:
        """
        Get the username field error message.
        
        Returns:
            str: Username error message
        """
        return self.get_text(self.USERNAME_ERROR)
    
    def get_password_error(self) -> str:
        """
        Get the password field error message.
        
        Returns:
            str: Password error message
        """
        return self.get_text(self.PASSWORD_ERROR)
    
    def click_forgot_password(self):
        """Click the forgot password link."""
        self.click(self.FORGOT_PASSWORD_LINK)
    
    def login(self, username: str, password: str, remember_me: bool = False):
        """
        Perform complete login operation.
        
        Args:
            username (str): Username
            password (str): Password
            remember_me (bool): Whether to check remember me
        """
        self.enter_username(username)
        self.enter_password(password)
        
        if remember_me:
            self.check_remember_me()
        
        self.click_login_button()
    
    def is_login_page_displayed(self) -> bool:
        """
        Check if login page is displayed.
        
        Returns:
            bool: True if login page is displayed
        """
        return (self.is_element_present(self.USERNAME_FIELD) and 
                self.is_element_present(self.PASSWORD_FIELD) and
                self.is_element_present(self.LOGIN_BUTTON))
    
    def clear_all_fields(self):
        """Clear all input fields."""
        self.send_keys(self.USERNAME_FIELD, "", clear_first=True)
        self.send_keys(self.PASSWORD_FIELD, "", clear_first=True)