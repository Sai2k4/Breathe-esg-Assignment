# MODEL.md

## Goal

The goal of this prototype is to ingest messy ESG activity data from multiple enterprise sources, normalize it into a common activity record model, and allow an analyst to review and approve the data before it is locked for audit.

The assignment asks for multi-tenancy, Scope 1/2/3 categorization, source-of-truth tracking, unit normalization, and audit trail. This model is designed around those requirements.

## Main Models

### Tenant

Represents a client company.

Fields:
- id
- name

Why:
The platform will serve multiple enterprise clients. Every uploaded file and activity record belongs to a tenant.

### SourceUpload

Represents one uploaded source file.

Fields:
- tenant
- source_type
- file_name
- uploaded_at
- total_rows
- success_rows
- failed_rows

Why:
This keeps track of where rows came from. If an auditor asks which file produced a record, we can trace it back.

### ActivityRecord

This is the normalized common ESG activity table.

Fields:
- tenant
- upload
- source_type
- scope
- category
- activity_date
- quantity
- unit_original
- unit_normalized
- normalized_quantity
- emission_factor
- co2e
- status
- warning
- source_file_name
- raw_payload
- edited_by
- approved_by
- approved_at
- locked_at
- created_at
- updated_at

Why:
SAP, utility, and travel data have different shapes. Instead of keeping separate final tables, all sources are converted into this common structure.

### AuditLog

Stores every important change.

Fields:
- record
- action
- old_value
- new_value
- user_name
- created_at

Why:
Approved ESG data may be audited. Analysts must be able to show what changed, when, and who changed it.

## Scope Mapping

### SAP fuel data

Mapped to Scope 1 because company fuel combustion is direct emissions.

Examples:
- Diesel
- Petrol

### Utility electricity data

Mapped to Scope 2 because purchased electricity is indirect energy emission.

Examples:
- kWh electricity usage

### Corporate travel data

Mapped to Scope 3 because business travel is part of value chain emissions.

Examples:
- Flights
- Hotels
- Ground transport

## Unit Normalization

The app stores both original and normalized units.

Examples:
- L, litre, liter -> litre
- KWH, kWh -> kWh
- KM, km -> km
- nights -> night

This is important because real client data may use inconsistent unit names.

## Source of Truth

The source of truth is preserved through:
- SourceUpload
- source_file_name
- raw_payload JSON
- created_at timestamp

Even if the normalized fields are edited, the original uploaded row remains in raw_payload.

## Review Workflow

Possible statuses:
- PENDING
- FLAGGED
- APPROVED
- REJECTED
- LOCKED

Rows with validation problems become FLAGGED.

Approved rows can be locked for audit.

Locked rows cannot be changed.

## Why this model is useful

This model is intentionally small but realistic. It supports:
- multiple clients
- multiple source types
- messy raw source data
- normalized ESG records
- analyst review
- audit traceability