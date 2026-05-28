from django.db import models
from django.contrib.auth.models import User


class Tenant(models.Model):
    name = models.CharField(max_length=255)

    def __str__(self):
        return self.name


class SourceUpload(models.Model):
    SOURCE_CHOICES = [
        ("SAP", "SAP"),
        ("UTILITY", "Utility"),
        ("TRAVEL", "Travel"),
    ]

    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    source_type = models.CharField(max_length=20, choices=SOURCE_CHOICES)
    file_name = models.CharField(max_length=255)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    total_rows = models.IntegerField(default=0)
    success_rows = models.IntegerField(default=0)
    failed_rows = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.source_type} - {self.file_name}"


class EmissionFactor(models.Model):
    category = models.CharField(max_length=100)
    unit = models.CharField(max_length=50)
    factor = models.FloatField()
    source_note = models.CharField(max_length=255)

    def __str__(self):
        return f"{self.category} - {self.factor} per {self.unit}"


class ActivityRecord(models.Model):
    SOURCE_CHOICES = [
        ("SAP", "SAP"),
        ("UTILITY", "Utility"),
        ("TRAVEL", "Travel"),
    ]

    SCOPE_CHOICES = [
        ("SCOPE_1", "Scope 1"),
        ("SCOPE_2", "Scope 2"),
        ("SCOPE_3", "Scope 3"),
    ]

    STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("FLAGGED", "Flagged"),
        ("APPROVED", "Approved"),
        ("REJECTED", "Rejected"),
        ("LOCKED", "Locked"),
    ]

    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    upload = models.ForeignKey(SourceUpload, on_delete=models.CASCADE, null=True, blank=True)

    source_type = models.CharField(max_length=20, choices=SOURCE_CHOICES)
    scope = models.CharField(max_length=20, choices=SCOPE_CHOICES)
    category = models.CharField(max_length=100)

    activity_date = models.DateField(null=True, blank=True)

    quantity = models.FloatField(null=True, blank=True)
    unit_original = models.CharField(max_length=50, blank=True)
    unit_normalized = models.CharField(max_length=50, blank=True)
    normalized_quantity = models.FloatField(null=True, blank=True)

    emission_factor = models.FloatField(null=True, blank=True)
    co2e = models.FloatField(null=True, blank=True)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="PENDING")
    warning = models.TextField(blank=True)

    source_file_name = models.CharField(max_length=255, blank=True)
    raw_payload = models.JSONField(default=dict)

    edited_by = models.CharField(max_length=255, blank=True)
    approved_by = models.CharField(max_length=255, blank=True)
    approved_at = models.DateTimeField(null=True, blank=True)

    locked_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class AuditLog(models.Model):
    record = models.ForeignKey(ActivityRecord, on_delete=models.CASCADE, related_name="audit_logs")
    action = models.CharField(max_length=100)
    old_value = models.JSONField(null=True, blank=True)
    new_value = models.JSONField(null=True, blank=True)
    user_name = models.CharField(max_length=255, default="analyst")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.action} - Record {self.record.id}"