"""
Sample Web Test - Login Functionality

This module contains sample web tests for login functionality.
"""

import pytest
import allure
from selenium.webdriver.common.by import By

from framework.base_test import WebTest
from page_objects.web.login_page import LoginPage
from page_objects.web.home_page import HomePage


@allure.epic("Web Application Testing")
@allure.feature("Authentication")
class TestLogin(WebTest):
    """Test class for login functionality."""
    
    @pytest.fixture(autouse=True)
    def setup_test(self):
        """Setup for each test method."""
        self.start_browser("chrome", "local")
        self.environment = "development"
        self.build_version = "v1.0.0"
        
        # Load test data
        self.test_data = self.data_manager.load_user_data(self.environment)
    
    @allure.story("Successful Login")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    @pytest.mark.web
    def test_successful_login(self):
        """Test successful login with valid credentials."""
        
        with allure.step("Navigate to login page"):
            self.navigate_to("https://example.com/login")
        
        with allure.step("Get user credentials"):
            user = self.data_manager.get_user_by_role("user", self.environment)
            username = user['username']
            password = user['password']
        
        with allure.step("Initialize page objects"):
            login_page = LoginPage(self.driver)
            home_page = HomePage(self.driver)
        
        with allure.step(f"Enter username: {username}"):
            login_page.enter_username(username)
        
        with allure.step("Enter password"):
            login_page.enter_password(password)
        
        with allure.step("Click login button"):
            login_page.click_login_button()
        
        with allure.step("Verify successful login"):
            assert home_page.is_user_logged_in(), "User should be logged in"
            
        with allure.step("Verify welcome message is displayed"):
            welcome_message = home_page.get_welcome_message()
            assert "Welcome" in welcome_message, f"Expected welcome message, got: {welcome_message}"
    
    @allure.story("Failed Login")
    @allure.severity(allure.severity_level.HIGH)
    @pytest.mark.regression
    @pytest.mark.web
    def test_failed_login_invalid_credentials(self):
        """Test login failure with invalid credentials."""
        
        with allure.step("Navigate to login page"):
            self.navigate_to("https://example.com/login")
        
        with allure.step("Initialize page objects"):
            login_page = LoginPage(self.driver)
        
        with allure.step("Enter invalid username"):
            login_page.enter_username("invalid_user")
        
        with allure.step("Enter invalid password"):
            login_page.enter_password("invalid_password")
        
        with allure.step("Click login button"):
            login_page.click_login_button()
        
        with allure.step("Verify error message is displayed"):
            error_message = login_page.get_error_message()
            assert "Invalid credentials" in error_message, f"Expected error message, got: {error_message}"
    
    @allure.story("Empty Fields Validation")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    @pytest.mark.web
    def test_empty_username_validation(self):
        """Test validation when username field is empty."""
        
        with allure.step("Navigate to login page"):
            self.navigate_to("https://example.com/login")
        
        with allure.step("Initialize page objects"):
            login_page = LoginPage(self.driver)
        
        with allure.step("Leave username empty and enter password"):
            login_page.enter_password("password123")
        
        with allure.step("Click login button"):
            login_page.click_login_button()
        
        with allure.step("Verify username required message"):
            error_message = login_page.get_username_error()
            assert "Username is required" in error_message, f"Expected validation message, got: {error_message}"
    
    @allure.story("Password Field Validation")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    @pytest.mark.web
    def test_empty_password_validation(self):
        """Test validation when password field is empty."""
        
        with allure.step("Navigate to login page"):
            self.navigate_to("https://example.com/login")
        
        with allure.step("Initialize page objects"):
            login_page = LoginPage(self.driver)
        
        with allure.step("Enter username and leave password empty"):
            login_page.enter_username("testuser")
        
        with allure.step("Click login button"):
            login_page.click_login_button()
        
        with allure.step("Verify password required message"):
            error_message = login_page.get_password_error()
            assert "Password is required" in error_message, f"Expected validation message, got: {error_message}"
    
    @allure.story("Remember Me Functionality")
    @allure.severity(allure.severity_level.LOW)
    @pytest.mark.integration
    @pytest.mark.web
    def test_remember_me_functionality(self):
        """Test remember me checkbox functionality."""
        
        with allure.step("Navigate to login page"):
            self.navigate_to("https://example.com/login")
        
        with allure.step("Get user credentials"):
            user = self.data_manager.get_user_by_role("user", self.environment)
        
        with allure.step("Initialize page objects"):
            login_page = LoginPage(self.driver)
            home_page = HomePage(self.driver)
        
        with allure.step("Enter credentials"):
            login_page.enter_username(user['username'])
            login_page.enter_password(user['password'])
        
        with allure.step("Check remember me checkbox"):
            login_page.check_remember_me()
        
        with allure.step("Click login button"):
            login_page.click_login_button()
        
        with allure.step("Verify login successful"):
            assert home_page.is_user_logged_in(), "User should be logged in"
        
        with allure.step("Logout and verify remember me cookie"):
            home_page.logout()
            # Additional verification for remember me functionality would go here