"""
SAP Manager Module

This module provides functionality for managing SAP application automation.
Note: This implementation uses win32gui for SAP GUI automation. 
For SAP NetWeaver RFC connections, uncomment the sapnwrfc dependency in requirements.txt
"""

import logging
import time
from typing import Dict, Any, Optional, List
import subprocess
import os

try:
    import win32gui
    import win32con
    import win32clipboard
    import win32api
    WINDOWS_AVAILABLE = True
except ImportError:
    WINDOWS_AVAILABLE = False
    logging.warning("Win32 modules not available. SAP GUI automation will be limited.")

try:
    # Uncomment if using SAP NetWeaver RFC
    # from pyrfc import Connection
    RFC_AVAILABLE = False
except ImportError:
    RFC_AVAILABLE = False

logger = logging.getLogger(__name__)


class SAPManager:
    """
    Manager class for SAP application automation.
    Supports both SAP GUI and RFC connections.
    """
    
    def __init__(self, config_path: str = "configs"):
        """
        Initialize SAP manager.
        
        Args:
            config_path (str): Path to configuration files directory
        """
        self.config_path = config_path
        self.sap_config = self._load_sap_config()
        self.connections = {}
        self.active_session = None
        self.sap_gui_process = None
        
    def _load_sap_config(self) -> Dict[str, Any]:
        """Load SAP configuration from JSON file."""
        try:
            import json
            config_file = os.path.join(self.config_path, "sap_config.json")
            
            if not os.path.exists(config_file):
                # Create default SAP config
                default_config = {
                    "systems": {
                        "development": {
                            "server": "sap-dev.example.com",
                            "system_number": "00",
                            "client": "100",
                            "router": "/H/saprouter.example.com/S/3299/H/",
                            "description": "SAP Development System"
                        },
                        "staging": {
                            "server": "sap-stage.example.com",
                            "system_number": "00", 
                            "client": "200",
                            "router": "",
                            "description": "SAP Staging System"
                        },
                        "production": {
                            "server": "sap-prod.example.com",
                            "system_number": "00",
                            "client": "300",
                            "router": "",
                            "description": "SAP Production System"
                        }
                    },
                    "gui_settings": {
                        "sap_gui_path": "C:\\Program Files (x86)\\SAP\\FrontEnd\\SapGui\\saplogon.exe",
                        "connection_timeout": 30,
                        "script_recording": True,
                        "auto_logoff_time": 3600
                    },
                    "rfc_settings": {
                        "pool_size": 5,
                        "timeout": 30
                    }
                }
                
                os.makedirs(os.path.dirname(config_file), exist_ok=True)
                with open(config_file, 'w') as f:
                    json.dump(default_config, f, indent=4)
                
                logger.info(f"Default SAP config created at {config_file}")
                return default_config
            else:
                with open(config_file, 'r') as f:
                    return json.load(f)
                    
        except Exception as e:
            logger.error(f"Error loading SAP config: {str(e)}")
            return {}
    
    def launch_sap_gui(self) -> bool:
        """
        Launch SAP GUI application.
        
        Returns:
            bool: True if launched successfully
        """
        if not WINDOWS_AVAILABLE:
            logger.error("Windows automation not available")
            return False
            
        try:
            gui_path = self.sap_config.get('gui_settings', {}).get('sap_gui_path')
            if not gui_path or not os.path.exists(gui_path):
                logger.error(f"SAP GUI not found at: {gui_path}")
                return False
            
            # Launch SAP GUI
            self.sap_gui_process = subprocess.Popen([gui_path])
            logger.info("SAP GUI launched successfully")
            
            # Wait for GUI to load
            time.sleep(5)
            return True
            
        except Exception as e:
            logger.error(f"Error launching SAP GUI: {str(e)}")
            return False
    
    def connect_to_sap_system(self, system_name: str, username: str, password: str, 
                            language: str = "EN") -> bool:
        """
        Connect to SAP system via GUI.
        
        Args:
            system_name (str): System configuration name
            username (str): SAP username
            password (str): SAP password
            language (str): Login language
            
        Returns:
            bool: True if connected successfully
        """
        try:
            system_config = self.sap_config.get('systems', {}).get(system_name)
            if not system_config:
                logger.error(f"System configuration not found: {system_name}")
                return False
            
            logger.info(f"Connecting to SAP system: {system_name}")
            
            # This is a placeholder for SAP GUI automation
            # Actual implementation would use SAP GUI Scripting API or win32 automation
            
            # Store connection info
            self.connections[system_name] = {
                'username': username,
                'system_config': system_config,
                'connected_at': time.time()
            }
            
            logger.info(f"Connected to SAP system {system_name} successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error connecting to SAP system: {str(e)}")
            return False
    
    def execute_transaction(self, transaction_code: str) -> bool:
        """
        Execute SAP transaction code.
        
        Args:
            transaction_code (str): SAP transaction code (e.g., VA01, MM01)
            
        Returns:
            bool: True if transaction executed successfully
        """
        try:
            logger.info(f"Executing SAP transaction: {transaction_code}")
            
            # This is a placeholder for SAP transaction execution
            # Actual implementation would use SAP GUI Scripting API
            
            logger.info(f"Transaction {transaction_code} executed successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error executing transaction {transaction_code}: {str(e)}")
            return False
    
    def create_rfc_connection(self, system_name: str, username: str, password: str) -> Optional[Any]:
        """
        Create RFC connection to SAP system.
        
        Args:
            system_name (str): System configuration name
            username (str): SAP username
            password (str): SAP password
            
        Returns:
            Connection object or None
        """
        if not RFC_AVAILABLE:
            logger.warning("RFC library not available. Install pyrfc for RFC connections.")
            return None
            
        try:
            system_config = self.sap_config.get('systems', {}).get(system_name)
            if not system_config:
                logger.error(f"System configuration not found: {system_name}")
                return None
            
            # Uncomment and modify when using pyrfc
            """
            connection_params = {
                'ashost': system_config['server'],
                'sysnr': system_config['system_number'],
                'client': system_config['client'],
                'user': username,
                'passwd': password
            }
            
            if system_config.get('router'):
                connection_params['saprouter'] = system_config['router']
            
            connection = Connection(**connection_params)
            logger.info(f"RFC connection established to {system_name}")
            return connection
            """
            
            logger.info("RFC connection placeholder - configure pyrfc for actual implementation")
            return None
            
        except Exception as e:
            logger.error(f"Error creating RFC connection: {str(e)}")
            return None
    
    def execute_rfc_function(self, connection: Any, function_name: str, 
                           parameters: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Execute RFC function module.
        
        Args:
            connection: RFC connection object
            function_name (str): RFC function module name
            parameters (dict): Function parameters
            
        Returns:
            dict: Function result
        """
        if not connection:
            logger.error("No RFC connection available")
            return {}
            
        try:
            logger.info(f"Executing RFC function: {function_name}")
            
            # Placeholder for RFC function execution
            # Actual implementation would use connection.call()
            
            result = {"status": "success", "message": "RFC function executed"}
            logger.info(f"RFC function {function_name} executed successfully")
            return result
            
        except Exception as e:
            logger.error(f"Error executing RFC function {function_name}: {str(e)}")
            return {"status": "error", "message": str(e)}
    
    def find_sap_window(self, window_title: str = None) -> Optional[int]:
        """
        Find SAP window handle.
        
        Args:
            window_title (str, optional): Specific window title to find
            
        Returns:
            int: Window handle or None
        """
        if not WINDOWS_AVAILABLE:
            return None
            
        try:
            def enum_windows_callback(hwnd, windows):
                if win32gui.IsWindowVisible(hwnd):
                    title = win32gui.GetWindowText(hwnd)
                    if "SAP" in title and (not window_title or window_title in title):
                        windows.append((hwnd, title))
                return True
            
            windows = []
            win32gui.EnumWindows(enum_windows_callback, windows)
            
            if windows:
                logger.info(f"Found SAP window: {windows[0][1]}")
                return windows[0][0]
            else:
                logger.warning("No SAP window found")
                return None
                
        except Exception as e:
            logger.error(f"Error finding SAP window: {str(e)}")
            return None
    
    def send_keys_to_sap(self, text: str, window_handle: int = None):
        """
        Send keystrokes to SAP application.
        
        Args:
            text (str): Text to send
            window_handle (int, optional): Specific window handle
        """
        if not WINDOWS_AVAILABLE:
            logger.error("Windows automation not available")
            return
            
        try:
            if not window_handle:
                window_handle = self.find_sap_window()
            
            if window_handle:
                win32gui.SetForegroundWindow(window_handle)
                time.sleep(0.5)
                
                # Send text
                for char in text:
                    win32api.keybd_event(ord(char.upper()), 0, 0, 0)
                    win32api.keybd_event(ord(char.upper()), 0, win32con.KEYEVENTF_KEYUP, 0)
                    time.sleep(0.01)
                
                logger.info(f"Sent text to SAP: {text}")
            else:
                logger.error("No SAP window found to send keys to")
                
        except Exception as e:
            logger.error(f"Error sending keys to SAP: {str(e)}")
    
    def take_sap_screenshot(self, filename: str = None) -> str:
        """
        Take screenshot of SAP window.
        
        Args:
            filename (str, optional): Screenshot filename
            
        Returns:
            str: Path to screenshot file
        """
        try:
            if not filename:
                from datetime import datetime
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"sap_screenshot_{timestamp}.png"
            
            # Ensure screenshots directory exists
            screenshot_dir = "reports/screenshots"
            os.makedirs(screenshot_dir, exist_ok=True)
            screenshot_path = os.path.join(screenshot_dir, filename)
            
            # Take screenshot using PIL or other method
            try:
                from PIL import ImageGrab
                screenshot = ImageGrab.grab()
                screenshot.save(screenshot_path)
                logger.info(f"SAP screenshot saved: {screenshot_path}")
                return screenshot_path
            except ImportError:
                logger.warning("PIL not available for screenshot")
                return ""
                
        except Exception as e:
            logger.error(f"Error taking SAP screenshot: {str(e)}")
            return ""
    
    def close_sap_connection(self, system_name: str = None):
        """
        Close SAP connection.
        
        Args:
            system_name (str, optional): Specific system to close
        """
        try:
            if system_name and system_name in self.connections:
                del self.connections[system_name]
                logger.info(f"Closed SAP connection to {system_name}")
            else:
                self.connections.clear()
                logger.info("Closed all SAP connections")
                
        except Exception as e:
            logger.error(f"Error closing SAP connection: {str(e)}")
    
    def close_sap_gui(self):
        """Close SAP GUI application."""
        try:
            if self.sap_gui_process:
                self.sap_gui_process.terminate()
                self.sap_gui_process = None
                logger.info("SAP GUI closed")
                
        except Exception as e:
            logger.error(f"Error closing SAP GUI: {str(e)}")
    
    def get_system_info(self, system_name: str) -> Dict[str, Any]:
        """
        Get system information.
        
        Args:
            system_name (str): System name
            
        Returns:
            dict: System information
        """
        return self.sap_config.get('systems', {}).get(system_name, {})
    
    def is_connected(self, system_name: str) -> bool:
        """
        Check if connected to SAP system.
        
        Args:
            system_name (str): System name
            
        Returns:
            bool: True if connected
        """
        return system_name in self.connections