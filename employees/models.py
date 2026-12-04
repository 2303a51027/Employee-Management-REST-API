from django.core.validators import MinValueValidator, RegexValidator
from django.db import models

phone_validator = RegexValidator(
    regex=r"^\+?[0-9]{10,15}$",
    message="Phone number must contain 10 to 15 digits and may start with '+'.",
)


class Employee(models.Model):
    """A single employee record stored in the database."""

    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=16, validators=[phone_validator])
    department = models.CharField(max_length=100, db_index=True)
    designation = models.CharField(max_length=100, db_index=True)
    salary = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(0)]
    )
    joining_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["id"]

    def save(self, *args, **kwargs):
        # Store emails in lowercase so "A@x.com" and "a@x.com" count as duplicates.
        if self.email:
            self.email = self.email.strip().lower()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.email})"
