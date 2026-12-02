# Employee Management REST API

A backend application that lets an organization manage employee records through RESTful APIs, built with **Python, Django, Django REST Framework and SQLite**.

## Features

- **CRUD**: create, list, view, update (full and partial) and delete employees
- **Pagination**: 10 employees per page (configurable)
- **Search**: by name, email or department (`?search=`)
- **Filtering**: by department and designation (`?department=&designation=`)
- **Sorting**: by id, name, salary or joining date (`?ordering=`)
- **Validation**: required fields, unique email (case-insensitive), phone format, non-negative salary, no future joining dates
- **Token authentication**: every employee endpoint needs a valid token
- **Consistent JSON errors** with correct HTTP status codes (400, 401, 404)
- **Django Admin dashboard** with list view, search and filters
- **20 automated tests** and a **Postman collection** covering every endpoint

## Tech stack

| Layer | Technology |
|---|---|
| Language | Python 3.10+ |
| Framework | Django 5.2, Django REST Framework |
| Filtering | django-filter |
| Database | SQLite (through the Django ORM) |
| Config | python-dotenv (environment variables) |
| Testing | Django test runner (APITestCase), Postman |

## Project structure

```
employee-management-api/
├── config/                  # Django project (settings and root URLs)
│   ├── settings.py          # Reads secrets from environment variables
│   ├── urls.py              # /admin/, /api/auth/token/, /api/...
│   ├── wsgi.py / asgi.py
├── employees/               # The employees app
│   ├── models.py            # Employee database table
│   ├── serializers.py       # JSON conversion + validation rules
│   ├── views.py             # EmployeeViewSet (all CRUD endpoints)
│   ├── filters.py           # department / designation filters
│   ├── urls.py              # Router -> /api/employees/
│   ├── admin.py             # Admin dashboard configuration
│   ├── exceptions.py        # Consistent JSON error format
│   ├── tests.py             # 20 automated API tests
│   └── migrations/          # Database schema history
├── postman/
│   └── Employee_Management_API.postman_collection.json
├── API_DOCS.md              # Endpoint documentation with examples
├── .env.example             # Template for environment variables
├── requirements.txt
└── manage.py
```

## Setup and run

### 1. Clone and enter the project

```bash
git clone https://github.com/Aravind-Reddy7/employee-management-api.git
cd employee-management-api
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Create your `.env` file

```bash
# Windows
copy .env.example .env
# macOS / Linux
cp .env.example .env
```

Generate a secret key and paste it as `DJANGO_SECRET_KEY` in `.env`:

```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

### 5. Set up the database (migrations)

```bash
python manage.py migrate
```

This creates `db.sqlite3` with the employee, user and token tables. If you change `employees/models.py` later, run `python manage.py makemigrations` and then `python manage.py migrate` again.

### 6. Create an admin user

```bash
python manage.py createsuperuser
```

This user can log in to the admin dashboard and request an API token.

### 7. Start the server

```bash
python manage.py runserver
```

- API: http://127.0.0.1:8000/api/employees/
- Admin dashboard: http://127.0.0.1:8000/admin/

### 8. Get a token and call the API

```bash
curl -X POST http://127.0.0.1:8000/api/auth/token/ -H "Content-Type: application/json" -d "{\"username\": \"admin\", \"password\": \"your-password\"}"

curl http://127.0.0.1:8000/api/employees/ -H "Authorization: Token <your-token>"
```

See **[API_DOCS.md](API_DOCS.md)** for every endpoint with request and response examples.

## Testing

### Automated tests

```bash
python manage.py test
```

The 20 tests cover authentication, create, validation, duplicate email, pagination, retrieve, update, partial update, delete, search, filtering and 404 handling.

### Postman

1. In Postman, click **Import** and choose `postman/Employee_Management_API.postman_collection.json`.
2. Open the collection, go to **Variables**, and set `username` and `password` to your superuser.
3. Click **Run collection**. Request 1 saves the token automatically, and request 2 saves the new employee's id for the later requests.

Each request has test scripts that check the status code and response.

## How it works (simple explanation)

1. **Model** (`models.py`): defines the `Employee` table. Django's ORM turns this Python class into a SQLite table, so we never write raw SQL.
2. **Serializer** (`serializers.py`): converts Employee objects to JSON and back, and holds the validation rules (duplicate email, phone format, future dates).
3. **ViewSet** (`views.py`): one `ModelViewSet` class provides list, create, retrieve, update, partial update and delete. Search, filter, ordering and pagination are switched on through DRF settings.
4. **Router** (`urls.py`): `DefaultRouter` creates the REST URLs automatically (`/api/employees/` and `/api/employees/{id}/`).
5. **Authentication**: DRF `TokenAuthentication`. A user posts username and password to `/api/auth/token/`, receives a token, and sends it in the `Authorization` header. Requests without a valid token get `401`.
6. **Errors**: a custom exception handler wraps every error as `{"status_code": ..., "errors": ...}`.

## Push to GitHub

```bash
git init
git add .
git commit -m "Employee Management REST API with Django REST Framework"
git branch -M main
git remote add origin https://github.com/Aravind-Reddy7/employee-management-api.git
git push -u origin main
```

`.env`, `db.sqlite3` and `venv/` are listed in `.gitignore`, so secrets and local data are never uploaded.
