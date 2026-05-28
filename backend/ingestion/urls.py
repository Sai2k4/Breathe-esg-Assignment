from django.urls import path
from . import views

urlpatterns = [
    path("uploads/sap/", views.upload_sap),
    path("uploads/utility/", views.upload_utility),
    path("uploads/travel/", views.upload_travel),

    path("records/", views.records_list),
    path("records/<int:record_id>/", views.update_record),

    path("records/<int:record_id>/approve/", views.approve_record),
    path("records/<int:record_id>/reject/", views.reject_record),
    path("records/<int:record_id>/lock/", views.lock_record),

    path("audit-logs/", views.audit_logs),
]