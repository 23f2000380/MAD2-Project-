import os
from flask import Flask, jsonify
from flask_cors import CORS
from config import Config
from extensions import db, jwt, cache, celery
from routes import auth_bp, admin_bp, staff_bp, trekker_bp
from models import User, Trek, Booking, StaffProfile
from datetime import datetime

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
        from flask import send_from_directory, render_template, request
        if path.startswith('api/'):
            return jsonify({'error': 'Endpoint not found'}), 404
        if path != "" and os.path.exists(os.path.join(app.static_folder, path)):
            return send_from_directory(app.static_folder, path)
        else:
            config_api_url = app.config.get('VUE_APP_API_URL') or f"{request.scheme}://{request.host}"
            return render_template(
                'index.html',
                api_url=config_api_url,
                site_title="TMA V2 — Trekking Management Application",
                site_description="Trekking Management Application - Manage, discover, and book trekking adventures."
            )

    # Seed Database on start
    with app.app_context():
        db.create_all()
        from seed import seed_data
        seed_data()
        
    return app


app = create_app()

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)
