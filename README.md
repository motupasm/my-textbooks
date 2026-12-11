# My Textbooks API

REST API for school textbook management, built with Python, Django REST Framework and PostgreSQL. Staff manage students, academic enrolments and textbook inventory, while the system tracks textbook issuing, returns, conditions and outstanding books.

## Features

- Student registration with automatically generated unique learner references
- Academic management: academic years, grades, classes, subjects and student enrolments
- Textbook catalogue management with individual physical copy tracking
- Automatic textbook and copy code generation based on subject, grade and book
- Staff authentication using token-based authentication
- Textbook issuing with due dates and condition assessments
- Textbook returns with return condition recording
- Prevention of duplicate active borrowings for the same textbook title by a learner
- Prevention of multiple active borrowings of the same physical copy
- Automatic inventory status updates when textbooks are returned
- Overdue and outstanding textbook reports
- Inventory summaries and circulation reports with filtering
- Audit logging for important system activities
- Atomic database transactions for issuing and returning textbooks
- OpenAPI schema generation and interactive Swagger documentation

## Tech stack

Python, Django 6, Django REST Framework, PostgreSQL, Django ORM, django-environ, django-filter, drf-spectacular, Django REST Framework Token Authentication, pytest/coverage tooling.

## Running locally

**Prerequisites:** Python, PostgreSQL and Git.

1. Clone the repository:

   ```bash
   git clone YOUR_REPOSITORY_URL
   cd My_Textbooks
   ```

2. Create and activate a virtual environment:

   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

3. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

4. Create a PostgreSQL database and user:

   ```sql
   CREATE DATABASE my_textbooks;
   ```

   Configure the database user and grant it access to the database.

5. Create a `.env` file in the project root:

   ```env
   SECRET_KEY=your-secret-key
   DEBUG=True
   ALLOWED_HOSTS=127.0.0.1,localhost
   DATABASE_URL=postgres://mytextbooks_user:your-password@localhost:5432/my_textbooks
   ```

   Replace the database credentials with your own local PostgreSQL configuration. Never commit `.env` or expose your secret key.

6. Apply database migrations:

   ```powershell
   python manage.py migrate
   ```

7. Create a staff account:

   ```powershell
   python manage.py createsuperuser
   ```

8. Start the development server:

   ```powershell
   python manage.py runserver
   ```

The API is available at `http://127.0.0.1:8000`.

## API overview

| Method | Endpoint | Access | Description |
|---|---|---|---|
| POST | `/api/auth/login/` | Public | Authenticate staff and obtain an API token |
| POST | `/api/auth/logout/` | Authenticated | Log out and invalidate the user's token |
| GET | `/api/auth/protected-test/` | Authenticated | Test authenticated access |
| GET, POST | `/api/students/` | Authenticated | List or register students |
| GET | `/api/students/{id}/` | Authenticated | Retrieve student details |
| POST | `/api/students/{id}/deactivate/` | Authenticated | Deactivate a student |
| GET, POST | `/api/enrollments/` | Authenticated | List or create student enrolments |
| GET | `/api/enrollments/{id}/` | Authenticated | Retrieve enrolment details |
| GET | `/api/catalog/subjects/` | Authenticated | List subjects |
| GET, POST | `/api/catalog/books/` | Authenticated | List or register textbook titles |
| GET | `/api/catalog/books/{id}/` | Authenticated | Retrieve textbook details |
| GET, POST | `/api/catalog/book-copies/` | Authenticated | List or register physical textbook copies |
| GET | `/api/catalog/book-copies/{id}/` | Authenticated | Retrieve physical copy details |
| POST | `/api/circulation/issue/` | Authenticated | Issue a textbook to an enrolled learner |
| POST | `/api/circulation/return/` | Authenticated | Process a textbook return |
| GET | `/api/reports/overdue/` | Authenticated | Retrieve overdue textbook borrowings |
| GET | `/api/reports/outstanding/` | Authenticated | Retrieve all currently outstanding borrowings |
| GET | `/api/reports/inventory/` | Authenticated | Retrieve inventory status summaries |

See the Swagger documentation for request formats, response structures and available filtering options.

Send the token in the request header:

```http
Authorization: Token YOUR_AUTH_TOKEN
```

Most API endpoints require an authenticated staff user. Learners do not need individual login accounts; they are identified using automatically generated learner references.

## Design decisions

- **Learners do not require user accounts.** Staff manage learner records using generated learner references, keeping authentication limited to authorised school personnel.
- **Textbook titles and physical copies are separate entities.** A textbook title can have multiple physical copies, each with its own unique identifier and inventory status.
- **Book numbering is scoped to subject and grade.** Individual textbook codes are generated using the subject, grade and book number. Copy codes extend the book code with a copy number.
- **One active borrowing per physical copy.** A database-level conditional unique constraint prevents the same physical copy from being actively issued more than once.
- **No duplicate active textbook titles per learner.** A learner cannot simultaneously borrow multiple copies of the same textbook title.
- **Issuing and returning use database transactions.** Atomic operations and row-level locking help maintain consistent circulation and inventory records when concurrent requests occur.
- **Textbook condition is recorded at both stages.** The system records condition assessments when a textbook is issued and when it is returned.
- **Damaged returns update inventory automatically.** Copies returned in damaged or unusable condition are marked as damaged rather than becoming available for another issue.
- **Overdue status is calculated from due dates.** The system identifies overdue borrowings without requiring a separate manually maintained overdue flag.
- **Important operations are audited.** Actions such as student deactivation and textbook circulation are recorded for accountability.
- **Environment-based configuration.** Database credentials, secret keys and environment-specific settings are kept outside the source code.

## Project structure

```text
My_Textbooks/
├── accounts/       Authentication and staff management
├── people/         Student registration and management
├── academics/     Academic years, grades, classes and enrolments
├── catalog/        Subjects, textbooks and physical copies
├── circulation/    Textbook issuing, returns and condition assessments
├── audit/          Audit logging
├── reports/        Inventory and circulation reports
├── config/         Django project configuration
├── schema.yml      Generated OpenAPI schema
├── manage.py
└── requirements.txt
```

## API documentation

Interactive API documentation is generated using drf-spectacular.

When running locally:

- Swagger UI: `http://127.0.0.1:8000/api/docs/`
- OpenAPI schema: `http://127.0.0.1:8000/api/schema/`

The generated OpenAPI specification is also included in `schema.yml`.

## Testing

The project includes automated tests covering authentication, student management, academic enrolments, catalogue operations, circulation workflows and reporting.

Run the complete test suite:

```powershell
python manage.py test
```

Run tests with coverage:

```powershell
coverage run manage.py test
coverage report
```

**Current test coverage: 97%.**

## Roadmap

- [x] Student registration and learner reference generation
- [x] Academic year, grade, class and enrolment management
- [x] Textbook catalogue and physical copy management
- [x] Textbook issuing and returns
- [x] Circulation business rules and database constraints
- [x] Textbook condition assessments
- [x] Audit logging
- [x] Overdue, outstanding and inventory reporting
- [x] Staff token authentication
- [x] Automated API and integration tests
- [x] OpenAPI schema and Swagger documentation
- [x] GitHub repository setup and version control
- [ ] Production deployment
- [ ] Production monitoring and operational improvements

## Author

**Survive Motupa**

GitHub: [@motupams](https://github.com/motupams)
