"""
Automated tests for the Employee API.
Run with:  python manage.py test
"""

from datetime import date, timedelta

from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from .models import Employee


def employee_payload(**overrides):
    data = {
        "name": "Ravi Kumar",
        "email": "ravi.kumar@example.com",
        "phone_number": "+919876543210",
        "department": "Engineering",
        "designation": "Backend Developer",
        "salary": "55000.00",
        "joining_date": "2025-06-01",
    }
    data.update(overrides)
    return data


class AuthTests(APITestCase):
    def setUp(self):
        User.objects.create_user(username="admin", password="StrongPass@123")

    def test_obtain_token_with_valid_credentials(self):
        res = self.client.post(reverse("api-token"), {"username": "admin", "password": "StrongPass@123"})
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn("token", res.data)

    def test_obtain_token_with_wrong_password(self):
        res = self.client.post(reverse("api-token"), {"username": "admin", "password": "wrong"})
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_request_without_token_is_rejected(self):
        res = self.client.get(reverse("employee-list"))
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_request_with_invalid_token_is_rejected(self):
        self.client.credentials(HTTP_AUTHORIZATION="Token invalidtoken123")
        res = self.client.get(reverse("employee-list"))
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)


class EmployeeAPITests(APITestCase):
    def setUp(self):
        user = User.objects.create_user(username="admin", password="StrongPass@123")
        token = Token.objects.create(user=user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
        self.list_url = reverse("employee-list")

    def detail_url(self, pk):
        return reverse("employee-detail", args=[pk])

    def create_employee(self, **overrides):
        return Employee.objects.create(**employee_payload(**overrides))

    # ---------- Create ----------
    def test_create_employee(self):
        res = self.client.post(self.list_url, employee_payload(), format="json")
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Employee.objects.count(), 1)
        self.assertEqual(res.data["email"], "ravi.kumar@example.com")

    def test_create_rejects_duplicate_email_case_insensitive(self):
        self.create_employee()
        res = self.client.post(self.list_url, employee_payload(email="RAVI.KUMAR@example.com"), format="json")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("email", res.data["errors"])

    def test_create_rejects_missing_required_fields(self):
        res = self.client.post(self.list_url, {}, format="json")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        for field in ["name", "email", "phone_number", "department", "designation", "salary", "joining_date"]:
            self.assertIn(field, res.data["errors"])

    def test_create_rejects_invalid_values(self):
        future = (date.today() + timedelta(days=5)).isoformat()
        res = self.client.post(
            self.list_url,
            employee_payload(email="not-an-email", phone_number="12ab", salary="-10", joining_date=future),
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        for field in ["email", "phone_number", "salary", "joining_date"]:
            self.assertIn(field, res.data["errors"])

    # ---------- List / pagination ----------
    def test_list_is_paginated(self):
        for i in range(12):
            self.create_employee(email=f"user{i}@example.com")
        res = self.client.get(self.list_url)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 12)
        self.assertEqual(len(res.data["results"]), 10)
        self.assertIsNotNone(res.data["next"])
        res2 = self.client.get(self.list_url, {"page": 2})
        self.assertEqual(len(res2.data["results"]), 2)

    def test_invalid_page_returns_404(self):
        res = self.client.get(self.list_url, {"page": 99})
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)

    # ---------- Retrieve ----------
    def test_retrieve_employee(self):
        emp = self.create_employee()
        res = self.client.get(self.detail_url(emp.id))
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["name"], "Ravi Kumar")

    def test_retrieve_missing_employee_returns_404(self):
        res = self.client.get(self.detail_url(9999))
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)

    # ---------- Update ----------
    def test_full_update(self):
        emp = self.create_employee()
        res = self.client.put(
            self.detail_url(emp.id), employee_payload(designation="Senior Backend Developer"), format="json"
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        emp.refresh_from_db()
        self.assertEqual(emp.designation, "Senior Backend Developer")

    def test_partial_update_keeping_same_email(self):
        emp = self.create_employee()
        res = self.client.patch(
            self.detail_url(emp.id), {"salary": "60000.00", "email": emp.email}, format="json"
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        emp.refresh_from_db()
        self.assertEqual(str(emp.salary), "60000.00")

    def test_update_to_another_employees_email_is_rejected(self):
        self.create_employee(email="first@example.com")
        second = self.create_employee(email="second@example.com")
        res = self.client.patch(self.detail_url(second.id), {"email": "first@example.com"}, format="json")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    # ---------- Delete ----------
    def test_delete_employee(self):
        emp = self.create_employee()
        res = self.client.delete(self.detail_url(emp.id))
        self.assertEqual(res.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Employee.objects.filter(id=emp.id).exists())

    def test_delete_missing_employee_returns_404(self):
        res = self.client.delete(self.detail_url(9999))
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)

    # ---------- Search & filter ----------
    def test_search_by_name_email_department(self):
        self.create_employee(name="Ravi Kumar", email="ravi@example.com", department="Engineering")
        self.create_employee(name="Priya Sharma", email="priya@corp.com", department="HR")
        self.assertEqual(self.client.get(self.list_url, {"search": "priya"}).data["count"], 1)
        self.assertEqual(self.client.get(self.list_url, {"search": "corp.com"}).data["count"], 1)
        self.assertEqual(self.client.get(self.list_url, {"search": "engineer"}).data["count"], 1)

    def test_filter_by_department_and_designation(self):
        self.create_employee(email="a@example.com", department="Engineering", designation="Backend Developer")
        self.create_employee(email="b@example.com", department="Engineering", designation="QA Engineer")
        self.create_employee(email="c@example.com", department="HR", designation="Recruiter")
        res = self.client.get(self.list_url, {"department": "engineering"})
        self.assertEqual(res.data["count"], 2)
        res = self.client.get(
            self.list_url, {"department": "Engineering", "designation": "qa engineer"}
        )
        self.assertEqual(res.data["count"], 1)

    # ---------- Errors ----------
    def test_unknown_endpoint_returns_json_404(self):
        res = self.client.get("/api/does-not-exist/")
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)
