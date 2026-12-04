from rest_framework import viewsets

from .filters import EmployeeFilter
from .models import Employee
from .serializers import EmployeeSerializer


class EmployeeViewSet(viewsets.ModelViewSet):
    """
    One class gives all CRUD endpoints:

    GET    /api/employees/        -> list (paginated, searchable, filterable)
    POST   /api/employees/        -> create
    GET    /api/employees/{id}/   -> retrieve
    PUT    /api/employees/{id}/   -> full update
    PATCH  /api/employees/{id}/   -> partial update
    DELETE /api/employees/{id}/   -> delete
    """

    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer

    # ?department=Engineering&designation=Backend%20Developer  (exact match, case-insensitive)
    filterset_class = EmployeeFilter
    # ?search=ravi  -> matches name, email or department
    search_fields = ["name", "email", "department"]
    # ?ordering=-salary
    ordering_fields = ["id", "name", "salary", "joining_date"]
    ordering = ["id"]
