# API Documentation

Base URL (local): `http://127.0.0.1:8000`

All responses are JSON. Every endpoint except **Get Token** needs this header:

```
Authorization: Token <your-token>
```

## Endpoint summary

| Method | Endpoint | Purpose | Success code |
|---|---|---|---|
| POST | `/api/auth/token/` | Get an auth token | 200 |
| POST | `/api/employees/` | Create an employee | 201 |
| GET | `/api/employees/` | List employees (paginated) | 200 |
| GET | `/api/employees/{id}/` | Get one employee | 200 |
| PUT | `/api/employees/{id}/` | Full update (all fields) | 200 |
| PATCH | `/api/employees/{id}/` | Partial update (some fields) | 200 |
| DELETE | `/api/employees/{id}/` | Delete an employee | 204 |

### Query parameters for `GET /api/employees/`

| Parameter | Example | What it does |
|---|---|---|
| `page` | `?page=2` | Page number (10 results per page by default) |
| `search` | `?search=priya` | Partial, case-insensitive match on name, email **or** department |
| `department` | `?department=Engineering` | Exact match, case-insensitive |
| `designation` | `?designation=HR Executive` | Exact match, case-insensitive |
| `ordering` | `?ordering=-salary` | Sort by `id`, `name`, `salary` or `joining_date` (`-` = descending) |

Parameters can be combined: `?department=Engineering&ordering=-salary&page=1`

## Error format

All errors use the same shape:

```json
{"status_code": 400, "errors": { "field_name": ["message"] }}
```

| Code | When |
|---|---|
| 400 Bad Request | Validation failed (missing field, duplicate email, bad value) |
| 401 Unauthorized | Token missing or invalid |
| 404 Not Found | Employee ID does not exist, or page number is out of range |
| 405 Method Not Allowed | HTTP method not supported on that URL |

---

## 1. Get Token

`POST /api/auth/token/`

Request:
```json
{"username": "admin", "password": "Admin@12345"}
```

Response `200 OK`:
```json
{"token": "0c2e612ad610ea9a6407e5de412de6bfeb9b5ea1"}
```

Wrong password → `400 Bad Request`.

## 2. Create Employee

`POST /api/employees/`

Request:
```json
{
  "name": "Priya Sharma",
  "email": "priya.sharma@example.com",
  "phone_number": "+919812345678",
  "department": "Human Resources",
  "designation": "HR Executive",
  "salary": "42000.00",
  "joining_date": "2024-03-11"
}
```

Response `201 Created`:
```json
{
  "id": 2,
  "name": "Priya Sharma",
  "email": "priya.sharma@example.com",
  "phone_number": "+919812345678",
  "department": "Human Resources",
  "designation": "HR Executive",
  "salary": "42000.00",
  "joining_date": "2024-03-11",
  "created_at": "2026-12-02T16:15:30.536381+05:30",
  "updated_at": "2026-12-02T16:15:30.536396+05:30"
}
```

### Validation rules

| Field | Rule |
|---|---|
| all fields | Required |
| `email` | Valid email, unique (case-insensitive: `A@x.com` = `a@x.com`), saved in lowercase |
| `phone_number` | 10–15 digits, may start with `+` |
| `salary` | Number ≥ 0, up to 2 decimal places |
| `joining_date` | Format `YYYY-MM-DD`, cannot be in the future |
| `name`, `department`, `designation` | Cannot be blank |

Duplicate email → `400 Bad Request`:
```json
{"status_code": 400, "errors": {"email": ["An employee with this email already exists."]}}
```

Invalid values → `400 Bad Request`:
```json
{
  "status_code": 400,
  "errors": {
    "email": ["Enter a valid email address."],
    "phone_number": ["Phone number must contain 10 to 15 digits and may start with '+'."],
    "salary": ["Ensure this value is greater than or equal to 0."],
    "joining_date": ["Joining date cannot be in the future."]
  }
}
```

## 3. List Employees

`GET /api/employees/?search=priya`

Response `200 OK`:
```json
{
  "count": 1,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 2,
      "name": "Priya Sharma",
      "email": "priya.sharma@example.com",
      "phone_number": "+919812345678",
      "department": "Human Resources",
      "designation": "HR Executive",
      "salary": "42000.00",
      "joining_date": "2024-03-11",
      "created_at": "2026-12-02T16:15:30.536381+05:30",
      "updated_at": "2026-12-02T16:15:30.536396+05:30"
    }
  ]
}
```

`next` / `previous` contain the URL of the next/previous page, or `null`.

## 4. Get One Employee

`GET /api/employees/2/` → `200 OK` with the employee object (same shape as Create).

Not found → `404 Not Found`:
```json
{"status_code": 404, "errors": {"detail": "No Employee matches the given query."}}
```

## 5. Update Employee (PUT)

`PUT /api/employees/2/` — send **all** fields (same body as Create). Response `200 OK` with the updated employee.

## 6. Partial Update (PATCH)

`PATCH /api/employees/2/` — send only the fields to change:
```json
{"salary": "70000.00"}
```
Response `200 OK` with the updated employee.

## 7. Delete Employee

`DELETE /api/employees/2/` → `204 No Content` (empty body).

## 8. Missing token

Any employee endpoint without a token → `401 Unauthorized`:
```json
{"status_code": 401, "errors": {"detail": "Authentication credentials were not provided."}}
```
