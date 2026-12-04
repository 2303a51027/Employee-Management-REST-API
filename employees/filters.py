import django_filters

from .models import Employee


class EmployeeFilter(django_filters.FilterSet):
    """
    Enables:  /api/employees/?department=Engineering&designation=Backend Developer
    Matching is exact but case-insensitive ("engineering" == "Engineering").
    """

    department = django_filters.CharFilter(field_name="department", lookup_expr="iexact")
    designation = django_filters.CharFilter(field_name="designation", lookup_expr="iexact")

    class Meta:
        model = Employee
        fields = ["department", "designation"]
