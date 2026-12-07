# Tricentis Smoke Tests

## Project Overview

This repository contains automated smoke tests for the Tricentis Test Automation page using Pytest and Playwright. The project includes 20 smoke tests (TC01-TC20) covering various modules and features of the application.

## Features

- **20 smoke tests** covering page load, header, hero, subnav, challenges, solutions, resources, CTA, footer, localization, and responsive design
- **Page Object Model** pattern implemented in `pages/` directory
- **HTML reports** with screenshots, captured logs, and assertion details for failures
- **Parallel test execution** supported via pytest-xdist
- **Multiple browser support** (Chrome, Firefox, etc.)

## Project Structure

```
tricentis_smoke/
├── pages/           # Page Objects (base_page.py, locator.py, test_automation_page.py)
├── tests/           # Test modules (one file per module)
├── reports/         # HTML test reports
├── .pytest_cache/   # pytest cache directory (gitignored)
├── healer.yml       # Configuration file
├── requirements.txt # Python dependencies
├── conftest.py      # Pytest configuration
└── run_tests.bat   # Batch script to run tests
```

## Setup Instructions

1. **Create a virtual environment** (recommended):
   ```powershell
   python -m venv venv
   .\venv\Scripts\activate
   ```

2. **Install dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```

3. **Install Playwright browsers**:
   ```powershell
   playwright install
   ```

## Running Tests

- **Run all tests (headless)**:
  ```powershell
  pytest
  ```
  Reports are generated in the `reports/` directory with timestamped filenames.

- **Run with headed mode** (visible browser):
  ```powershell
  pytest --headed
  ```

- **Run a specific test module**:
  ```powershell
  pytest tests/test_header.py
  ```

- **Run with Firefox browser**:
  ```powershell
  pytest --browser firefox
  ```

- **Run smoke tests in parallel** (requires pytest-xdist):
  ```powershell
  pytest -m smoke -n 4
  ```

## Report Structure

Each HTML report includes:
- Final screenshot for each test
- Captured logs
- Assertion details for failures
- Test execution time

The workspace-level `reports/` directory keeps the three most recent reports, named `report_HH_MM_DD_MM_YY.html` in IST time.

## Configuration

- `healer.yml` - Configuration for the AI test healer
- `.gitignore` - Excludes pytest cache, venv, and other temporary files

## Technologies

- **Python 3.x**
- **Pytest** - Testing framework
- **Playwright** - Browser automation
- **pytest-xdist** - Parallel execution (optional)