from datetime import datetime, timedelta
import os
import csv
from extensions import celery, db
from models.user import User
from models.trek import Trek
from models.booking import Booking
from models.notification import Notification

@celery.task
def daily_reminder_task():
    today = datetime.utcnow()
    three_days_from_now = today + timedelta(days=3)
    
    treks = Trek.query.filter(Trek.start_date >= today, Trek.start_date <= three_days_from_now).all()
    for trek in treks:
        bookings = Booking.query.filter_by(trek_id=trek.id, booking_status='Booked').all()
        for b in bookings:
            user = b.user
            if user:
                print(f"EMAIL REMINDER TO {user.email}: Hello {user.name}, your trek '{trek.trek_name}' at {trek.location} starts on {trek.start_date.strftime('%Y-%m-%d')}. Details: {trek.description or 'None'}")
    return "Daily reminders processed"

@celery.task
def monthly_report_task():
    total_treks = Trek.query.count()
    total_bookings = Booking.query.count()
    
    total_slots = db.session.query(db.func.sum(Trek.total_slots)).scalar() or 0
    booked_slots = Booking.query.filter(Booking.booking_status.in_(['Booked', 'Completed'])).count()
    participation_rate = (booked_slots / total_slots * 100) if total_slots > 0 else 0
    
    popular = db.session.query(
        Trek.trek_name, db.func.count(Booking.id).label('booking_count')
    ).join(Booking).group_by(Trek.id).order_by(db.desc('booking_count')).first()
    
    most_popular_trek = popular[0] if popular else "None"
    
    report_html = f"""
    <html>
      <head>
        <title>Monthly Trekking Report</title>
      </head>
      <body>
        <h2>Trekking Management Application - Monthly Admin Report</h2>
        <hr/>
        <p><strong>Total Treks:</strong> {total_treks}</p>
        <p><strong>Total Bookings:</strong> {total_bookings}</p>
        <p><strong>Participation Rate:</strong> {participation_rate:.2f}%</p>
        <p><strong>Most Popular Trek:</strong> {most_popular_trek}</p>
      </body>
    </html>
    """
    
    base_dir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
    reports_dir = os.path.join(base_dir, 'reports')
    if not os.path.exists(reports_dir):
        os.makedirs(reports_dir)
        
    report_path = os.path.join(reports_dir, f"monthly_report_{datetime.utcnow().strftime('%Y_%m')}.html")
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report_html)
        
    print(f"Monthly HTML report generated at: {report_path}")
    return "Monthly report completed"

@celery.task
def export_user_csv_task(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return "User not found"

    bookings = Booking.query.filter_by(user_id=user_id).all()
    
    base_dir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
    exports_dir = os.path.join(base_dir, '..', 'frontend', 'public', 'exports')
    if not os.path.exists(exports_dir):
        os.makedirs(exports_dir)
        
    filename = f"trek_history_{user_id}.csv"
    filepath = os.path.join(exports_dir, filename)
    
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['User ID', 'Trek Name', 'Location', 'Booking Status', 'Booking Date', 'Start Date', 'End Date'])
        for b in bookings:
            if not b.trek:
                continue
            writer.writerow([
                user_id,
                b.trek.trek_name,
                b.trek.location,
                b.booking_status,
                b.booking_date.strftime('%Y-%m-%d %H:%M'),
                b.trek.start_date.strftime('%Y-%m-%d'),
                b.trek.end_date.strftime('%Y-%m-%d')
            ])
            
    notification = Notification(
        user_id=user_id,
        message=f"Your trek history export is ready. Download it [here](/exports/{filename}).",
        type="Export",
        is_read=False
    )
    db.session.add(notification)
    db.session.commit()
    
    print(f"Export CSV completed for user {user_id} at {filepath}")
    return f"/exports/{filename}"
