# AI-Powered Motor Insurance Automation Platform

A natural-language-driven browser automation prototype that converts motor insurance requests into structured data and executes a simulated policy issuance workflow using Python, FastAPI, Playwright, and SQLite.
## Overview

This project demonstrates how natural-language processing, API validation, browser automation, and database integration can work together to automate a motor insurance workflow.

Users can describe an insurance request in plain English. The application extracts the relevant details, allows users to review and edit them, and then uses Playwright to interact with an included local mock insurance portal.

The application also maintains an execution history so users can review previous automation attempts and their results.

**Important:** This is a demonstration project. It uses an included local mock insurance portal and does not connect to any real insurance company or issue valid insurance policies.

## Features

- **Natural-language input:** Describe motor insurance requirements using ordinary text.
- **Information extraction:** Extract registration number, business partner number, vehicle type, coverage, place of use, and extensions.
- **Editable details:** Review and modify extracted fields before execution.
- **API validation:** Validate incoming data using Pydantic models.
- **Visible browser automation:** Playwright launches Chromium and visibly performs the simulated workflow.
- **Automated demo issuance:** Complete the local mock portal workflow and retrieve a simulated policy number.
- **SQLite database:** Persist prompts, extracted details, execution status, policy numbers, timestamps, and errors.
- **Execution dashboard:** View execution totals and recent execution history.
- **Search and filters:** Search executions by registration or policy number and filter by execution status.
- **Execution details:** Inspect individual execution records.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Browser automation | Playwright |
| Data validation | Pydantic |
| Database | SQLite |
| Frontend | HTML, CSS, JavaScript |
| API testing | FastAPI Swagger UI |

## Application Workflow

1. User enters a natural-language insurance request.
2. The backend extracts the requested insurance details.
3. The frontend displays the extracted fields for review and editing.
4. The user starts browser automation.
5. FastAPI validates the submitted details.
6. The application stores the execution request in SQLite.
7. Playwright opens Chromium and interacts with the local mock insurance portal.
8. The simulated portal returns a demo policy number.
9. The database is updated with the execution result.
10. The dashboard displays the updated execution history.

## Project Structure

```text
AI-powered-testing-platform/
│
├── app.py
├── database.py
├── requirements.txt
├── README.md
├── .gitignore
│
└── static/
    ├── index.html
    ├── main.js
    ├── style.css
    └── mock_portal.html
```

## Getting Started

### Prerequisites

- Python 3.10 or later
- Google Chrome or Chromium-compatible browser
- Git

### 1. Clone the repository

```bash
git clone https://github.com/dhannvi/AI-powered-testing-platform.git
cd AI-powered-testing-platform
```

### 2. Create a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 4. Install Playwright Chromium

```powershell
.\.venv\Scripts\python.exe -m playwright install chromium
```

### 5. Start the application

```powershell
.\.venv\Scripts\python.exe -m uvicorn app:app
```

### 6. Open the application

Visit:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

The SQLite database is initialized automatically when the application starts.

## API Endpoints

| Endpoint | Method | Purpose |
|---|---|---|
| `/api/parse` | POST | Extract insurance details from a prompt |
| `/api/issue` | POST | Execute the browser automation workflow |
| `/api/executions` | GET | Retrieve execution history |
| `/api/executions/{execution_id}` | GET | Retrieve an individual execution |
| `/api/dashboard/summary` | GET | Retrieve execution statistics |

## Database

SQLite stores execution records in the local `motor_insurance.db` file.

Each record includes:

- Execution ID
- Original user prompt
- Extracted insurance details
- Execution status
- Simulated policy number
- Success or failure message
- Error information
- Creation and completion timestamps

The local database file is excluded from Git using `.gitignore`.

## Limitations

- The application operates exclusively against the included local mock insurance portal.
- Generated policy numbers are simulated and have no insurance validity.
- Natural-language extraction currently uses rule-based parsing.
- The browser runs on the machine hosting the FastAPI application; it is not embedded in the website.
- This is a prototype and is not intended for production insurance transactions.

## Future Enhancements

- AI-powered natural-language extraction.
- Live browser streaming within the web interface.
- Detailed automation logs and error reporting.
- More robust input validation and unsupported-field detection.
- Advanced dashboard analytics.
- Website-independent AI testing capabilities.

## Author

Developed as a personal project exploring Python automation, API development, browser-based testing, and AI-assisted software workflows.
