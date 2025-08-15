from flask import render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from .models import SPNEntry
from werkzeug.security import check_password_hash
from .models import User
from . import db
from flask_login import logout_user, login_required
from flask import redirect, url_for, flash
from flask import current_app as app

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('add_entry'))  # Redirect logged-in users

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            flash('Logged in successfully.', 'success')
            next_page = request.args.get('next')
            return redirect(url_for('add_entry'))

        else:
            flash('Invalid username or password', 'danger')

    return render_template('login.html')

@app.route('/add', methods=['GET', 'POST'])
@login_required
def add_entry():
    if request.method == 'POST':
        spn_name = request.form.get('spn_name')
        project_name = request.form.get('project_name')
        date_created = request.form.get('date_created')
        date_expiry = request.form.get('date_expiry')
        dl_email = request.form.get('dl_email')
        owner_email = request.form.get('owner_email')

        if not (spn_name and project_name and date_created and date_expiry and dl_email and owner_email):
            flash('Please fill in all fields.', 'danger')
        else:
            entry = SPNEntry(
                user_id=current_user.id,
                spn_name=spn_name,
                project_name=project_name,
                date_created=date_created,
                date_expiry=date_expiry,
                dl_email=dl_email,
                owner_email=owner_email
            )
            db.session.add(entry)
            db.session.commit()
            flash('SPN entry added successfully!', 'success')
            return redirect(url_for('add_entry'))

    return render_template('add_entry.html')


@app.route('/')
@login_required
def home():
    return "Welcome, you are logged in!"

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'success')
    return redirect(url_for('login'))


from flask import current_app, redirect, url_for, flash
from flask_mail import Message
from . import mail
from flask_login import login_required

@app.route('/test-mail')
@login_required
def test_mail():
    msg = Message(
        subject="Test Email from SPN App",
        body="This is a test email sent from your Flask application.",
        recipients=["mits.rose@gmail.com"],  # <-- Put your email here!
    )
    try:
        mail.send(msg)
        flash('Test email sent!', 'success')
    except Exception as e:
        flash(f'Email failed to send: {e}', 'danger')
    return redirect(url_for('add_entry'))

@app.route('/test-expiry-notifications')
@login_required
def test_expiry_notifications():
    from datetime import date
    today = date.today()
    notify_days = [7, 15, 30]
    entries = SPNEntry.query.all()
    to_notify = []
    for entry in entries:
        if entry.date_expiry:
            days_remaining = (entry.date_expiry - today).days
            if days_remaining in notify_days:
                to_notify.append(f"{entry.spn_name}: expires in {days_remaining} days")
    return "<br>".join(to_notify) or "No entries found."



