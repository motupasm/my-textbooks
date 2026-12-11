# My Textbooks API

A Django REST Framework API for managing school textbook inventory, student enrolments, textbook issuing and returns, and reporting.

## Overview

My Textbooks is a backend system inspired by the textbook management process used in schools, where learners receive textbooks at the beginning of an academic period and return them at the end.

The system helps school staff manage textbook inventory, track which textbooks have been issued to learners, monitor overdue and outstanding textbooks, and maintain records of textbook conditions and circulation activities.

The project is designed around a single-school environment, initially modelled for Ntsuxeko High School.

## Key Features

- **Student management:** Register students and generate unique learner references.
- **Academic management:** Manage academic years, grades, classes, subjects and student enrolments.
- **Textbook catalogue:** Manage textbook titles and individual physical copies.
- **Inventory tracking:** Track available, borrowed, damaged, lost and retired copies.
- **Textbook circulation:** Issue and return textbooks with due dates and condition assessments.
- **Overdue tracking:** Identify textbooks that have not been returned by their due dates.
- **Reporting:** Retrieve inventory, overdue, outstanding and circulation summaries.
- **Audit logging:** Record important system activities.
- **Staff authentication:** Protect API endpoints using token authentication.
- **API documentation:** Interactive API documentation using Swagger UI.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Programming language |
| Django | Backend framework |
| Django REST Framework | REST API development |
| PostgreSQL | Relational database |
| Django REST Framework Token Authentication | API authentication |
| drf-spectacular | OpenAPI documentation |
| django-filter | API filtering |

## Architecture

The project is organised into Django applications according to their responsibilities:

- `accounts` – Staff authentication and user management.
- `people` – Student management.
- `academics` – Academic years, grades, classes and enrolments.
- `catalog` – Textbook catalogue and physical copies.
- `circulation` – Textbook issuing, returns and condition assessments.
- `audit` – Audit records.
- `reports` – Inventory and circulation reporting.
- `config` – Project configuration and URL routing.

## API Documentation

The API provides interactive documentation through Swagger UI.

When running locally:

- Swagger UI: `http://127.0.0.1:8000/api/docs/`
- OpenAPI schema: `http://127.0.0.1:8000/api/schema/`

The generated OpenAPI specification is also included in `schema.yml`.

## Main API Endpoints

| Area | Endpoint | Methods |
|---|---|---|
| Authentication | `/api/auth/login/` | POST |
| Authentication | `/api/auth/logout/` | POST |
| Authentication | `/api/auth/protected-test/` | GET |
| Students | `/api/students/` | GET, POST |
| Student details | `/api/students/{id}/` | GET |
| Student deactivation | `/api/students/{id}/deactivate/` | POST |
| Enrolments | `/api/enrollments/` | GET, POST |
| Subjects | `/api/catalog/subjects/` | GET |
| Books | `/api/catalog/books/` | GET, POST |
| Book details | `/api/catalog/books/{id}/` | GET |
| Book copies | `/api/catalog/book-copies/` | GET, POST |
| Book copy details | `/api/catalog/book-copies/{id}/` | GET |
| Textbook issuing | `/api/circulation/issue/` | POST |
| Textbook returns | `/api/circulation/return/` | POST |
| Overdue report | `/api/reports/overdue/` | GET |
| Outstanding report | `/api/reports/outstanding/` | GET |
| Inventory report | `/api/reports/inventory/` | GET |

See Swagger UI for request formats, response structures and available filters.

## Business Rules

The system enforces important textbook circulation rules:

- A physical textbook copy cannot have multiple active borrowings.
- A learner cannot borrow duplicate copies of the same textbook title simultaneously.
- Only active students and enrolments can receive textbooks.
- Due dates must be in the future when issuing a textbook.
- Each issue and return records the condition of the textbook.
- Returned damaged or unusable textbooks are marked as damaged.
- Important actions are recorded in the audit log.
- Database constraints help prevent invalid circulation records.

## Local Development Setup

### Requirements

- Python
- PostgreSQL
- Git

### 1. Clone the repository

```bash
git clone YOUR_REPOSITORY_URL
cd My_Textbooks
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

```env
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
DATABASE_URL=postgres://mytextbooks_user:your-password@localhost:5432/my_textbooks
```

Replace the database credentials with your local PostgreSQL configuration.

Never commit your `.env` file or expose your secret key.

### 5. Apply database migrations

```bash
python manage.py migrate
```

### 6. Create a staff account

```bash
python manage.py createsuperuser
```

### 7. Start the development server

```bash
python manage.py runserver
```

The API will be available at:

`http://127.0.0.1:8000/`

Swagger documentation:

`http://127.0.0.1:8000/api/docs/`

## Authentication

The API uses token authentication.

First, authenticate through:

`POST /api/auth/login/`

Use the returned token in subsequent requests:

```http
Authorization: Token YOUR_AUTH_TOKEN
```

Most API endpoints require an authenticated staff user.

## Testing

The project includes tests covering authentication, student management, academic enrolments, catalogue management, textbook circulation and reporting.

Run the complete test suite:

```bash
python manage.py test
```

Run tests with coverage:

```bash
coverage run manage.py test
coverage report
```

## Project Status

The core backend functionality has been implemented, API documentation has been generated, and the test suite currently achieves 97% code coverage.

Deployment and production configuration are still in progress.

## Future Improvements

Potential future improvements include:

- Deployment with a managed PostgreSQL database.
- Production monitoring and operational logging.
- Further performance and security improvements.

## Author

Developed as a portfolio project to demonstrate backend development, REST API design, relational database modelling, business-rule enforcement and automated testing.
