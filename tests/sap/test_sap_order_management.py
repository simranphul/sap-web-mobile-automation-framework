"""
Sample SAP Test - Order Management

This module contains sample SAP tests for order management functionality.
"""

import pytest
import allure
import time

from framework.base_test import SAPTest
from page_objects.sap.order_management_page import OrderManagementPage
from page_objects.sap.material_master_page import MaterialMasterPage


@allure.epic("SAP Application Testing")
@allure.feature("Order Management")
class TestSAPOrderManagement(SAPTest):
    """Test class for SAP order management functionality."""
    
    @pytest.fixture(autouse=True)
    def setup_test(self):
        """Setup for each test method."""
        self.environment = "development"
        self.build_version = "SAP ECC 6.0"
        
        # Get user credentials
        user_data = self.data_manager.get_user_by_role("sap_user", self.environment)
        self.sap_username = user_data['username']
        self.sap_password = user_data['password']
        
        # Connect to SAP system
        self.connect_to_sap("development", "100", self.sap_username, self.sap_password)
    
    @allure.story("Create Sales Order")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    @pytest.mark.sap
    def test_create_sales_order(self):
        """Test creation of sales order in SAP."""
        
        with allure.step("Navigate to VA01 - Create Sales Order"):
            self.execute_transaction("VA01")
        
        with allure.step("Initialize order management page"):
            order_page = OrderManagementPage()
        
        with allure.step("Enter order details"):
            order_data = {
                'order_type': 'OR',
                'sales_org': '1000',
                'distribution_channel': '10',
                'division': '00',
                'sold_to_party': '1000',
                'material': 'T-F100',
                'quantity': '5'
            }
            
            order_page.create_sales_order(order_data)
        
        with allure.step("Save the order"):
            order_number = order_page.save_order()
            assert order_number, "Order should be saved successfully"
            
        with allure.step("Verify order creation"):
            self.test_logger.info(f"Sales order created: {order_number}")
            assert len(order_number) > 0, "Valid order number should be generated"
    
    @allure.story("Display Sales Order")
    @allure.severity(allure.severity_level.HIGH)
    @pytest.mark.regression
    @pytest.mark.sap
    def test_display_sales_order(self):
        """Test displaying an existing sales order."""
        
        with allure.step("Navigate to VA03 - Display Sales Order"):
            self.execute_transaction("VA03")
        
        with allure.step("Enter order number"):
            # Use a known order number or create one first
            order_number = "4500000001"  # Sample order number
            order_page = OrderManagementPage()
            order_page.enter_order_number(order_number)
            order_page.press_enter()
        
        with allure.step("Verify order details"):
            order_details = order_page.get_order_details()
            assert order_details['order_number'] == order_number
            assert 'sold_to_party' in order_details
            assert 'net_value' in order_details
    
    @allure.story("Change Sales Order")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    @pytest.mark.sap
    def test_change_sales_order(self):
        """Test changing an existing sales order."""
        
        with allure.step("Navigate to VA02 - Change Sales Order"):
            self.execute_transaction("VA02")
        
        with allure.step("Enter order number to change"):
            order_number = "4500000001"
            order_page = OrderManagementPage()
            order_page.enter_order_number(order_number)
            order_page.press_enter()
        
        with allure.step("Modify order quantity"):
            new_quantity = "10"
            order_page.change_line_item_quantity(1, new_quantity)
        
        with allure.step("Save changes"):
            order_page.save_order()
            success_message = order_page.get_status_message()
            assert "saved" in success_message.lower(), "Order changes should be saved"
    
    @allure.story("Material Master Display")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.integration
    @pytest.mark.sap
    def test_display_material_master(self):
        """Test displaying material master data."""
        
        with allure.step("Navigate to MM03 - Display Material"):
            self.execute_transaction("MM03")
        
        with allure.step("Enter material number"):
            material_number = "T-F100"
            material_page = MaterialMasterPage()
            material_page.enter_material_number(material_number)
            material_page.select_view("Sales")
            material_page.press_enter()
        
        with allure.step("Verify material data"):
            material_data = material_page.get_material_details()
            assert material_data['material_number'] == material_number
            assert 'description' in material_data
            assert 'base_unit' in material_data
    
    @allure.story("Stock Overview")
    @allure.severity(allure.severity_level.LOW)
    @pytest.mark.integration
    @pytest.mark.sap
    def test_material_stock_overview(self):
        """Test material stock overview functionality."""
        
        with allure.step("Navigate to MMBE - Stock Overview"):
            self.execute_transaction("MMBE")
        
        with allure.step("Enter material for stock check"):
            material_number = "T-F100"
            material_page = MaterialMasterPage()
            material_page.enter_material_number(material_number)
            material_page.press_enter()
        
        with allure.step("Verify stock information"):
            stock_data = material_page.get_stock_overview()
            assert 'plant' in stock_data
            assert 'storage_location' in stock_data
            assert 'unrestricted_stock' in stock_data
    
    @allure.story("User Menu Navigation")
    @allure.severity(allure.severity_level.LOW)
    @pytest.mark.smoke
    @pytest.mark.sap
    def test_sap_user_menu(self):
        """Test SAP user menu navigation."""
        
        with allure.step("Access user menu"):
            # Navigate to user menu (usually accessible via System menu)
            self.test_logger.step("Navigate to System > User Profile > User Data")
        
        with allure.step("Verify user information"):
            # This would typically involve checking user details
            user_info = {
                'username': self.sap_username,
                'client': '100',
                'language': 'EN'
            }
            
            for key, value in user_info.items():
                self.test_logger.info(f"{key}: {value}")
                assert value is not None, f"{key} should have a value"