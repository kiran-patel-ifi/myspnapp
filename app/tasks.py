from datetime import datetime, timedelta, date
from flask import current_app
from . import db
from .models import SPNEntry  # your model for entries
from flask_mail import Message, Mail
from . import scheduler

def send_email(subject, recipients, body):
    mail = Mail(current_app)
    msg = Message(subject=subject, recipients=recipients, body=body)
    mail.send(msg)

@scheduler.task('cron', id='check_expiry', hour='8,17', minute=27)
def check_expiry():
    """
    Runs every day twice: at 8:00 AM and 8:00 PM
    Checks expiry dates and sends notification emails.
    """
    from datetime import date
    with current_app.app_context():
     today = date.today()
     db_entries = SPNEntry.query.all()

    for entry in db_entries:
        days_to_expiry = (entry.date_expiry - today).days

        # Send emails for: 30, 15, 7 days before expiry and after expiry (daily)
        notify_days = [30, 15, 7]
        if days_to_expiry in notify_days or days_to_expiry < 0:
            subject = f"SPN Expiry Notification for {entry.spn_name}"
            body = f"The SPN for project '{entry.project_name}' is expiring on {entry.date_expiry}."
            recipients = [entry.dl_email, entry.owner_email]

            send_email(subject, recipients, body)
