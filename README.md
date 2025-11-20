# Test Automation Framework

A comprehensive Python test automation framework for web, mobile, and SAP applications.

## Features

- **Multi-Platform Support**: Web browsers, mobile devices, and SAP applications
- **Multiple Browsers**: Chrome, Firefox, Safari, Edge with local and BrowserStack execution
- **Mobile Testing**: Android and iOS device automation using Appium
- **SAP Integration**: Automated testing for SAP applications
- **Advanced Reporting**: Custom PDF reports and Allure integration
- **Test Data Management**: Excel/CSV file support with dynamic data handling
- **JIRA Integration**: Automatic defect creation and tracking
- **Parallel Execution**: Support for concurrent test execution

## Project Structure

```
automation-framework/
├── framework/                 # Core framework components
│   ├── browser_manager.py    # Browser setup and management
│   ├── device_manager.py     # Mobile device management
│   ├── sap_manager.py        # SAP application handling
│   ├── base_test.py          # Base test class
│   └── web_driver_factory.py # WebDriver factory
├── tests/                    # Test cases
│   ├── web/                  # Web application tests
│   ├── mobile/               # Mobile application tests
│   └── sap/                  # SAP application tests
├── configs/                  # Configuration files
│   ├── browsers.json         # Browser configurations
│   ├── devices.json          # Mobile device configurations
│   ├── environments.json     # Environment settings
│   └── browserstack.json     # BrowserStack settings
├── test_data/                # Test data files
│   ├── users.csv             # User data
│   └── test_scenarios.xlsx   # Test scenarios
├── reports/                  # Generated reports
├── utilities/                # Helper utilities
│   ├── data_reader.py        # Data file readers
│   ├── report_generator.py   # Custom report generation
│   ├── jira_integration.py   # JIRA API integration
│   └── logger.py             # Logging utilities
├── page_objects/             # Page object models
│   ├── web/                  # Web page objects
│   ├── mobile/               # Mobile page objects
│   └── sap/                  # SAP page objects
├── requirements.txt          # Python dependencies
├── pytest.ini               # Pytest configuration
├── allure.properties         # Allure configuration
└── README.md                 # This file
```

## Installation

1. Clone the repository
2. Install Python 3.8+ and pip
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Install browser drivers (chromedriver, geckodriver, etc.)
5. For mobile testing, install Appium server
6. Configure your settings in the `configs/` directory

## Configuration

### Browser Configuration
Edit `configs/browsers.json` to configure browser settings:
```json
{
  "chrome": {
    "headless": false,
    "window_size": "1920,1080",
    "download_path": "./downloads"
  }
}
```

### BrowserStack Configuration
Update `configs/browserstack.json` with your credentials:
```json
{
  "username": "your_username",
  "access_key": "your_access_key",
  "build": "Test Build"
}
```

### Device Configuration
Configure mobile devices in `configs/devices.json`:
```json
{
  "android": {
    "platform": "Android",
    "device": "Samsung Galaxy S21",
    "app_package": "com.example.app"
  }
}
```

## Usage

### Running Tests

Run all tests:
```bash
pytest tests/
```

Run specific test category:
```bash
pytest tests/web/
pytest tests/mobile/
pytest tests/sap/
```

Run with specific browser:
```bash
pytest tests/web/ --browser=chrome
```

Run on BrowserStack:
```bash
pytest tests/web/ --execution=browserstack
```

### Generating Reports

Generate Allure report:
```bash
allure serve reports/allure-results
```

Generate custom PDF report:
```bash
python utilities/report_generator.py
```

### Test Data

Place your test data files in the `test_data/` directory:
- CSV files for simple data sets
- Excel files for complex test scenarios

Example CSV structure:
```csv
username,password,expected_result
user1,pass123,success
user2,wrongpass,failure
```

## JIRA Integration

Configure JIRA settings in `utilities/jira_integration.py`:
- Server URL
- Authentication credentials
- Project key
- Issue type

Defects will be automatically created for failed tests with:
- Test name and description
- Error logs and screenshots
- Environment information

## Contributing

1. Follow PEP 8 coding standards
2. Write comprehensive test documentation
3. Include proper error handling
4. Add logging for debugging purposes

## Support

For questions and support, please refer to the framework documentation or contact the automation team.