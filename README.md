# ClientFlow CRM

A modern Django CRM web application for managing clients, projects, and invoices with a clean dashboard interface.

## Features

- Authentication with login and logout
- Client management with create, update, and delete
- Project management linked to clients
- Invoice generation with line items and automatic total calculation
- Dashboard metrics for clients, projects, invoices, and earnings
- Responsive sidebar-based dashboard UI

## Run locally

```powershell
.\.venv\Scripts\python manage.py migrate
.\.venv\Scripts\python manage.py createsuperuser
.\.venv\Scripts\python manage.py runserver
```

Then open `http://127.0.0.1:8000/`.
