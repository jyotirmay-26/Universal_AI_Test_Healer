# Tricentis Test Automation page - Smoke Suite (Pytest + Playwright)

20 smoke tests (TC01-TC20), split by module/feature.

## Setup
    python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
    pip install -r requirements.txt
    playwright install

## Run
    pytest                          # all, headless; timestamped HTML report in ../reports/
    pytest --headed                 # watch it run
    pytest tests/test_header.py     # one module
    pytest --browser firefox        # other browser
    pytest -m smoke -n 4            # parallel (needs pytest-xdist)

Each HTML report includes a final screenshot for each test, captured logs, and
assertion details for failures. The workspace-level `reports/` directory keeps
the three most recent reports, named `report_HH_MM_DD_MM_YY.html` in IST.

## Layout
    pages/   Page Objects (base_page.py, test_automation_page.py)
    tests/   one file per module: page_load, header, hero, subnav,
             challenges, solutions, resources, cta, footer,
             localization, responsive
