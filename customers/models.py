from django.db import models
from django.contrib.auth.models import User

class Customer(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='customer_profile',
        help_text="The user account associated with this customer"
    )
    customer_type = models.CharField(
        max_length=15,
        blank=True,
        null=True,
        default="Retail Customer"
    )
    first_name = models.CharField(max_length=255)
    last_name = models.CharField(max_length=255)
    job_title = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Job title of the contact person"
    )
    company_name = models.CharField(max_length=255)
    company_address = models.TextField(help_text="Full address of the company")
    company_website = models.URLField(
        blank=True,
        null=True,
        help_text="Company website URL"
    )
    contact_email = models.EmailField(
        unique=True,
        help_text="Contact person's email address"
    )
    contact_phone = models.CharField(
        max_length=15,
        blank=True,
        null=True,
        help_text="Contact person's phone number"
    )
    secondary_contact_name = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Secondary contact person (if any)"
    )
    secondary_contact_email = models.EmailField(
        blank=True,
        null=True,
        help_text="Secondary contact email (if any)"
    )
    secondary_contact_phone = models.CharField(
        max_length=15,
        blank=True,
        null=True,
        help_text="Secondary contact phone (if any)"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    notes = models.TextField(
        blank=True,
        null=True,
        help_text="Additional notes about the company or contact"
    )

    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.company_name}"
