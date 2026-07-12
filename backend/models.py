from flask_sqlalchemy import SQLAlchemy
from datetime import datetime,timezone
db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    role= db.Column(db.String(20), nullable=False,default='student')
    is_active = db.Column(db.Boolean, default=True)

    def __repr__(self):
        return f'<User {self.username}>'
    
class CompanyProfile(db.Model):
    __tablename__ = 'company_profile'
    id= db.Column(db.Integer, primary_key=True)
    user_id= db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    company_name= db.Column(db.String(100), nullable=False)
    company_description= db.Column(db.Text)
    company_location= db.Column(db.String(100))
    company_website= db.Column(db.String(100))
    is_approved= db.Column(db.Boolean, default=False)
    is_active= db.Column(db.Boolean, default=True)

    user= db.relationship('User', backref=db.backref('company_profiles', uselist=False))
    def __repr__(self):
        return f'<CompanyProfile {self.company_name}>'
    
class StudentProfile(db.Model):
    __tablename__= 'student_profile'
    id= db.Column(db.Integer, primary_key=True)
    user_id= db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    full_name= db.Column(db.String(100), nullable=False)
    date_of_birth= db.Column(db.Date)
    contact_number= db.Column(db.String(20))
    address= db.Column(db.String(200))
    branch= db.Column(db.Text)
    cgpa= db.Column(db.Float)
    skills= db.Column(db.Text)
    graduation_year= db.Column(db.Integer)

    user= db.relationship('User', backref=db.backref('student_profiles', uselist=False))
    
    def __repr__(self):
        return f'<StudentProfile {self.full_name}>'
    
class PlacementDrive(db.Model):
    __tablename__= 'placement_drive'
    id= db.Column(db.Integer, primary_key=True)
    company_id= db.Column(db.Integer, db.ForeignKey('company_profile.id'), nullable=False)
    drive_date= db.Column(db.Date, nullable=False)
    drive_location= db.Column(db.String(100))
    job_description= db.Column(db.Text)
    salary_package= db.Column(db.Float)
    branch_eligibility= db.Column(db.Text)
    min_cgpa= db.Column(db.Float)
    application_deadline= db.Column(db.Date)
    status= db.Column(db.String(20), default='upcoming')
    is_active = db.Column(db.Boolean, default=True)

    company= db.relationship('CompanyProfile', backref=db.backref('placement_drives', lazy=True))

    def __repr__(self):
        return f'<PlacementDrive {self.id} - {self.company.company_name}>'
    
class Application(db.Model):
    __tablename__= 'application'
    id= db.Column(db.Integer, primary_key=True)
    student_id= db.Column(db.Integer, db.ForeignKey('student_profile.id'), nullable=False)
    placement_drive_id= db.Column(db.Integer, db.ForeignKey('placement_drive.id'), nullable=False)
    # application_date= db.Column(db.DateTime, default=datetime.utcnow)
    application_date= db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    status= db.Column(db.String(20), default='applied')  # applied, rejected, selected
    feedback = db.Column(db.Text)
    interview_date = db.Column(db.DateTime)

    student= db.relationship('StudentProfile', backref=db.backref('applications', lazy=True))
    placement_drive= db.relationship('PlacementDrive', backref=db.backref('applications', lazy=True))

    def __repr__(self):
        return f'<Application {self.id} - Student: {self.student.full_name}, Drive: {self.placement_drive.id}>'
    
class Placement(db.Model):
    __tablename__= 'placement'
    id= db.Column(db.Integer, primary_key=True)
    student_id= db.Column(db.Integer, db.ForeignKey('student_profile.id'), nullable=False)
    company_id= db.Column(db.Integer, db.ForeignKey('company_profile.id'), nullable=False)
    placement_drive_id= db.Column(db.Integer, db.ForeignKey('placement_drive.id'), nullable=False)
    joining_date= db.Column(db.String(20))
    position= db.Column(db.String(100))
    salary_package= db.Column(db.Float)
    status= db.Column(db.String(20), default='placed')  # placed, not_placed

    student= db.relationship('StudentProfile', backref=db.backref('placements', lazy=True))
    company= db.relationship('CompanyProfile', backref=db.backref('placements', lazy=True))
    placement_drive= db.relationship('PlacementDrive', backref=db.backref('placements', lazy=True))

    def __repr__(self):
        return f'<Placement {self.id} - Student: {self.student.full_name}, Drive: {self.placement_drive.id}>'