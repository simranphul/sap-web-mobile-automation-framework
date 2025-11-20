"""
Data Reader Utility Module

This module provides utilities for reading test data from various file formats
including CSV, Excel, and JSON files.
"""

import csv
import json
import pandas as pd
import os
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class DataReader:
    """
    A utility class for reading test data from different file formats.
    """

    @staticmethod
    def read_csv(file_path: str, encoding: str = 'utf-8') -> List[Dict[str, Any]]:
        """
        Read data from a CSV file.
        
        Args:
            file_path (str): Path to the CSV file
            encoding (str): File encoding (default: utf-8)
            
        Returns:
            List[Dict[str, Any]]: List of dictionaries containing the data
        """
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"CSV file not found: {file_path}")
            
            data = []
            with open(file_path, 'r', encoding=encoding, newline='') as file:
                csv_reader = csv.DictReader(file)
                for row in csv_reader:
                    data.append(dict(row))
            
            logger.info(f"Successfully read {len(data)} records from CSV file: {file_path}")
            return data
            
        except Exception as e:
            logger.error(f"Error reading CSV file {file_path}: {str(e)}")
            raise

    @staticmethod
    def read_excel(file_path: str, sheet_name: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Read data from an Excel file.
        
        Args:
            file_path (str): Path to the Excel file
            sheet_name (str, optional): Name of the sheet to read. If None, reads the first sheet.
            
        Returns:
            List[Dict[str, Any]]: List of dictionaries containing the data
        """
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"Excel file not found: {file_path}")
            
            # Read the Excel file
            if sheet_name:
                df = pd.read_excel(file_path, sheet_name=sheet_name)
            else:
                df = pd.read_excel(file_path)
            
            # Convert to list of dictionaries
            data = df.to_dict('records')
            
            # Convert NaN values to None
            for record in data:
                for key, value in record.items():
                    if pd.isna(value):
                        record[key] = None
            
            logger.info(f"Successfully read {len(data)} records from Excel file: {file_path}")
            return data
            
        except Exception as e:
            logger.error(f"Error reading Excel file {file_path}: {str(e)}")
            raise

    @staticmethod
    def read_json(file_path: str, encoding: str = 'utf-8') -> Dict[str, Any]:
        """
        Read data from a JSON file.
        
        Args:
            file_path (str): Path to the JSON file
            encoding (str): File encoding (default: utf-8)
            
        Returns:
            Dict[str, Any]: Dictionary containing the JSON data
        """
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"JSON file not found: {file_path}")
            
            with open(file_path, 'r', encoding=encoding) as file:
                data = json.load(file)
            
            logger.info(f"Successfully read JSON file: {file_path}")
            return data
            
        except Exception as e:
            logger.error(f"Error reading JSON file {file_path}: {str(e)}")
            raise

    @staticmethod
    def get_test_data_by_filter(data: List[Dict[str, Any]], filter_criteria: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Filter test data based on given criteria.
        
        Args:
            data (List[Dict[str, Any]]): List of data dictionaries
            filter_criteria (Dict[str, Any]): Criteria to filter the data
            
        Returns:
            List[Dict[str, Any]]: Filtered data
        """
        try:
            filtered_data = []
            for record in data:
                match = True
                for key, value in filter_criteria.items():
                    if key not in record or record[key] != value:
                        match = False
                        break
                if match:
                    filtered_data.append(record)
            
            logger.info(f"Filtered data: {len(filtered_data)} records match the criteria")
            return filtered_data
            
        except Exception as e:
            logger.error(f"Error filtering data: {str(e)}")
            raise

    @staticmethod
    def get_excel_sheet_names(file_path: str) -> List[str]:
        """
        Get all sheet names from an Excel file.
        
        Args:
            file_path (str): Path to the Excel file
            
        Returns:
            List[str]: List of sheet names
        """
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"Excel file not found: {file_path}")
            
            excel_file = pd.ExcelFile(file_path)
            sheet_names = excel_file.sheet_names
            
            logger.info(f"Found {len(sheet_names)} sheets in Excel file: {file_path}")
            return sheet_names
            
        except Exception as e:
            logger.error(f"Error getting sheet names from {file_path}: {str(e)}")
            raise


class TestDataManager:
    """
    A manager class for handling test data operations across different file formats.
    """
    
    def __init__(self, data_directory: str = "test_data"):
        """
        Initialize the TestDataManager.
        
        Args:
            data_directory (str): Directory containing test data files
        """
        self.data_directory = data_directory
        self.data_reader = DataReader()
        self._cached_data = {}
    
    def load_user_data(self, environment: str = None) -> List[Dict[str, Any]]:
        """
        Load user data from CSV file, optionally filtered by environment.
        
        Args:
            environment (str, optional): Environment to filter users by
            
        Returns:
            List[Dict[str, Any]]: List of user data
        """
        file_path = os.path.join(self.data_directory, "users.csv")
        
        if file_path not in self._cached_data:
            self._cached_data[file_path] = self.data_reader.read_csv(file_path)
        
        data = self._cached_data[file_path]
        
        if environment:
            data = self.data_reader.get_test_data_by_filter(data, {"environment": environment})
        
        return data
    
    def load_test_scenarios(self, sheet_name: str = None) -> List[Dict[str, Any]]:
        """
        Load test scenarios from Excel file.
        
        Args:
            sheet_name (str, optional): Specific sheet name to read
            
        Returns:
            List[Dict[str, Any]]: List of test scenarios
        """
        file_path = os.path.join(self.data_directory, "test_scenarios.xlsx")
        
        cache_key = f"{file_path}_{sheet_name}"
        if cache_key not in self._cached_data:
            self._cached_data[cache_key] = self.data_reader.read_excel(file_path, sheet_name)
        
        return self._cached_data[cache_key]
    
    def get_user_by_role(self, role: str, environment: str = None) -> Dict[str, Any]:
        """
        Get a user by their role.
        
        Args:
            role (str): User role to search for
            environment (str, optional): Environment to filter by
            
        Returns:
            Dict[str, Any]: User data
        """
        users = self.load_user_data(environment)
        filtered_users = self.data_reader.get_test_data_by_filter(users, {"role": role})
        
        if not filtered_users:
            raise ValueError(f"No user found with role '{role}' in environment '{environment}'")
        
        return filtered_users[0]  # Return the first matching user
    
    def clear_cache(self):
        """Clear the cached data."""
        self._cached_data.clear()
        logger.info("Test data cache cleared")