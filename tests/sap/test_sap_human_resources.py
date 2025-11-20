"""
SAP Human Resources Tests

This module contains SAP HR (Human Resources) test cases.
"""

import pytest
import allure
from datetime import datetime, timedelta

from framework.base_test import SAPTest
from page_objects.sap.human_resources_page import HumanResourcesPage


@allure.epic("SAP Application Testing")
@allure.feature("Human Resources")
class TestSAPHumanResources(SAPTest):
    """Test class for SAP Human Resources functionality."""
    
    @pytest.fixture(autouse=True)
    def setup_test(self):
        """Setup for each test method."""
        self.environment = "development"
        self.build_version = "SAP ECC 6.0"
        
        # Get user credentials
        user_data = self.data_manager.get_user_by_role("sap_hr_user", self.environment)
        self.sap_username = user_data.get('username', 'HR_USER')
        self.sap_password = user_data.get('password', 'password')
        
        # Connect to SAP system
        self.connect_to_sap("development", "100", self.sap_username, self.sap_password)
    
    @allure.story("Employee Master Data")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    @pytest.mark.sap
    def test_create_employee_master(self):
        """Test employee master data creation (PA40)."""
        
        with allure.step("Navigate to PA40 - Personnel Actions"):
            self.execute_transaction("PA40")
        
        with allure.step("Initialize HR page"):
            hr_page = HumanResourcesPage()
        
        with allure.step("Prepare employee data"):
            employee_data = {
                'personnel_number': '12345678',
                'action_type': '01',  # Hiring
                'effective_date': '2024-01-15',
                'first_name': 'John',
                'last_name': 'Doe',
                'date_of_birth': '1990-05-15',
                'gender': 'M',
                'nationality': 'US',
                'personnel_area': '0001',
                'employee_group': '1',
                'employee_subgroup': '11',
                'organizational_unit': 'IT Department',
                'position': 'Software Developer',
                'job': 'Developer'
            }
        
        with allure.step("Create employee master data"):
            personnel_number = hr_page.create_employee(employee_data)
            assert personnel_number, "Employee should be created successfully"
            
        with allure.step("Verify employee creation"):
            self.test_logger.info(f"Employee created: {personnel_number}")
            assert len(personnel_number) == 8, "Personnel number should be 8 digits"
    
    @allure.story("Employee Information Display")
    @allure.severity(allure.severity_level.HIGH)
    @pytest.mark.regression
    @pytest.mark.sap
    def test_display_employee_info(self):
        """Test displaying employee information (PA20)."""
        
        with allure.step("Navigate to PA20 - Display HR Master Data"):
            self.execute_transaction("PA20")
        
        with allure.step("Initialize HR page"):
            hr_page = HumanResourcesPage()
        
        with allure.step("Display employee information"):
            personnel_number = "12345678"
            
            employee_info = hr_page.display_employee_info(personnel_number)
        
        with allure.step("Verify employee information"):
            assert employee_info['personnel_number'] == personnel_number
            assert 'first_name' in employee_info
            assert 'last_name' in employee_info
            assert 'organizational_unit' in employee_info
            assert 'position' in employee_info
    
    @allure.story("Time Management")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.integration
    @pytest.mark.sap
    def test_time_recording(self):
        """Test time recording (CAT2)."""
        
        with allure.step("Navigate to CAT2 - Time Sheet"):
            self.execute_transaction("CAT2")
        
        with allure.step("Initialize HR page"):
            hr_page = HumanResourcesPage()
        
        with allure.step("Record time data"):
            time_data = {
                'personnel_number': '12345678',
                'date': '2024-01-15',
                'hours': '8.00',
                'activity_type': 'Development',
                'work_order': 'WO001',
                'start_time': '09:00',
                'end_time': '17:00',
                'break_time': '1.00'
            }
            
            time_record_id = hr_page.record_time(time_data)
            assert time_record_id, "Time should be recorded successfully"
        
        with allure.step("Verify time recording"):
            self.test_logger.info(f"Time recorded: {time_record_id}")
            assert len(str(time_record_id)) > 0, "Valid time record ID should be generated"
    
    @allure.story("Leave Request")
    @allure.severity(allure.severity_level.HIGH)
    @pytest.mark.regression
    @pytest.mark.sap
    def test_leave_request(self):
        """Test leave request creation (PA30)."""
        
        with allure.step("Navigate to PA30 - Maintain HR Master Data"):
            self.execute_transaction("PA30")
        
        with allure.step("Initialize HR page"):
            hr_page = HumanResourcesPage()
        
        with allure.step("Prepare leave request"):
            leave_data = {
                'personnel_number': '12345678',
                'infotype': '2001',  # Absences
                'leave_type': '01',  # Annual leave
                'start_date': '2024-02-01',
                'end_date': '2024-02-05',
                'hours': '40.00',
                'reason': 'Vacation',
                'approval_required': True
            }
        
        with allure.step("Create leave request"):
            leave_request_id = hr_page.create_leave_request(leave_data)
            assert leave_request_id, "Leave request should be created successfully"
            
        with allure.step("Verify leave request"):
            self.test_logger.info(f"Leave request created: {leave_request_id}")
    
    @allure.story("Payroll Processing")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.integration
    @pytest.mark.sap
    def test_payroll_run(self):
        """Test payroll processing (PC00_M40_CALC)."""
        
        with allure.step("Navigate to Payroll"):
            self.execute_transaction("PC00_M40_CALC")
        
        with allure.step("Initialize HR page"):
            hr_page = HumanResourcesPage()
        
        with allure.step("Run payroll"):
            payroll_data = {
                'payroll_area': '01',
                'period': '01',
                'year': '2024',
                'personnel_numbers': ['12345678'],
                'run_type': 'Production'
            }
            
            payroll_results = hr_page.run_payroll(payroll_data)
        
        with allure.step("Verify payroll results"):
            assert payroll_results['status'] == 'Success'
            assert len(payroll_results['processed_employees']) > 0
            assert payroll_results['errors'] == 0
            
            self.test_logger.info(f"Payroll processed for {len(payroll_results['processed_employees'])} employees")
    
    @allure.story("Employee Benefits")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    @pytest.mark.sap
    def test_employee_benefits(self):
        """Test employee benefits management (PA30 - IT0167)."""
        
        with allure.step("Navigate to PA30 - Maintain HR Master Data"):
            self.execute_transaction("PA30")
        
        with allure.step("Initialize HR page"):
            hr_page = HumanResourcesPage()
        
        with allure.step("Maintain benefits data"):
            benefits_data = {
                'personnel_number': '12345678',
                'infotype': '0167',  # Health Plans
                'plan_type': 'Medical',
                'provider': 'HealthCorp',
                'coverage_level': 'Family',
                'effective_date': '2024-01-15',
                'monthly_premium': '500.00',
                'employee_contribution': '150.00'
            }
            
            benefits_id = hr_page.maintain_benefits(benefits_data)
            assert benefits_id, "Benefits should be maintained successfully"
        
        with allure.step("Verify benefits setup"):
            self.test_logger.info(f"Benefits maintained: {benefits_id}")
    
    @allure.story("Performance Management")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.integration
    @pytest.mark.sap
    def test_performance_appraisal(self):
        """Test performance appraisal (PA63)."""
        
        with allure.step("Navigate to PA63 - Appraisal"):
            self.execute_transaction("PA63")
        
        with allure.step("Initialize HR page"):
            hr_page = HumanResourcesPage()
        
        with allure.step("Create performance appraisal"):
            appraisal_data = {
                'personnel_number': '12345678',
                'appraisal_period': '2023',
                'appraiser': 'MANAGER01',
                'ratings': {
                    'technical_skills': '4',
                    'communication': '5',
                    'teamwork': '4',
                    'leadership': '3',
                    'overall': '4'
                },
                'goals_achievement': '85',
                'development_areas': 'Leadership skills, Project management',
                'comments': 'Good performance overall'
            }
            
            appraisal_id = hr_page.create_appraisal(appraisal_data)
            assert appraisal_id, "Appraisal should be created successfully"
        
        with allure.step("Verify appraisal creation"):
            self.test_logger.info(f"Performance appraisal created: {appraisal_id}")
    
    @allure.story("Training Management")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    @pytest.mark.sap
    def test_training_booking(self):
        """Test training booking (LSO_PSV1)."""
        
        with allure.step("Navigate to training management"):
            self.execute_transaction("LSO_PSV1")
        
        with allure.step("Initialize HR page"):
            hr_page = HumanResourcesPage()
        
        with allure.step("Book training"):
            training_data = {
                'personnel_number': '12345678',
                'training_course': 'SAP_101',
                'training_date': '2024-03-15',
                'duration_hours': '16',
                'location': 'Training Center A',
                'instructor': 'TRAINER01',
                'cost_center': 'CC001',
                'training_cost': '1500.00'
            }
            
            booking_id = hr_page.book_training(training_data)
            assert booking_id, "Training should be booked successfully"
        
        with allure.step("Verify training booking"):
            self.test_logger.info(f"Training booked: {booking_id}")
    
    @allure.story("Organizational Management")
    @allure.severity(allure.severity_level.HIGH)
    @pytest.mark.integration
    @pytest.mark.sap
    def test_organizational_structure(self):
        """Test organizational structure maintenance (PPOM)."""
        
        with allure.step("Navigate to PPOM - Org Structure"):
            self.execute_transaction("PPOM")
        
        with allure.step("Initialize HR page"):
            hr_page = HumanResourcesPage()
        
        with allure.step("Maintain organizational unit"):
            org_data = {
                'object_type': 'O',  # Organizational unit
                'object_id': 'IT_DEPT',
                'name': 'Information Technology',
                'abbreviation': 'IT',
                'manager': '12345678',
                'cost_center': 'CC_IT',
                'valid_from': '2024-01-01',
                'valid_to': '9999-12-31'
            }
            
            org_unit_id = hr_page.maintain_org_unit(org_data)
            assert org_unit_id, "Organizational unit should be maintained successfully"
        
        with allure.step("Verify org unit creation"):
            self.test_logger.info(f"Organizational unit created: {org_unit_id}")
    
    @allure.story("Employee Termination")
    @allure.severity(allure.severity_level.HIGH)
    @pytest.mark.integration
    @pytest.mark.sap
    def test_employee_termination(self):
        """Test employee termination process (PA40)."""
        
        with allure.step("Navigate to PA40 - Personnel Actions"):
            self.execute_transaction("PA40")
        
        with allure.step("Initialize HR page"):
            hr_page = HumanResourcesPage()
        
        with allure.step("Process termination"):
            termination_data = {
                'personnel_number': '12345678',
                'action_type': '02',  # Termination
                'effective_date': '2024-12-31',
                'termination_reason': '01',  # Voluntary
                'last_working_day': '2024-12-30',
                'notice_period': '30',
                'final_settlement': True
            }
            
            termination_id = hr_page.process_termination(termination_data)
            assert termination_id, "Termination should be processed successfully"
        
        with allure.step("Verify termination processing"):
            self.test_logger.info(f"Employee termination processed: {termination_id}")
            
            # Verify employee status is updated
            employee_info = hr_page.display_employee_info('12345678')
            assert 'termination_date' in employee_info
            assert employee_info['status'] == 'Terminated'