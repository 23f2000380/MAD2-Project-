import os
from flask import Flask, jsonify
from flask_cors import CORS
from config import Config
from extensions import db, jwt, cache, celery
from routes import auth_bp, admin_bp, staff_bp, trekker_bp
from models import User, Trek, Booking, StaffProfile
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

# Helper function to initialize Celery
def init_celery(app, celery_instance):
    use_redis = app.config.get('REDIS_AVAILABLE', False)
    celery_instance.conf.update(
        broker_url=app.config['CELERY_BROKER_URL'],
        result_backend=app.config['CELERY_RESULT_BACKEND'],
        timezone='UTC',
        broker_connection_retry_on_startup=use_redis,
        task_always_eager=not use_redis,
        task_eager_propagates=True
    )

    if use_redis:
        # Configure celery beat schedule only when a real broker is available.
        from celery.schedules import crontab
        celery_instance.conf.beat_schedule = {
            'daily-reminder-at-18': {
                'task': 'tasks.celery_worker.daily_reminder_task',
                'schedule': crontab(hour=18, minute=0)
            },
            'monthly-report-at-1st-9am': {
                'task': 'tasks.celery_worker.monthly_report_task',
                'schedule': crontab(day_of_month=1, hour=9, minute=0)
            }
        }

    class ContextTask(celery_instance.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)
    celery_instance.Task = ContextTask

def create_app(config_class=Config):
    app = Flask(__name__, static_folder='../frontend/dist', static_url_path='/', template_folder='../frontend/dist')
    app.config.from_object(config_class)
    
    # Enable CORS
    CORS(app)
    
    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)
    cache.init_app(app)
    
    # Bind Celery
    init_celery(app, celery)
    
    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(staff_bp)
    app.register_blueprint(trekker_bp)
    
    # Serve Frontend Single Page App (Vue CLI build)
    @app.route('/', defaults={'path': ''})
    @app.route('/<path:path>')
    def serve_frontend(path):
        import os
        from flask import send_from_directory
        if path.startswith('api/'):
            return jsonify({'error': 'Endpoint not found'}), 404
        if path != "" and os.path.exists(os.path.join(app.static_folder, path)):
            return send_from_directory(app.static_folder, path)
        else:
            index_path = os.path.join(app.static_folder, 'index.html')
            if not os.path.exists(index_path):
                return jsonify({
                    'error': 'Frontend not built. Run: cd frontend && npm install && npm run build'
                }), 503
            return send_from_directory(app.static_folder, 'index.html')

    # Seed Database on start
    with app.app_context():
        db.create_all()
        from seed import seed_data
        seed_data()

    # APScheduler: runs daily reminders and monthly report without needing Redis/Celery beat
    def run_daily_reminder():
        with app.app_context():
            from tasks.celery_worker import daily_reminder_task
            daily_reminder_task()

    def run_monthly_report():
        with app.app_context():
            from tasks.celery_worker import monthly_report_task
            monthly_report_task()

    scheduler = BackgroundScheduler()
    # Daily reminder at 18:00 UTC
    scheduler.add_job(run_daily_reminder, CronTrigger(hour=18, minute=0), id='daily_reminder', replace_existing=True)
    # Monthly report on 1st of each month at 09:00 UTC
    scheduler.add_job(run_monthly_report, CronTrigger(day=1, hour=9, minute=0), id='monthly_report', replace_existing=True)
    scheduler.start()

    return app


app = create_app()

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)
