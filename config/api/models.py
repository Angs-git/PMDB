# api/models.py
from django.db import models
from django.utils import timezone

class Customer(models.Model):
    customer_id = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=255)
    phone = models.CharField(max_length=20, db_index=True, null=True, blank=True)  # ← Add null=True, blank=True
    email = models.EmailField(max_length=255, blank=True, null=True, db_index=True)
    nationality = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        indexes = [
            models.Index(fields=['phone', 'email']),
        ]

    def __str__(self):
        return f"{self.customer_id} - {self.name}"


class Property(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='properties')
    project = models.CharField(max_length=255)
    unit = models.CharField(max_length=100)
    property_type = models.CharField(max_length=100, blank=True, null=True)
    registration_date = models.DateField(blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        unique_together = ['customer', 'project', 'unit']
        indexes = [
            models.Index(fields=['project', 'unit']),
        ]

    def __str__(self):
        return f"{self.project} - {self.unit}"


class UploadedFile(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    
    filename = models.CharField(max_length=255)
    file = models.FileField(upload_to='uploads/')
    upload_date = models.DateTimeField(default=timezone.now)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    row_count = models.IntegerField(default=0)
    processed_count = models.IntegerField(default=0)
    error_message = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.filename} - {self.status}"