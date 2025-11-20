"""
Logger Configuration Module

This module provides logging configuration for the test automation framework.
"""

import logging
import logging.config
import os
from datetime import datetime
import colorlog


def setup_logging(log_level: str = "INFO", log_to_file: bool = True) -> None:
    """
    Set up logging configuration for the framework.
    
    Args:
        log_level (str): Logging level (DEBUG, INFO, WARNING, ERROR)
        log_to_file (bool): Whether to log to file in addition to console
    """
    # Create logs directory if it doesn't exist
    logs_dir = "reports/logs"
    os.makedirs(logs_dir, exist_ok=True)
    
    # Create log file with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = os.path.join(logs_dir, f"automation_{timestamp}.log")
    
    # Logging configuration
    logging_config = {
        'version': 1,
        'disable_existing_loggers': False,
        'formatters': {
            'detailed': {
                'format': '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s',
                'datefmt': '%Y-%m-%d %H:%M:%S'
            },
            'simple': {
                'format': '%(levelname)s - %(message)s'
            },
            'colored': {
                '()': colorlog.ColoredFormatter,
                'format': '%(log_color)s%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s',
                'datefmt': '%Y-%m-%d %H:%M:%S',
                'log_colors': {
                    'DEBUG': 'cyan',
                    'INFO': 'green',
                    'WARNING': 'yellow',
                    'ERROR': 'red',
                    'CRITICAL': 'red,bg_white',
                },
            }
        },
        'handlers': {
            'console': {
                'class': 'logging.StreamHandler',
                'level': log_level,
                'formatter': 'colored',
                'stream': 'ext://sys.stdout'
            }
        },
        'loggers': {
            '': {  # root logger
                'level': log_level,
                'handlers': ['console']
            },
            'selenium': {
                'level': 'WARNING',
                'handlers': ['console'],
                'propagate': False
            },
            'urllib3': {
                'level': 'WARNING',
                'handlers': ['console'],
                'propagate': False
            }
        }
    }
    
    # Add file handler if requested
    if log_to_file:
        logging_config['handlers']['file'] = {
            'class': 'logging.handlers.RotatingFileHandler',
            'level': 'DEBUG',
            'formatter': 'detailed',
            'filename': log_file,
            'maxBytes': 10485760,  # 10MB
            'backupCount': 5
        }
        
        # Add file handler to root logger
        logging_config['loggers']['']['handlers'].append('file')
    
    # Apply configuration
    logging.config.dictConfig(logging_config)
    
    # Log setup completion
    logger = logging.getLogger(__name__)
    logger.info(f"Logging configured - Level: {log_level}, File: {log_file if log_to_file else 'None'}")


def get_logger(name: str = None) -> logging.Logger:
    """
    Get a logger instance.
    
    Args:
        name (str, optional): Logger name. If None, returns root logger
        
    Returns:
        logging.Logger: Logger instance
    """
    return logging.getLogger(name)


class TestLogger:
    """
    A wrapper class for test-specific logging operations.
    """
    
    def __init__(self, test_name: str):
        """
        Initialize test logger.
        
        Args:
            test_name (str): Name of the test
        """
        self.test_name = test_name
        self.logger = logging.getLogger(f"test.{test_name}")
        self.test_logs = []
    
    def info(self, message: str):
        """Log info message."""
        self.logger.info(message)
        self.test_logs.append(f"INFO: {message}")
    
    def debug(self, message: str):
        """Log debug message."""
        self.logger.debug(message)
        self.test_logs.append(f"DEBUG: {message}")
    
    def warning(self, message: str):
        """Log warning message."""
        self.logger.warning(message)
        self.test_logs.append(f"WARNING: {message}")
    
    def error(self, message: str):
        """Log error message."""
        self.logger.error(message)
        self.test_logs.append(f"ERROR: {message}")
    
    def step(self, step_description: str):
        """Log test step."""
        message = f"STEP: {step_description}"
        self.logger.info(message)
        self.test_logs.append(message)
    
    def get_test_logs(self) -> list:
        """
        Get all logs for this test.
        
        Returns:
            list: List of log messages
        """
        return self.test_logs.copy()
    
    def clear_logs(self):
        """Clear test logs."""
        self.test_logs.clear()


# Initialize logging when module is imported
if not logging.getLogger().handlers:
    setup_logging()