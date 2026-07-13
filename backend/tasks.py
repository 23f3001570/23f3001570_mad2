from celery_worker import celery_app
from models import db, User,CompanyProfile,StudentProfile,PlacementDrive,Application
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
import smtplib
from flask import render_template
from datetime import datetime, timedelta, timezone
import csv
import os

#---------------Configuring email------------------
SMTP_HOST = 'localhost'
SMTP_PORT = 1025
SENDER_EMAIL = 'example@ppa.com'
SENDER_PASSWORD = ''

def send_email(to_address,subject,body,content_type='text',attachment_path=None):
    msg = MIMEMultipart()
    msg['From'] = SENDER_EMAIL
    msg['To'] = to_address
    msg['Subject'] = subject

    if content_type == 'html':
        msg.attach(MIMEText(body, 'html'))
    else:
        msg.attach(MIMEText(body, 'plain'))

    if attachment_path and os.path.exists(attachment_path):
        with open(attachment_path, "rb") as f:
            part = MIMEApplication(f.read(), Name=os.path.basename(attachment_path))
        part['Content-Disposition'] = f'attachment; filename="{os.path.basename(attachment_path)}"'
        msg.attach(part)

    s = smtplib.SMTP(SMTP_HOST, SMTP_PORT)
    s.login(SENDER_EMAIL, SENDER_PASSWORD)
    s.send_message(msg)
    s.quit()
    return True

@celery_app.task()
def send_daily_remainders():
    users = User.query.all()
    applications = Application.query.all()
    for user in users:
        for application in applications:
            if application.student.user_id == user.id:
                message = f"Hello {application.student.full_name},\n\nThis is a reminder that you have an upcoming interview scheduled for the placement drive '{application.placement_drive.job_description}' with the company '{application.placement_drive.company.company_name}' on {application.interview_date}.\n\nBest regards,\nPlacement Portal Team"
                send_email(user.email, "Interview Reminder", message)
    return "Daily reminders sent successfully."

                    
@celery_app.task()
def send_monthly_report():
    total_drives = PlacementDrive.query.count()
    total_applied = Application.query.count()
    total_selected = Application.query.filter_by(status='Selected').count()
    
    html_content = f"""
    <h1>Monthly Placement Activity Report</h1>
    <ul>
        <li>Total Drives Conducted: {total_drives}</li>
        <li>Total Applications Received: {total_applied}</li>
        <li>Total Students Selected: {total_selected}</li>
    </ul>
    """
    send_email('admin@ppa.com', 'Monthly Placement Report', html_content, content_type='html')

@celery_app.task()
def send_interview_scheduled_mail(student_email, company_name, interview_date_str):
    message = f"Congratulations! {company_name} has scheduled an interview with you on {interview_date_str}."
    send_email(student_email, "Interview Scheduled!", message)

@celery_app.task()
def send_selection_mail(student_email, company_name):
    message = f"Congratulations! You have been selected by {company_name}. Please check your dashboard for further details."
    send_email(student_email, "Selection Notification", message)

@celery_app.task()
def export_student_csv(student_id, student_email):
    applications = Application.query.filter_by(student_id=student_id).all()
    filename = f"student_{student_id}_history.csv"

    with open(filename, 'w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(["Student ID","Company Name", "Drive Title", "Application Status", "Interview Date"])
        
        for app_record in applications:
            
            writer.writerow([
                app_record.student.id,
                app_record.placement_drive.company.company_name,
                app_record.placement_drive.job_description,
                app_record.status,
                app_record.interview_date
            ])
    send_email(
        to_address=student_email, 
        subject="Your Placement History CSV", 
        body="Please find attached your placement history CSV.", 
        content_type='plain',
        attachment_path=filename
    )
        