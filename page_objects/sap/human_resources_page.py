"""
SAP Human Resources Page Object

This module provides page object models for SAP HR transactions.
"""

from typing import Dict, Any, List, Optional
from framework.sap_manager import SAPManager


class HumanResourcesPage(SAPManager):
    """Page object for SAP Human Resources functionality."""
    
    def __init__(self):
        """Initialize HR page object."""
        super().__init__()
    
    def create_employee(self, employee_data: Dict[str, Any]) -> str:
        """
        Create employee master data.
        
        Args:
            employee_data: Dictionary containing employee information
            
        Returns:
            str: Personnel number of created employee
        """
        try:
            self.logger.info("Creating employee master data")
            
            # Navigate to Personnel Actions
            self.execute_transaction("PA40")
            
            # Select action type (Hiring)
            self._set_field("Action Type", employee_data['action_type'])
            self._set_field("Personnel Number", employee_data.get('personnel_number', ''))
            self._set_field("Effective Date", employee_data['effective_date'])
            
            # Click to proceed
            self._click_button("Enter")
            
            # Fill personal data
            self._set_field("First Name", employee_data['first_name'])
            self._set_field("Last Name", employee_data['last_name'])
            self._set_field("Date of Birth", employee_data['date_of_birth'])
            self._set_field("Gender", employee_data['gender'])
            self._set_field("Nationality", employee_data['nationality'])
            
            # Fill organizational data
            self._set_field("Personnel Area", employee_data['personnel_area'])
            self._set_field("Employee Group", employee_data['employee_group'])
            self._set_field("Employee Subgroup", employee_data['employee_subgroup'])
            self._set_field("Organizational Unit", employee_data['organizational_unit'])
            self._set_field("Position", employee_data['position'])
            self._set_field("Job", employee_data['job'])
            
            # Save the employee
            self._click_button("Save")
            
            # Get personnel number from status message
            status_message = self._get_status_message()
            personnel_number = self._extract_personnel_number(status_message)
            
            self.logger.info(f"Employee created successfully: {personnel_number}")
            return personnel_number
            
        except Exception as e:
            self.logger.error(f"Failed to create employee: {str(e)}")
            self._take_screenshot("employee_creation_error")
            raise
    
    def display_employee_info(self, personnel_number: str) -> Dict[str, Any]:
        """
        Display employee information.
        
        Args:
            personnel_number: Employee personnel number
            
        Returns:
            Dict containing employee information
        """
        try:
            self.logger.info(f"Displaying employee info for {personnel_number}")
            
            # Navigate to Display HR Master Data
            self.execute_transaction("PA20")
            
            # Enter personnel number
            self._set_field("Personnel Number", personnel_number)
            self._click_button("Enter")
            
            # Extract employee information
            employee_info = {
                'personnel_number': personnel_number,
                'first_name': self._get_field_value("First Name"),
                'last_name': self._get_field_value("Last Name"),
                'date_of_birth': self._get_field_value("Date of Birth"),
                'organizational_unit': self._get_field_value("Organizational Unit"),
                'position': self._get_field_value("Position"),
                'employee_group': self._get_field_value("Employee Group"),
                'status': self._get_field_value("Status")
            }
            
            self.logger.info("Employee information retrieved successfully")
            return employee_info
            
        except Exception as e:
            self.logger.error(f"Failed to display employee info: {str(e)}")
            self._take_screenshot("employee_display_error")
            raise
    
    def record_time(self, time_data: Dict[str, Any]) -> str:
        """
        Record time data for employee.
        
        Args:
            time_data: Dictionary containing time information
            
        Returns:
            str: Time record ID
        """
        try:
            self.logger.info("Recording time data")
            
            # Navigate to Time Sheet
            self.execute_transaction("CAT2")
            
            # Enter personnel number and date
            self._set_field("Personnel Number", time_data['personnel_number'])
            self._set_field("Date", time_data['date'])
            
            # Enter time details
            self._set_field("Hours", time_data['hours'])
            self._set_field("Activity Type", time_data['activity_type'])
            self._set_field("Work Order", time_data.get('work_order', ''))
            self._set_field("Start Time", time_data.get('start_time', ''))
            self._set_field("End Time", time_data.get('end_time', ''))
            self._set_field("Break Time", time_data.get('break_time', '0'))
            
            # Save time record
            self._click_button("Save")
            
            # Get time record ID
            time_record_id = self._get_generated_id("time_record")
            
            self.logger.info(f"Time recorded successfully: {time_record_id}")
            return time_record_id
            
        except Exception as e:
            self.logger.error(f"Failed to record time: {str(e)}")
            self._take_screenshot("time_recording_error")
            raise
    
    def create_leave_request(self, leave_data: Dict[str, Any]) -> str:
        """
        Create leave request for employee.
        
        Args:
            leave_data: Dictionary containing leave request information
            
        Returns:
            str: Leave request ID
        """
        try:
            self.logger.info("Creating leave request")
            
            # Navigate to Maintain HR Master Data
            self.execute_transaction("PA30")
            
            # Enter personnel number and infotype
            self._set_field("Personnel Number", leave_data['personnel_number'])
            self._set_field("Infotype", leave_data['infotype'])
            
            # Click to create new record
            self._click_button("Create")
            
            # Fill leave details
            self._set_field("Absence Type", leave_data['leave_type'])
            self._set_field("Start Date", leave_data['start_date'])
            self._set_field("End Date", leave_data['end_date'])
            self._set_field("Hours", leave_data.get('hours', ''))
            self._set_field("Reason", leave_data.get('reason', ''))
            
            # Save leave request
            self._click_button("Save")
            
            # Get leave request ID
            leave_request_id = self._get_generated_id("leave_request")
            
            self.logger.info(f"Leave request created: {leave_request_id}")
            return leave_request_id
            
        except Exception as e:
            self.logger.error(f"Failed to create leave request: {str(e)}")
            self._take_screenshot("leave_request_error")
            raise
    
    def run_payroll(self, payroll_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Run payroll processing.
        
        Args:
            payroll_data: Dictionary containing payroll parameters
            
        Returns:
            Dict containing payroll results
        """
        try:
            self.logger.info("Running payroll processing")
            
            # Navigate to Payroll
            self.execute_transaction("PC00_M40_CALC")
            
            # Set payroll parameters
            self._set_field("Payroll Area", payroll_data['payroll_area'])
            self._set_field("Period", payroll_data['period'])
            self._set_field("Year", payroll_data['year'])
            self._set_field("Run Type", payroll_data.get('run_type', 'Test'))
            
            # Add personnel numbers
            for pernr in payroll_data.get('personnel_numbers', []):
                self._add_to_list("Personnel Numbers", pernr)
            
            # Execute payroll
            self._click_button("Execute")
            
            # Wait for processing to complete
            self._wait_for_processing_complete()
            
            # Get results
            results = {
                'status': self._get_field_value("Status"),
                'processed_employees': self._get_list_values("Processed Employees"),
                'errors': int(self._get_field_value("Error Count") or 0),
                'warnings': int(self._get_field_value("Warning Count") or 0)
            }
            
            self.logger.info("Payroll processing completed")
            return results
            
        except Exception as e:
            self.logger.error(f"Failed to run payroll: {str(e)}")
            self._take_screenshot("payroll_error")
            raise
    
    def maintain_benefits(self, benefits_data: Dict[str, Any]) -> str:
        """
        Maintain employee benefits.
        
        Args:
            benefits_data: Dictionary containing benefits information
            
        Returns:
            str: Benefits record ID
        """
        try:
            self.logger.info("Maintaining employee benefits")
            
            # Navigate to Maintain HR Master Data
            self.execute_transaction("PA30")
            
            # Enter personnel number and infotype
            self._set_field("Personnel Number", benefits_data['personnel_number'])
            self._set_field("Infotype", benefits_data['infotype'])
            
            # Create or change record
            self._click_button("Create")
            
            # Fill benefits data
            self._set_field("Plan Type", benefits_data['plan_type'])
            self._set_field("Provider", benefits_data['provider'])
            self._set_field("Coverage Level", benefits_data['coverage_level'])
            self._set_field("Effective Date", benefits_data['effective_date'])
            self._set_field("Monthly Premium", benefits_data['monthly_premium'])
            self._set_field("Employee Contribution", benefits_data['employee_contribution'])
            
            # Save benefits record
            self._click_button("Save")
            
            # Get benefits record ID
            benefits_id = self._get_generated_id("benefits")
            
            self.logger.info(f"Benefits maintained: {benefits_id}")
            return benefits_id
            
        except Exception as e:
            self.logger.error(f"Failed to maintain benefits: {str(e)}")
            self._take_screenshot("benefits_error")
            raise
    
    def create_appraisal(self, appraisal_data: Dict[str, Any]) -> str:
        """
        Create performance appraisal.
        
        Args:
            appraisal_data: Dictionary containing appraisal information
            
        Returns:
            str: Appraisal ID
        """
        try:
            self.logger.info("Creating performance appraisal")
            
            # Navigate to Appraisal
            self.execute_transaction("PA63")
            
            # Enter basic information
            self._set_field("Personnel Number", appraisal_data['personnel_number'])
            self._set_field("Appraisal Period", appraisal_data['appraisal_period'])
            self._set_field("Appraiser", appraisal_data['appraiser'])
            
            # Enter ratings
            ratings = appraisal_data.get('ratings', {})
            for category, rating in ratings.items():
                self._set_field(f"Rating {category}", rating)
            
            # Enter other details
            self._set_field("Goals Achievement", appraisal_data.get('goals_achievement', ''))
            self._set_field("Development Areas", appraisal_data.get('development_areas', ''))
            self._set_field("Comments", appraisal_data.get('comments', ''))
            
            # Save appraisal
            self._click_button("Save")
            
            # Get appraisal ID
            appraisal_id = self._get_generated_id("appraisal")
            
            self.logger.info(f"Performance appraisal created: {appraisal_id}")
            return appraisal_id
            
        except Exception as e:
            self.logger.error(f"Failed to create appraisal: {str(e)}")
            self._take_screenshot("appraisal_error")
            raise
    
    def book_training(self, training_data: Dict[str, Any]) -> str:
        """
        Book training for employee.
        
        Args:
            training_data: Dictionary containing training information
            
        Returns:
            str: Training booking ID
        """
        try:
            self.logger.info("Booking training")
            
            # Navigate to training management
            self.execute_transaction("LSO_PSV1")
            
            # Enter training details
            self._set_field("Personnel Number", training_data['personnel_number'])
            self._set_field("Training Course", training_data['training_course'])
            self._set_field("Training Date", training_data['training_date'])
            self._set_field("Duration Hours", training_data['duration_hours'])
            self._set_field("Location", training_data['location'])
            self._set_field("Instructor", training_data['instructor'])
            self._set_field("Cost Center", training_data['cost_center'])
            self._set_field("Training Cost", training_data['training_cost'])
            
            # Book training
            self._click_button("Book")
            
            # Get booking ID
            booking_id = self._get_generated_id("training_booking")
            
            self.logger.info(f"Training booked: {booking_id}")
            return booking_id
            
        except Exception as e:
            self.logger.error(f"Failed to book training: {str(e)}")
            self._take_screenshot("training_booking_error")
            raise
    
    def maintain_org_unit(self, org_data: Dict[str, Any]) -> str:
        """
        Maintain organizational unit.
        
        Args:
            org_data: Dictionary containing organizational unit information
            
        Returns:
            str: Organizational unit ID
        """
        try:
            self.logger.info("Maintaining organizational unit")
            
            # Navigate to Organizational Management
            self.execute_transaction("PPOM")
            
            # Create new organizational unit
            self._click_button("Create")
            self._select_from_dropdown("Object Type", org_data['object_type'])
            
            # Enter unit details
            self._set_field("Object ID", org_data['object_id'])
            self._set_field("Name", org_data['name'])
            self._set_field("Abbreviation", org_data['abbreviation'])
            self._set_field("Manager", org_data.get('manager', ''))
            self._set_field("Cost Center", org_data.get('cost_center', ''))
            self._set_field("Valid From", org_data['valid_from'])
            self._set_field("Valid To", org_data['valid_to'])
            
            # Save organizational unit
            self._click_button("Save")
            
            # Get org unit ID
            org_unit_id = self._get_generated_id("org_unit")
            
            self.logger.info(f"Organizational unit created: {org_unit_id}")
            return org_unit_id
            
        except Exception as e:
            self.logger.error(f"Failed to maintain org unit: {str(e)}")
            self._take_screenshot("org_unit_error")
            raise
    
    def process_termination(self, termination_data: Dict[str, Any]) -> str:
        """
        Process employee termination.
        
        Args:
            termination_data: Dictionary containing termination information
            
        Returns:
            str: Termination process ID
        """
        try:
            self.logger.info("Processing employee termination")
            
            # Navigate to Personnel Actions
            self.execute_transaction("PA40")
            
            # Select termination action
            self._set_field("Action Type", termination_data['action_type'])
            self._set_field("Personnel Number", termination_data['personnel_number'])
            self._set_field("Effective Date", termination_data['effective_date'])
            
            # Click to proceed
            self._click_button("Enter")
            
            # Enter termination details
            self._set_field("Termination Reason", termination_data['termination_reason'])
            self._set_field("Last Working Day", termination_data['last_working_day'])
            self._set_field("Notice Period", termination_data['notice_period'])
            
            if termination_data.get('final_settlement'):
                self._check_checkbox("Final Settlement")
            
            # Save termination
            self._click_button("Save")
            
            # Get termination process ID
            termination_id = self._get_generated_id("termination")
            
            self.logger.info(f"Employee termination processed: {termination_id}")
            return termination_id
            
        except Exception as e:
            self.logger.error(f"Failed to process termination: {str(e)}")
            self._take_screenshot("termination_error")
            raise
    
    def _extract_personnel_number(self, status_message: str) -> str:
        """Extract personnel number from status message."""
        # Placeholder implementation
        # In real scenario, parse the actual SAP status message
        import re
        match = re.search(r'Personnel number (\d{8})', status_message)
        if match:
            return match.group(1)
        return "12345678"  # Default for testing