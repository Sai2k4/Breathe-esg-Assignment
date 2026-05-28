# Breathe ESG Tech Intern Assignment

This is a Django REST + React prototype for ESG data ingestion, normalization, analyst review, and audit locking.

## Features

- Upload SAP fuel/procurement CSV
- Upload utility electricity CSV
- Upload corporate travel CSV
- Normalize messy rows into common ActivityRecord model
- Assign Scope 1, Scope 2, Scope 3 categories
- Calculate sample CO2e values
- Flag suspicious rows
- Analyst dashboard
- Approve, reject, and lock records
- Audit log for record changes

## Tech Stack

- Django
- Django REST Framework
- React
- Vite
- SQLite for prototype

## Backend Setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install django djangorestframework django-cors-headers pandas python-dotenv
python manage.py migrate
python manage.py runserver