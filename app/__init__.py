from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_apscheduler import APScheduler
from flask_mail import Mail

db = SQLAlchemy()
login_manager = LoginManager()
scheduler = APScheduler()
mail = Mail()

from .models import User  # okay to import here

def create_app():
    app = Flask(__name__)
    app.config.from_object('config.Config')

    db.init_app(app)
    login_manager.init_app(app)
    mail.init_app(app)
    scheduler.init_app(app)

    login_manager.login_view = 'login'

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    with app.app_context():
        from . import routes
        from . import tasks  # This is fine, but don't import check_expiry at the file top

        # Import check_expiry here to avoid circular import
        from .tasks import check_expiry

        # Register the scheduled job here
        scheduler.add_job(
            id='check_expiry',
            func=lambda: check_expiry(app),  # Pass app context
            trigger='cron',
            hour='8,20',
            minute=0
        )

   
    return app
