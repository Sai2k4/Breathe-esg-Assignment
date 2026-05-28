from django.utils import timezone
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .models import Tenant, SourceUpload, ActivityRecord, AuditLog
from .serializers import ActivityRecordSerializer, AuditLogSerializer
from .parsers import parse_sap_csv, parse_utility_csv, parse_travel_csv


def get_default_tenant():
    tenant, _ = Tenant.objects.get_or_create(name="Acme Manufacturing")
    return tenant


def save_records(records, tenant, upload):
    created = []

    for item in records:
        record = ActivityRecord.objects.create(
            tenant=tenant,
            upload=upload,
            source_file_name=upload.file_name,
            **item
        )

        AuditLog.objects.create(
            record=record,
            action="INGESTED",
            old_value=None,
            new_value=item,
            user_name="system"
        )

        created.append(record)

    return created


@api_view(["POST"])
def upload_sap(request):
    file = request.FILES.get("file")

    if not file:
        return Response({"error": "No file uploaded"}, status=status.HTTP_400_BAD_REQUEST)

    tenant = get_default_tenant()

    upload = SourceUpload.objects.create(
        tenant=tenant,
        source_type="SAP",
        file_name=file.name
    )

    records = parse_sap_csv(file)
    created = save_records(records, tenant, upload)

    upload.total_rows = len(records)
    upload.success_rows = len(created)
    upload.failed_rows = 0
    upload.save()

    return Response({
        "message": "SAP file uploaded successfully",
        "rows_created": len(created)
    })


@api_view(["POST"])
def upload_utility(request):
    file = request.FILES.get("file")

    if not file:
        return Response({"error": "No file uploaded"}, status=status.HTTP_400_BAD_REQUEST)

    tenant = get_default_tenant()

    upload = SourceUpload.objects.create(
        tenant=tenant,
        source_type="UTILITY",
        file_name=file.name
    )

    records = parse_utility_csv(file)
    created = save_records(records, tenant, upload)

    upload.total_rows = len(records)
    upload.success_rows = len(created)
    upload.failed_rows = 0
    upload.save()

    return Response({
        "message": "Utility file uploaded successfully",
        "rows_created": len(created)
    })


@api_view(["POST"])
def upload_travel(request):
    file = request.FILES.get("file")

    if not file:
        return Response({"error": "No file uploaded"}, status=status.HTTP_400_BAD_REQUEST)

    tenant = get_default_tenant()

    upload = SourceUpload.objects.create(
        tenant=tenant,
        source_type="TRAVEL",
        file_name=file.name
    )

    records = parse_travel_csv(file)
    created = save_records(records, tenant, upload)

    upload.total_rows = len(records)
    upload.success_rows = len(created)
    upload.failed_rows = 0
    upload.save()

    return Response({
        "message": "Travel file uploaded successfully",
        "rows_created": len(created)
    })


@api_view(["GET"])
def records_list(request):
    records = ActivityRecord.objects.all().order_by("-created_at")
    serializer = ActivityRecordSerializer(records, many=True)
    return Response(serializer.data)


@api_view(["PATCH"])
def update_record(request, record_id):
    try:
        record = ActivityRecord.objects.get(id=record_id)
    except ActivityRecord.DoesNotExist:
        return Response({"error": "Record not found"}, status=404)

    if record.status == "LOCKED":
        return Response({"error": "Locked records cannot be edited"}, status=400)

    old_value = ActivityRecordSerializer(record).data

    serializer = ActivityRecordSerializer(record, data=request.data, partial=True)

    if serializer.is_valid():
        serializer.save(edited_by="analyst")

        AuditLog.objects.create(
            record=record,
            action="EDITED",
            old_value=old_value,
            new_value=serializer.data,
            user_name="analyst"
        )

        return Response(serializer.data)

    return Response(serializer.errors, status=400)


@api_view(["POST"])
def approve_record(request, record_id):
    try:
        record = ActivityRecord.objects.get(id=record_id)
    except ActivityRecord.DoesNotExist:
        return Response({"error": "Record not found"}, status=404)

    old_status = record.status

    if record.status == "LOCKED":
        return Response({"error": "Locked record cannot be approved again"}, status=400)

    record.status = "APPROVED"
    record.approved_by = "analyst"
    record.approved_at = timezone.now()
    record.save()

    AuditLog.objects.create(
        record=record,
        action="APPROVED",
        old_value={"status": old_status},
        new_value={"status": record.status},
        user_name="analyst"
    )

    return Response({"message": "Record approved"})


@api_view(["POST"])
def reject_record(request, record_id):
    try:
        record = ActivityRecord.objects.get(id=record_id)
    except ActivityRecord.DoesNotExist:
        return Response({"error": "Record not found"}, status=404)

    old_status = record.status

    if record.status == "LOCKED":
        return Response({"error": "Locked record cannot be rejected"}, status=400)

    record.status = "REJECTED"
    record.save()

    AuditLog.objects.create(
        record=record,
        action="REJECTED",
        old_value={"status": old_status},
        new_value={"status": record.status},
        user_name="analyst"
    )

    return Response({"message": "Record rejected"})


@api_view(["POST"])
def lock_record(request, record_id):
    try:
        record = ActivityRecord.objects.get(id=record_id)
    except ActivityRecord.DoesNotExist:
        return Response({"error": "Record not found"}, status=404)

    if record.status != "APPROVED":
        return Response({"error": "Only approved records can be locked"}, status=400)

    old_status = record.status

    record.status = "LOCKED"
    record.locked_at = timezone.now()
    record.save()

    AuditLog.objects.create(
        record=record,
        action="LOCKED_FOR_AUDIT",
        old_value={"status": old_status},
        new_value={"status": record.status},
        user_name="analyst"
    )

    return Response({"message": "Record locked for audit"})


@api_view(["GET"])
def audit_logs(request):
    logs = AuditLog.objects.all().order_by("-created_at")
    serializer = AuditLogSerializer(logs, many=True)
    return Response(serializer.data)