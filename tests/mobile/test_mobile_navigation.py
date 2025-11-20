"""
Sample Mobile Test - App Navigation

This module contains sample mobile tests for app navigation.
"""

import pytest
import allure
from appium.webdriver.common.appiumby import AppiumBy

from framework.base_test import MobileTest
from page_objects.mobile.home_screen import HomeScreen
from page_objects.mobile.settings_screen import SettingsScreen


@allure.epic("Mobile Application Testing")
@allure.feature("Navigation")
class TestMobileNavigation(MobileTest):
    """Test class for mobile app navigation."""
    
    @pytest.fixture(autouse=True)
    def setup_test(self):
        """Setup for each test method."""
        self.start_mobile_driver("android", "android")
        self.environment = "development"
        
    @allure.story("Home Screen Navigation")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    @pytest.mark.mobile
    def test_home_screen_elements(self):
        """Test home screen elements are displayed."""
        
        with allure.step("Initialize home screen"):
            home_screen = HomeScreen(self.driver)
        
        with allure.step("Verify app logo is displayed"):
            assert home_screen.is_logo_displayed(), "App logo should be displayed"
        
        with allure.step("Verify navigation menu is accessible"):
            assert home_screen.is_menu_button_displayed(), "Menu button should be displayed"
        
        with allure.step("Verify main content area is visible"):
            assert home_screen.is_main_content_displayed(), "Main content should be displayed"
    
    @allure.story("Settings Navigation")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    @pytest.mark.mobile
    def test_navigate_to_settings(self):
        """Test navigation to settings screen."""
        
        with allure.step("Initialize home screen"):
            home_screen = HomeScreen(self.driver)
        
        with allure.step("Open navigation menu"):
            home_screen.open_menu()
        
        with allure.step("Navigate to settings"):
            home_screen.navigate_to_settings()
        
        with allure.step("Verify settings screen is displayed"):
            settings_screen = SettingsScreen(self.driver)
            assert settings_screen.is_settings_screen_displayed(), "Settings screen should be displayed"
    
    @allure.story("Search Functionality")
    @allure.severity(allure.severity_level.HIGH)
    @pytest.mark.regression
    @pytest.mark.mobile
    def test_search_functionality(self):
        """Test search functionality on mobile app."""
        
        with allure.step("Initialize home screen"):
            home_screen = HomeScreen(self.driver)
        
        with allure.step("Open search"):
            home_screen.open_search()
        
        with allure.step("Enter search term"):
            search_term = "test query"
            home_screen.enter_search_term(search_term)
        
        with allure.step("Execute search"):
            home_screen.execute_search()
        
        with allure.step("Verify search results are displayed"):
            assert home_screen.are_search_results_displayed(), "Search results should be displayed"
    
    @allure.story("Swipe Navigation")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.integration
    @pytest.mark.mobile
    def test_swipe_navigation(self):
        """Test swipe gestures for navigation."""
        
        with allure.step("Initialize home screen"):
            home_screen = HomeScreen(self.driver)
        
        with allure.step("Swipe to next page"):
            home_screen.swipe_to_next_page()
        
        with allure.step("Verify page changed"):
            # Add verification logic based on your app's behavior
            pass
        
        with allure.step("Swipe back to previous page"):
            home_screen.swipe_to_previous_page()
        
        with allure.step("Verify returned to original page"):
            assert home_screen.is_logo_displayed(), "Should return to home screen"
    
    @allure.story("Orientation Change")
    @allure.severity(allure.severity_level.LOW)
    @pytest.mark.integration
    @pytest.mark.mobile
    def test_orientation_change(self):
        """Test app behavior with orientation changes."""
        
        with allure.step("Initialize home screen in portrait"):
            home_screen = HomeScreen(self.driver)
            assert home_screen.is_logo_displayed(), "Home screen should be displayed"
        
        with allure.step("Rotate to landscape"):
            self.driver.orientation = "LANDSCAPE"
        
        with allure.step("Verify app layout in landscape"):
            # Wait for orientation change
            import time
            time.sleep(2)
            assert home_screen.is_logo_displayed(), "App should adapt to landscape mode"
        
        with allure.step("Rotate back to portrait"):
            self.driver.orientation = "PORTRAIT"
        
        with allure.step("Verify app layout in portrait"):
            time.sleep(2)
            assert home_screen.is_logo_displayed(), "App should adapt back to portrait mode"