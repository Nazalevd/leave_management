# Leave Management

A web app where employees request leave and an admin approves or rejects it. The interface is in Turkish.

## Features

**Employees**
- Set their own password at first login
- Request leave, with checks for past dates, overlapping requests and remaining days
- Cancel requests that are still pending

**Admins**
- Dashboard with employee count, pending requests and who is on leave today
- Add, edit and delete employees
- Approve or reject requests
- See approved leave on a calendar

## Built with

Python, Flask, SQLite, Bootstrap, FullCalendar

## Run it locally

```bash
git clone https://github.com/Nazalevd/leave_management.git
cd leave_management
pip install flask
python veritabani_olustur.py    # create the database
python kullanici_olustur.py     # create the demo admin and print the login
python ornek_veri_ekle.py       # optional: add sample employees
python app.py                   # http://127.0.0.1:5000
```

Sample employees log in with a personnel number such as `1001` and choose a password.

## Known limitations

This is a learning project. The secret key and the demo admin password are placeholders in the code, and debug mode is on, so change these before using it anywhere else.
