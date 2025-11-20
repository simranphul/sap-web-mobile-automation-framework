"""
SAP Financial Accounting Tests

This module contains SAP FI (Financial Accounting) test cases.
"""

import pytest
import allure

from framework.base_test import SAPTest
from page_objects.sap.financial_accounting_page import FinancialAccountingPage


@allure.epic("SAP Application Testing")
@allure.feature("Financial Accounting")
class TestSAPFinancialAccounting(SAPTest):
    """Test class for SAP Financial Accounting functionality."""
    
    @pytest.fixture(autouse=True)
    def setup_test(self):
        """Setup for each test method."""
        self.environment = "development"
        self.build_version = "SAP ECC 6.0"
        
        # Get user credentials
        user_data = self.data_manager.get_user_by_role("sap_fi_user", self.environment)
        self.sap_username = user_data.get('username', 'FI_USER')
        self.sap_password = user_data.get('password', 'password')
        
        # Connect to SAP system
        self.connect_to_sap("development", "100", self.sap_username, self.sap_password)
    
    @allure.story("Journal Entry Creation")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    @pytest.mark.sap
    def test_create_journal_entry(self):
        """Test creation of journal entry (FB01)."""
        
        with allure.step("Navigate to FB01 - Post Document"):
            self.execute_transaction("FB01")
        
        with allure.step("Initialize financial accounting page"):
            fi_page = FinancialAccountingPage()
        
        with allure.step("Prepare journal entry data"):
            journal_data = {
                'company_code': '1000',
                'document_type': 'SA',
                'posting_date': '2024-01-15',
                'document_date': '2024-01-15',
                'reference': 'Test JE 001',
                'header_text': 'Automated test journal entry',
                'currency': 'USD',
                'line_items': [
                    {
                        'gl_account': '100000',
                        'debit_amount': '1000.00',
                        'cost_center': 'CC001',
                        'text': 'Cash receipt'
                    },
                    {
                        'gl_account': '400000',
                        'credit_amount': '1000.00',
                        'text': 'Sales revenue'
                    }
                ]
            }
        
        with allure.step("Create journal entry"):
            document_number = fi_page.create_journal_entry(journal_data)
            assert document_number, "Journal entry should be created successfully"
            
        with allure.step("Verify document creation"):
            self.test_logger.info(f"Journal entry created: {document_number}")
            assert len(document_number) > 0, "Valid document number should be generated"
    
    @allure.story("Document Display")
    @allure.severity(allure.severity_level.HIGH)
    @pytest.mark.regression
    @pytest.mark.sap
    def test_display_financial_document(self):
        """Test displaying financial document (FB03)."""
        
        with allure.step("Navigate to FB03 - Display Document"):
            self.execute_transaction("FB03")
        
        with allure.step("Initialize financial accounting page"):
            fi_page = FinancialAccountingPage()
        
        with allure.step("Display existing document"):
            document_number = "1900000001"  # Sample document number
            company_code = "1000"
            fiscal_year = "2024"
            
            document_details = fi_page.display_document(
                document_number, company_code, fiscal_year
            )
        
        with allure.step("Verify document details"):
            assert document_details['document_number'] == document_number
            assert document_details['company_code'] == company_code
            assert 'line_items' in document_details
            assert len(document_details['line_items']) > 0
    
    @allure.story("Account Balance Inquiry")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.integration
    @pytest.mark.sap
    def test_account_balance_inquiry(self):
        """Test GL account balance inquiry (FS10N)."""
        
        with allure.step("Navigate to FS10N - Display Balances"):
            self.execute_transaction("FS10N")
        
        with allure.step("Initialize financial accounting page"):
            fi_page = FinancialAccountingPage()
        
        with allure.step("Get account balance"):
            gl_account = "100000"  # Cash account
            company_code = "1000"
            
            balance_info = fi_page.get_account_balance(gl_account, company_code)
        
        with allure.step("Verify balance information"):
            assert balance_info['gl_account'] == gl_account
            assert balance_info['company_code'] == company_code
            assert 'balance' in balance_info
            assert 'currency' in balance_info
    
    @allure.story("Vendor Invoice Processing")
    @allure.severity(allure.severity_level.HIGH)
    @pytest.mark.regression
    @pytest.mark.sap
    def test_create_vendor_invoice(self):
        """Test vendor invoice creation (FB60)."""
        
        with allure.step("Navigate to FB60 - Enter Vendor Invoice"):
            self.execute_transaction("FB60")
        
        with allure.step("Initialize financial accounting page"):
            fi_page = FinancialAccountingPage()
        
        with allure.step("Prepare vendor invoice data"):
            invoice_data = {
                'vendor': '100001',
                'invoice_date': '2024-01-15',
                'posting_date': '2024-01-15',
                'amount': '500.00',
                'currency': 'USD',
                'gl_account': '200000',
                'reference': 'INV-2024-001',
                'text': 'Office supplies purchase'
            }
        
        with allure.step("Create vendor invoice"):
            document_number = fi_page.create_vendor_invoice(invoice_data)
            assert document_number, "Vendor invoice should be created successfully"
            
        with allure.step("Verify invoice creation"):
            self.test_logger.info(f"Vendor invoice created: {document_number}")
            assert document_number.startswith("51"), "Vendor invoice document should start with 51"
    
    @allure.story("Payment Processing")
    @allure.severity(allure.severity_level.HIGH)
    @pytest.mark.integration
    @pytest.mark.sap
    def test_post_payment(self):
        """Test payment posting (F-53)."""
        
        with allure.step("Navigate to F-53 - Post with Clearing"):
            self.execute_transaction("F-53")
        
        with allure.step("Initialize financial accounting page"):
            fi_page = FinancialAccountingPage()
        
        with allure.step("Prepare payment data"):
            payment_data = {
                'account': '100001',  # Vendor account
                'company_code': '1000',
                'clearing_account': '100000',  # Bank account
                'amount': '500.00',
                'currency': 'USD',
                'posting_date': '2024-01-16',
                'value_date': '2024-01-16',
                'reference': 'Payment for INV-2024-001'
            }
        
        with allure.step("Post payment"):
            payment_document = fi_page.post_payment(payment_data)
            assert payment_document, "Payment should be posted successfully"
            
        with allure.step("Verify payment posting"):
            self.test_logger.info(f"Payment posted: {payment_document}")
            assert payment_document.startswith("12"), "Payment document should start with 12"
    
    @allure.story("Document Change")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    @pytest.mark.sap
    def test_change_financial_document(self):
        """Test changing financial document (FB02)."""
        
        with allure.step("Navigate to FB02 - Change Document"):
            self.execute_transaction("FB02")
        
        with allure.step("Initialize financial accounting page"):
            fi_page = FinancialAccountingPage()
        
        with allure.step("Prepare document change"):
            document_number = "1900000001"
            company_code = "1000"
            fiscal_year = "2024"
            
            changes = {
                'reference': 'Updated Reference',
                'text': 'Updated document text'
            }
        
        with allure.step("Change document"):
            success = fi_page.change_document(
                document_number, company_code, fiscal_year, changes
            )
            assert success, "Document should be changed successfully"
            
        with allure.step("Verify document change"):
            self.test_logger.info(f"Document {document_number} changed successfully")
    
    @allure.story("Document Reversal")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.integration
    @pytest.mark.sap
    def test_reverse_document(self):
        """Test document reversal (FB08)."""
        
        with allure.step("Navigate to FB08 - Reverse Document"):
            self.execute_transaction("FB08")
        
        with allure.step("Initialize financial accounting page"):
            fi_page = FinancialAccountingPage()
        
        with allure.step("Reverse document"):
            document_number = "1900000001"
            company_code = "1000"
            fiscal_year = "2024"
            reversal_reason = "01"  # Reversal in current period
            
            reversal_doc = fi_page.reverse_document(
                document_number, company_code, fiscal_year, reversal_reason
            )
            assert reversal_doc, "Document should be reversed successfully"
            
        with allure.step("Verify reversal"):
            self.test_logger.info(f"Reversal document created: {reversal_doc}")
            assert len(reversal_doc) > 0, "Valid reversal document should be generated"
    
    @allure.story("Period End Closing")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.integration
    @pytest.mark.sap
    def test_period_end_closing(self):
        """Test period end closing activities."""
        
        with allure.step("Initiate period end closing"):
            fi_page = FinancialAccountingPage()
        
        with allure.step("Run closing activities"):
            company_code = "1000"
            period = "001"
            fiscal_year = "2024"
            
            closing_results = fi_page.run_period_end_closing(
                company_code, period, fiscal_year
            )
        
        with allure.step("Verify closing completion"):
            assert closing_results['status'] == 'Completed'
            assert closing_results['errors'] == 0
            assert closing_results['activities_completed'] > 0
            
            self.test_logger.info(f"Period end closing completed for {period}/{fiscal_year}")
    
    @allure.story("Customer Invoice Creation")
    @allure.severity(allure.severity_level.HIGH)
    @pytest.mark.regression
    @pytest.mark.sap
    def test_create_customer_invoice(self):
        """Test customer invoice creation (FB70)."""
        
        with allure.step("Navigate to FB70 - Enter Customer Invoice"):
            self.execute_transaction("FB70")
        
        with allure.step("Initialize financial accounting page"):
            fi_page = FinancialAccountingPage()
        
        with allure.step("Prepare customer invoice data"):
            invoice_data = {
                'customer': '200001',
                'invoice_date': '2024-01-15',
                'posting_date': '2024-01-15',
                'amount': '1500.00',
                'currency': 'USD',
                'reference': 'CINV-2024-001',
                'text': 'Professional services'
            }
        
        with allure.step("Create customer invoice"):
            document_number = fi_page.create_customer_invoice(invoice_data)
            assert document_number, "Customer invoice should be created successfully"
            
        with allure.step("Verify invoice creation"):
            self.test_logger.info(f"Customer invoice created: {document_number}")
            assert document_number.startswith("90"), "Customer invoice should start with 90"