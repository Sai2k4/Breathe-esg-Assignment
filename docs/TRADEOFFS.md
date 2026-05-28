# TRADEOFFS.md

## 1. I did not build direct SAP integration

SAP supports multiple integration options such as OData, BAPI, and IDoc. For a 4-day prototype, direct SAP integration would add too much setup complexity.

I chose CSV upload because onboarding teams often start with exports.

Production improvement:
Add scheduled SAP OData ingestion with authentication and retry handling.

## 2. I did not parse PDF utility bills

Utility bills can be PDFs, but PDF parsing can be fragile because bill layouts differ by provider.

I chose portal CSV export because it gives structured meter, usage, and billing-period data.

Production improvement:
Add PDF extraction/OCR pipeline with human review.

## 3. I did not build full emission factor governance

I used sample emission factors inside code to demonstrate calculation.

Production improvement:
Emission factors should be stored with:
- factor source
- region
- year
- methodology
- version
- approval status

## 4. I did not build complex authentication

The prototype uses a default analyst flow.

Production improvement:
Add role-based access:
- uploader
- analyst
- approver
- auditor
- admin

## 5. I did not build duplicate detection

The prototype does not prevent duplicate uploads.

Production improvement:
Add hash-based file detection and row-level duplicate matching.