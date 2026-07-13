from celery import Celery,Task
from celery.schedules import crontab
from app import app

# broker-> store tasks queue , backend-> store results of tasks , include-> include the tasks.py and many file
celery_app = Celery('tasks',broker='redis://localhost:6379/1',backend='redis://localhost:6379/2',include=['tasks'])


class FlaskTask(Task):
    def __call__(self, *args, **kwargs):
        with app.app_context():
            return self.run(*args, **kwargs)
        
celery_app.Task = FlaskTask #since we are using flask app context in tasks.py so we need to use this class to run the tasks

celery_app.conf.timezone = 'Asia/Kolkata' #set timezone to IST

celery_app.conf.beat_schedule = {
    'daily-reminders': {
        'task': 'tasks.send_daily_remainders',
        'schedule': crontab(hour=17, minute=24),
        # 'schedule':5,
    },
    'monthly-admin-report': {
        'task': 'tasks.send_monthly_report',
        'schedule': crontab(minute=35, hour=17, day_of_month='13'),
        # 'schedule': 10,
    }
}