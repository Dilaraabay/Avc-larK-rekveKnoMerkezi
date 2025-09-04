# Student Reservation and Training Management System

This project provides a basic Flask backend for managing student registrations, logins, course selection, and class reservations for a water sports training center.

## Features
- Student registration with profile information
- Login using phone number and password
- Course listing (Rowing and Canoe)
- Reservation creation with schedule and capacity rules
- Reservation cancellation respecting time constraints

## Running
```
pip install -r requirements.txt
flask --app app:create_app run
```

## Tests
```
pytest
```
