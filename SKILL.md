# Universal AI Test Healer - Skill Guide
## Tricentis Smoke Test Framework

### Framework Detection
- **Test Framework**: pytest (>=8.0)
- **Browser Automation**: Playwright (>=0.5)
- **Test Location**: `tests/` directory (one file per module)
- **Page Objects**: `pages/` directory with `base_page.py` and `locator.py`
- **Configuration**: `pytest.ini` at project root
- **Python Environment**: `.venvheal` virtual environment

### Test Execution
- **Run all tests**: `pytest` (headless, generates HTML report)
- **Run with headed mode**: `pytest --headed`
- **Run specific module**: `pytest tests/test_header.py`
- **Run with Firefox**: `pytest --browser firefox`
- **Parallel execution**: `pytest -m smoke -n 4` (needs pytest-xdist)
- **Markers**: `smoke` (defined in pytest.ini)

### Project Structure
```
tricentis_smoke/
├── pages/              # Page Object Model
│   ├── base_page.py    # Base page with common methods
│   └── locator.py      # Centralized locators
├── tests/              # Smoke tests (TC01-TC22)
│   ├── test_header.py
│   ├── test_hero.py
│   ├── test_footer.py
│   ├── test_page_load.py
│   ├── test_subnav.py
│   ├── test_challenges.py
│   ├── test_resources.py
│   ├── test_responsive.py
│   ├── test_cta.py
│   ├── test_solutions.py
│   └── test_localization.py
├── conftest.py         # Test fixtures and configuration
├── pytest.ini          # Pytest configuration
├── requirements.txt    # Python dependencies
└── venvheal/           # Virtual environment
```

### Test Healing Process
1. **Execute test suite** using project's Python environment
2. **Capture results** including pass/fail status, errors, and output
3. **Analyze failures** by examining:
   - Error messages and stack traces
   - Page state at failure time
   - Locator validity
   - Test environment conditions
4. **Identify root causes**:
   - Flaky tests (intermittent failures)
   - Locator issues (DOM changes)
   - Performance issues (timeout, load time)
   - Environment compatibility
5. **Propose fixes** for eligible automation defects:
   - Locator updates if DOM changed slightly
   - Wait/timeout adjustments
   - Test data/parameter fixes
   - Configuration adjustments
6. **Apply approved fixes** only in APPROVAL_REQUIRED mode
7. **Rerun affected tests** to verify fixes
8. **Repeat** within configured attempt limits
9. **Report genuine application defects** separately (not by forcing tests to pass)

### Healer Configuration (healer.yml)
The healer.yml configures the healing behavior:
- `attempt_limit`: Maximum healing attempts per test
- `approval_mode`: "required" or "auto" 
- `report_format`: Output format for healing reports
- `exclude_selectors`: Locators to avoid modifying
- `report_genuine_defects`: Whether to flag app defects

### Root Cause Analysis Guidelines
- **Never alter assertions** to force tests to pass
- **Never modify expected API responses** or security validations
- **Never change business logic** to make tests pass
- **Document genuine defects** separately in the reporting system
- **Only fix automation issues**: locators, waits, environment config, etc.

### APPROVAL_REQUIRED Mode
When set to `approval_mode: required` in healer.yml:
- All fixes must be approved before application
- Modified files are listed in a review report
- User explicitly approves/rejects each change
- Prevents unintended test modifications

### Output
- **Healing Report**: Contains execution results, root causes, modified files, successful fixes, and unresolved failures
- **Report Format**: HTML or text summary with detailed per-test analysis