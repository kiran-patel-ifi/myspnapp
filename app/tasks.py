from flask_mail import Message
from . import mail
from datetime import date
from .models import SPNEntry
from flask import current_app

def send_expiry_notification(spn_entry, days):
    subject = f"SPN Expiry Alert: '{spn_entry.spn_name}' expires in {days} days"
    body = f"""
Hello,

This is a reminder that the SPN '{spn_entry.spn_name}' for project '{spn_entry.project_name}' is expiring in {days} days on {spn_entry.date_expiry}.

Please take the necessary action if required.

Regards,
SPN Management System
"""
    recipients = [spn_entry.owner_email, spn_entry.dl_email]
    msg = Message(subject=subject, recipients=recipients, body=body)
    mail.send(msg)


def check_expiry(app):
    with app.app_context():
        today = date.today()
        notify_days = [7, 15, 30]  # Days before expiry to notify

        entries = SPNEntry.query.all()
        for entry in entries:
            if entry.date_expiry is None:
                continue
            days_remaining = (entry.date_expiry - today).days
            if days_remaining in notify_days:
                send_expiry_notification(entry, days_remaining)