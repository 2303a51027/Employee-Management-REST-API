from django.contrib import admin

from .models import Employee


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "email", "department", "designation", "salary", "joining_date")
    list_filter = ("department", "designation", "joining_date")
    search_fields = ("name", "email", "department")
    ordering = ("id",)
    readonly_fields = ("created_at", "updated_at")
    list_per_page = 25
