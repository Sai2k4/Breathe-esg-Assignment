from rest_framework import serializers
from .models import Tenant, SourceUpload, ActivityRecord, AuditLog, EmissionFactor


class TenantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tenant
        fields = "__all__"


class SourceUploadSerializer(serializers.ModelSerializer):
    class Meta:
        model = SourceUpload
        fields = "__all__"


class ActivityRecordSerializer(serializers.ModelSerializer):
    tenant_name = serializers.CharField(source="tenant.name", read_only=True)

    class Meta:
        model = ActivityRecord
        fields = "__all__"


class AuditLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditLog
        fields = "__all__"


class EmissionFactorSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmissionFactor
        fields = "__all__"