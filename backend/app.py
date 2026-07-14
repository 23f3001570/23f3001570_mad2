from flask import Flask, jsonify,request
from models import db, User,CompanyProfile,StudentProfile,PlacementDrive,Application,Placement
from werkzeug.security import generate_password_hash, check_password_hash
from flask_cors import CORS
from flask_jwt_extended import JWTManager,create_access_token, jwt_required, get_jwt_identity,get_jwt
from datetime import datetime, timedelta, timezone
from flask_caching import Cache
import csv

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'your_jwt_secret_key'
#--------------------------------------caching----------------------------------------
app.config['CACHE_TYPE'] = 'RedisCache'
app.config['CACHE_REDIS_URL'] = 'redis://localhost:6379/0'
cache = Cache(app)

CORS(app) #for frontend and backend communications else routes wont work as expected..not saving data in db without this

db.init_app(app)

jwt = JWTManager(app)

#--------------------Register Routes for Student and Company--------------------#

@app.route('/api/student/register', methods=['POST'])
def student_register():
    data=request.get_json()

    if User.query.filter_by(username=data['username']).first():
        return jsonify({'message': 'Username already exists'}), 400
    
    user = User(
        username=data['username'],
        email=data['email'],
        password_hash=generate_password_hash(data['password']),
        role='student'
    )
    student= StudentProfile(
        user=user,
        full_name=data['fullName'],
        branch=data.get('branch', ''),
        cgpa=data.get('cgpa', 0.0)
    )
    db.session.add(user)
    db.session.add(student)
    db.session.commit()

    return jsonify({'message': 'User registered successfully'}), 201

@app.route('/api/company/register', methods=['POST'])
def company_register():
    data=request.get_json()

    if User.query.filter_by(username=data['username']).first():
        return jsonify({'message': 'Username already exists'}), 400
    
    user = User(
        username=data['username'],
        email=data['email'],
        password_hash=generate_password_hash(data['password']),
        role='company'
    )

    company_profile = CompanyProfile(
        user=user,
        company_name=data['officialName'],
        company_location=data.get('companyLocation', ''),
        company_website=data.get('companyWebsite', ''),
        company_description=data.get('shortDescription', ''),
    )
    db.session.add(user)
    db.session.add(company_profile)
    db.session.commit()

    return jsonify({'message': 'Company registered successfully'}), 201


#------------------------------Login Routes for Student, Company and Admin------------------------------#

@app.route('/api/student/login', methods=['POST'])
def student_login():
    data = request.get_json()
    user = User.query.filter_by(username=data['username']).first()

    if user and check_password_hash(user.password_hash, data['password']) and user.role == 'student':
        if not user.is_active:
            return jsonify({'message': 'Your account has been blacklisted. Please contact the administrator.'}), 403
        access_token = create_access_token(identity=str(user.id),additional_claims={'role': user.role})#converting to str for latest version
        return jsonify({'message': 'Login successful', 'data': {'username':user.username,'email':user.email,'role':user.role,'access_token':access_token}}), 200
        
    return jsonify({'message': 'Invalid username or password'}), 401

@app.route('/api/admin/login', methods=['POST'])
def admin_login():
    data = request.get_json()
    user = User.query.filter_by(username=data['username']).first()

    if user and check_password_hash(user.password_hash, data['password']) and user.role == 'admin':
        access_token = create_access_token(identity=str(user.id),additional_claims={'role': user.role})#converting to str for latest version
        return jsonify({'message': 'Login successful', 'data': {'username':user.username,'email':user.email,'role':user.role,'access_token':access_token}}), 200
    return jsonify({'message': 'Invalid username or password'}), 401

@app.route('/api/company/login', methods=['POST'])
def company_login():
    data = request.get_json()
    user = User.query.filter_by(username=data['username']).first()
    company_profile = CompanyProfile.query.filter_by(user_id=user.id).first() if user else None

    if user and check_password_hash(user.password_hash, data['password']) and user.role == 'company':
        if not company_profile.is_approved:
            return jsonify({'message': 'Waiting for approval....You can login once approved'}), 403
        else:
            if not user.is_active:
                return jsonify({'message': 'Your account has been blacklisted. Please contact the administrator.'}), 403
            access_token = create_access_token(identity=str(user.id),additional_claims={'role': user.role})#converting to str for latest version
            return jsonify({'message': 'Login successful', 'data': {'username':user.username,'email':user.email,'role':user.role,'access_token':access_token}}), 200
    return jsonify({'message': 'Invalid username or password'}), 401

# @app.route('/api/get-data', methods=['GET'])
# @jwt_required()
# def get_data():
#     content={
#         'Username': 'demoUser',
#         'api':'firstCall'
#     }
#     return jsonify(content)

#------------------------------------------------Dashboard Routes for Admin, Student and Company--------------------------------------------#

@app.route('/api/get-admin-data', methods=['GET'])
@jwt_required()
@cache.cached(timeout=60, query_string=True)
def get_admin_data():
    if get_jwt().get('role')!='admin':
        return jsonify({'message': 'Access denied,Admin only'}), 403
    users=User.query.all()
    students=StudentProfile.query.all()
    companies=CompanyProfile.query.all()
    drives=PlacementDrive.query.all()
    applications=Application.query.all()

    users_list = []
    for user in users:
        users_list.append({
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'role': user.role,
            'is_active': user.is_active
        })
        
    students_list = []
    for student in students:
        user=User.query.filter_by(id=student.user_id).first()
        students_list.append({
            'id': student.id,
            'user_id': student.user_id,
            'full_name': student.full_name,
            'branch': student.branch,
            'cgpa': student.cgpa,
            'is_active': user.is_active if user else None,
            'contact_number': student.contact_number,
            'address': student.address,
            'skills': student.skills,
            'graduation_year': student.graduation_year,
            'date_of_birth': student.date_of_birth.strftime('%Y-%m-%d') if student.date_of_birth else None
        })

    companies_list = []
    for company in companies:
        user=User.query.filter_by(id=company.user_id).first()
        companies_list.append({
            'id': company.id,
            'user_id': company.user_id,
            'company_name': company.company_name,
            'company_location': company.company_location,
            'company_website': company.company_website,
            'company_description': company.company_description,
            'is_approved': company.is_approved,
            'is_active': user.is_active if user else None
        })

    drives_list = []
    for drive in drives:
        company = CompanyProfile.query.get(drive.company_id)
        drives_list.append({
            'id': drive.id,
            'company_id': drive.company_id,
            'company_name': company.company_name if company else None,
            'job_description': drive.job_description,
            'min_cgpa': drive.min_cgpa,
            'branch_eligibility': drive.branch_eligibility,
            'drive_date': drive.drive_date.strftime('%Y-%m-%d') if drive.drive_date else None,
            'drive_location': drive.drive_location,
            'salary_package': drive.salary_package,
            'deadline': drive.application_deadline.strftime('%Y-%m-%d') if drive.application_deadline else None,
            'status': drive.status
        })
    applications_list = []
    for application in applications:
        student = StudentProfile.query.get(application.student_id)
        drive = PlacementDrive.query.get(application.placement_drive_id)
        company = CompanyProfile.query.get(drive.company_id) if drive else None
        applications_list.append({
            'id': application.id,
            'student_id': application.student_id,
            'placement_drive_id': application.placement_drive_id,
            'application_date': application.application_date.strftime('%Y-%m-%d') if application.application_date else None,
            'status': application.status,
            'student_name': student.full_name if student else None,
            'student_branch': student.branch if student else None,
            'student_cgpa': student.cgpa if student else None,
            'resume_link':student.skills if student else None,
            'job_description': drive.job_description if drive else None,
            'company_name': company.company_name if company else None,
            'salary_package': drive.salary_package if drive else None,
            'interview_date': application.interview_date.strftime('%Y-%m-%d') if application and application.interview_date else None
        })

    return jsonify({
            'users': users_list, 
            'students': students_list, 
            'companies': companies_list,
            'drives': drives_list,
            'applications': applications_list
        }), 200


@app.route('/api/student/dashboard', methods=['GET'])
@jwt_required()
@cache.cached(timeout=60, query_string=True)
def get_student_profile():
    if not get_jwt().get('role') or get_jwt().get('role').lower() != 'student':
        return jsonify({'message': 'Access denied, Student only'}), 403
    user_id = get_jwt_identity()
    user = User.query.filter_by(id=user_id).first()
    student = StudentProfile.query.filter_by(user_id=user.id).first()
    companies = CompanyProfile.query.join(User).filter(CompanyProfile.is_approved==True, User.is_active==True).all()
    approved_drives = PlacementDrive.query.join(CompanyProfile).join(User).filter(PlacementDrive.status == 'Approved', PlacementDrive.application_deadline >= datetime.now(timezone.utc), PlacementDrive.is_active == True,User.is_active == True).all()
    my_applications = Application.query.filter_by(student_id=student.id).all()
    applied_drive_ids = [app.placement_drive_id for app in my_applications]

    if not student:
        return jsonify({'message': 'Student profile not found'}), 404
    student_data = {
        'id': student.id,
        'user_id': student.user_id,
        'full_name': student.full_name,
        'branch': student.branch,
        'cgpa': student.cgpa,
        'date_of_birth': student.date_of_birth.strftime('%Y-%m-%d') if student.date_of_birth else None,
        'address': student.address,
        'skills': student.skills,
        'graduation_year': student.graduation_year,
        'contact_number': student.contact_number
    }
    user_data = {
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'role': user.role
    }
    companies_data = []
    for company in companies:
        companies_data.append({
            'id': company.id,
            'user_id': company.user_id,
            'company_name': company.company_name,
            'company_location': company.company_location,
            'company_website': company.company_website,
            'company_description': company.company_description,
        })
    drives_list = []
    # my_applications = Application.query.filter_by(student_id=student.id).all()
    application_dictionary = {app.placement_drive_id: app for app in my_applications}#for optimization
    for drive in approved_drives:
        eligibility_list = [branch.strip() for branch in drive.branch_eligibility.split(',')]
        is_eligible = student.cgpa >= drive.min_cgpa and (student.branch in eligibility_list)
        # is_eligible = student.cgpa >= drive.min_cgpa and (student.branch in drive.branch_eligibility)
        has_applied = drive.id in applied_drive_ids
        application = application_dictionary.get(drive.id)
        
        drives_list.append({
            'id': drive.id,
            'job_description': drive.job_description,
            'drive_date': drive.drive_date.strftime('%Y-%m-%d') if drive.drive_date else None,
            'drive_deadline': drive.application_deadline.strftime('%Y-%m-%d') if drive.application_deadline else None,
            'drive_location': drive.drive_location,
            'salary_package': drive.salary_package,
            'branch_eligibility': drive.branch_eligibility,
            'company_name': drive.company.company_name,
            'min_cgpa': drive.min_cgpa,
            'is_eligible': is_eligible,
            'has_applied': has_applied,
            'application_status': application.status if application else None,
            'interview_date': application.interview_date.strftime('%Y-%m-%d') if application and application.interview_date else None,
            'is_active': drive.is_active
        })

    return jsonify({
        'student': student_data,
        'companies': companies_data,
        'user': user_data,
        'drives': drives_list
    }), 200

@app.route('/api/company/dashboard', methods=['GET'])
@jwt_required()
@cache.cached(timeout=60, query_string=True)
def company_dashboard():
    if not get_jwt().get('role') or get_jwt().get('role').lower() != 'company':
        return jsonify({'message': 'Access denied'}), 403
        
    user_id = get_jwt_identity()
    company = CompanyProfile.query.filter_by(user_id=user_id).first()
    user=User.query.filter_by(id=user_id).first()
    applications = Application.query.join(PlacementDrive).filter(PlacementDrive.company_id == company.id).all()
    
    if not company:
        return jsonify({'message': 'Company profile not found'}), 404
    company_data = {
        'id': company.id,
        'user_id': company.user_id,
        'company_name': company.company_name,
        'company_description': company.company_description,
        'company_location': company.company_location,
        'company_website': company.company_website,
        'is_approved': company.is_approved,
        'is_active': company.is_active
    }
    user_data = {
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'role': user.role,
        'is_active': user.is_active
    }
    drives = PlacementDrive.query.filter_by(company_id=company.id).all()
    drives_list=[]
    for drive in drives:
        drives_list.append({
            'id': drive.id,
            'company_id': drive.company_id,
            'drive_date': drive.drive_date.strftime('%Y-%m-%d') if drive.drive_date else None,
            'drive_location': drive.drive_location,
            'salary_package': drive.salary_package,
            'branch_eligibility': drive.branch_eligibility,
            'min_cgpa': drive.min_cgpa,
            'application_deadline': drive.application_deadline.strftime('%Y-%m-%d') if drive.application_deadline else None,
            'job_description': drive.job_description,
            'status': drive.status
        })
    applications_list=[]
    for application in applications:
        student = StudentProfile.query.get(application.student_id)
        drive = PlacementDrive.query.get(application.placement_drive_id)
        company = CompanyProfile.query.get(drive.company_id) if drive else None
        applications_list.append({
            'id': application.id,
            'student_id': application.student_id,
            'placement_drive_id': application.placement_drive_id,
            'application_date': application.application_date.strftime('%Y-%m-%d') if application.application_date else None,
            'status': application.status,
            'student_name': student.full_name if student else None,
            'student_branch': student.branch if student else None,
            'student_cgpa': student.cgpa if student else None,
            'resume_link':student.skills if student else None,
            'job_description': drive.job_description if drive else None,
            'company_name': company.company_name if company else None,
            'interview_date': application.interview_date.strftime('%Y-%m-%d') if application.interview_date else None,
            'drive_status': drive.status if drive else None
        })
    
    return jsonify({
        'company':company_data,
        'drives': drives_list,
        'user':user_data,
        'applications': applications_list
    }), 200


#--------------------------Admin functionalities --------------------------#

@app.route('/api/approve-company/<int:company_id>', methods=['POST'])
@jwt_required()
def approve_company(company_id):
    if get_jwt().get('role') != 'admin':
        return jsonify({'message': 'Access denied, Admin only'}), 403

    company = CompanyProfile.query.get(company_id)
    if not company:
        return jsonify({'message': 'Company not found'}), 404

    company.is_approved = True
    db.session.commit()

    return jsonify({'message': 'Company approved successfully'}), 200

@app.route('/api/revoke-company-approval/<int:company_id>', methods=['POST'])
@jwt_required()
def revoke_company_approval(company_id):
    if get_jwt().get('role') != 'admin':
        return jsonify({'message': 'Access denied, Admin only'}), 403

    company = CompanyProfile.query.get(company_id)
    if not company:
        return jsonify({'message': 'Company not found'}), 404

    company.is_approved = False
    db.session.commit()
    cache.clear() 
    return jsonify({'message': 'Company approval revoked successfully'}), 200

@app.route('/api/blacklist-student/<int:student_id>', methods=['PUT'])
@jwt_required()
def blacklist_student(student_id):
    if not get_jwt().get('role') or get_jwt().get('role').lower() != 'admin':
        return jsonify({'message': 'Access denied, Admin only'}), 403

    student = StudentProfile.query.get(student_id)
    if not student:
        return jsonify({'message': 'Student not found'}), 404
    user = User.query.filter_by(id=student.user_id).first()
    user.is_active = not user.is_active  # Toggle the is_active status
    db.session.commit()
    cache.clear() 

    return jsonify({'message': 'Student blacklisted successfully'}), 200

@app.route('/api/blacklist-company/<int:company_id>', methods=['PUT'])
@jwt_required()
def blacklist_company(company_id):
    if not get_jwt().get('role') or get_jwt().get('role').lower() != 'admin':
        return jsonify({'message': 'Access denied, Admin only'}), 403

    company = CompanyProfile.query.get(company_id)
    drive = PlacementDrive.query.filter_by(company_id=company.id,status='Approved').all() if company else None
    if not company:
        return jsonify({'message': 'Company not found'}), 404
    user = User.query.filter_by(id=company.user_id).first()
    user.is_active = not user.is_active  # Toggle the is_active status
    for d in drive:
        d.is_active = not d.is_active  # Toggle the is_active status of each drive
    db.session.commit()
    cache.clear() 

    return jsonify({'message': 'Company blacklisted successfully'}), 200

@app.route('/api/approve-drive/<int:drive_id>', methods=['PUT'])
@jwt_required()
def approve_drive(drive_id):
    if not get_jwt().get('role') or get_jwt().get('role').lower() != 'admin':
        return jsonify({'message': 'Access denied, Admin only'}), 403

    drive = PlacementDrive.query.get(drive_id)
    if not drive:
        return jsonify({'message': 'Drive not found'}), 404

    drive.status = 'Approved'
    db.session.commit()
    cache.clear()

    return jsonify({'message': 'Drive approved successfully!'}), 200


@app.route('/api/reject-drive/<int:drive_id>', methods=['PUT'])
@jwt_required()
def reject_drive(drive_id):
    if not get_jwt().get('role') or get_jwt().get('role').lower() != 'admin':
        return jsonify({'message': 'Access denied, Admin only'}), 403

    drive = PlacementDrive.query.get(drive_id)
    if not drive:
        return jsonify({'message': 'Drive not found'}), 404

    drive.status = 'Rejected'
    db.session.commit()
    cache.clear() 

    return jsonify({'message': 'Drive rejected successfully!'}), 200


#--------------------------Student functionalities --------------------------#

@app.route('/api/student/edit-profile', methods=['PUT'])
@jwt_required()
def edit_student_profile():
    if not get_jwt().get('role') or get_jwt().get('role').lower() != 'student':
        return jsonify({'message': 'Access denied, Student only'}), 403

    user_id = get_jwt_identity()
    student = StudentProfile.query.filter_by(user_id=user_id).first()

    if not student:
        return jsonify({'message': 'Student profile not found'}), 404

    data = request.get_json()
    student.full_name = data.get('full_name', student.full_name)
    student.branch = data.get('branch', student.branch)
    student.contact_number = data.get('contact_number', student.contact_number)
    dob_string = data.get('date_of_birth',student.date_of_birth)
    if dob_string:
        student.date_of_birth = datetime.strptime(dob_string, '%Y-%m-%d')
    student.address = data.get('address', student.address)
    student.cgpa = data.get('cgpa', student.cgpa)
    student.graduation_year = data.get('graduation_year', student.graduation_year)
    student.skills = data.get('skills', student.skills)

    db.session.commit()
    cache.clear() 

    return jsonify({'message': 'Profile updated successfully'}), 200

@app.route('/api/student/apply/<int:drive_id>', methods=['POST'])
@jwt_required()
def apply_to_drive(drive_id):
    if not get_jwt().get('role') or get_jwt().get('role').lower() != 'student':
        return jsonify({'message': 'Access denied, Company only'}), 403
    user_id = get_jwt_identity()
    student = StudentProfile.query.filter_by(user_id=user_id).first()

    existing_app = Application.query.filter_by(student_id=student.id, placement_drive_id=drive_id).first()
    if existing_app:
        return jsonify({'message': 'You have already applied for this drive!'}), 400
        
    new_application = Application(
        student_id=student.id,
        placement_drive_id=drive_id,
        application_date=datetime.now(timezone.utc),
        status='Applied'
    )
    db.session.add(new_application)
    db.session.commit()
    cache.clear() 
    
    return jsonify({'message': 'Application submitted successfully!'}), 201

@app.route('/api/student/export', methods=['POST'])
@jwt_required()
def export_student_data():
    if get_jwt().get('role').lower() != 'student':
        return jsonify({'message': 'Access denied'}), 403
        
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    student = StudentProfile.query.filter_by(user_id=user.id).first()
    from tasks import export_student_csv
    export_student_csv.delay(student.id, user.email)
    
    return jsonify({'message': 'Export finished! Check your inbox.'}), 200


#--------------------------Company functionalities --------------------------#

@app.route('/api/company/create-drive', methods=['POST'])
@jwt_required()
def create_drive():
    user_id = get_jwt_identity()
    company = CompanyProfile.query.filter_by(user_id=user_id).first()

    if not company.is_approved:
        return jsonify({'message': 'Cannot create drives until approved by Admin'}), 403
    if not get_jwt().get('role') or get_jwt().get('role').lower() != 'company':
        return jsonify({'message': 'Access denied, Company only'}), 403
        
    data = request.get_json()
    new_drive = PlacementDrive(
        company_id=company.id,
        drive_date=datetime.strptime(data.get('drive_date'), '%Y-%m-%d').date(),
        drive_location=data.get('drive_location'),
        job_description=data.get('job_description'),
        salary_package=float(data.get('salary_package')),
        branch_eligibility=data.get('branch_eligibility'),
        min_cgpa=float(data.get('minimum_cgpa')),
        application_deadline=datetime.strptime(data.get('application_deadline'), '%Y-%m-%d').date(),
        status='Pending' # MUST be approved by Admin later!
    )
    
    db.session.add(new_drive)
    db.session.commit()
    
    return jsonify({'message': 'Drive created successfully! Pending Admin approval.'}), 201


@app.route('/api/company/shortlist-student/<int:student_id>/<int:drive_id>', methods=['PUT'])
@jwt_required()
def shortlist_student(student_id, drive_id):
    if not get_jwt().get('role') or get_jwt().get('role').lower() != 'company':
        return jsonify({'message': 'Access denied, Company only'}), 403
    student = StudentProfile.query.filter_by(id=student_id).first()
    application = Application.query.filter_by(student_id=student_id, placement_drive_id=drive_id).first()
    if not student:
        return jsonify({'message': 'Student not found'}), 404
    if not application:
        return jsonify({'message': 'Application not found for this student and drive'}), 404
    application.status = 'Shortlisted'
    db.session.commit()
    return jsonify({'message': 'Student shortlisted successfully!'}), 200

@app.route('/api/company/reject-student/<int:student_id>/<int:drive_id>', methods=['PUT'])
@jwt_required()
def reject_student(student_id, drive_id):
    if not get_jwt().get('role') or get_jwt().get('role').lower() != 'company':
        return jsonify({'message': 'Access denied, Company only'}), 403
    student = StudentProfile.query.filter_by(id=student_id).first()
    application = Application.query.filter_by(student_id=student_id, placement_drive_id=drive_id).first()
    if not student:
        return jsonify({'message': 'Student not found'}), 404
    if not application:
        return jsonify({'message': 'Application not found for this student and drive'}), 404
    application.status = 'Rejected'
    db.session.commit()
    cache.clear() 
    return jsonify({'message': 'Student rejected successfully!'}), 200

@app.route('/api/company/select-student/<int:student_id>/<int:drive_id>', methods=['PUT'])
@jwt_required()
def select_student(student_id, drive_id):
    if not get_jwt().get('role') or get_jwt().get('role').lower() != 'company':
        return jsonify({'message': 'Access denied, Company only'}), 403
    student = StudentProfile.query.filter_by(id=student_id).first()
    application = Application.query.filter_by(student_id=student_id, placement_drive_id=drive_id).first()
    if not student:
        return jsonify({'message': 'Student not found'}), 404
    if not application:
        return jsonify({'message': 'Application not found for this student and drive'}), 404
    application.status = 'Selected'
    placement = Placement(
        student_id=student_id,
        placement_drive_id=drive_id,
        company_id=application.placement_drive.company_id,
        joining_date=datetime.now(timezone.utc),#can be set as a registration form and take date
        position=application.placement_drive.job_description,
        salary_package=application.placement_drive.salary_package,
        status='Placed',
    )
    db.session.add(placement)
    db.session.commit()
    cache.clear() 
    from tasks import send_selection_mail
    student_email = student.user.email
    company_name = application.placement_drive.company.company_name
    send_selection_mail.delay(student_email, company_name)
    return jsonify({'message': 'Student Selected successfully!'}), 200

@app.route('/api/company/schedule-interview/<int:student_id>/<int:drive_id>', methods=['PUT'])
@jwt_required()
def schedule_interview(student_id, drive_id):
    if not get_jwt().get('role') or get_jwt().get('role').lower() != 'company':
        return jsonify({'message': 'Access denied, Company only'}), 403
    company_id = get_jwt_identity()
    company = CompanyProfile.query.filter_by(user_id=company_id).first()
    student = StudentProfile.query.filter_by(id=student_id).first()
    application = Application.query.filter_by(student_id=student_id, placement_drive_id=drive_id).first()
    if not student:
        return jsonify({'message': 'Student not found'}), 404
    if not application:
        return jsonify({'message': 'Application not found for this student and drive'}), 404
    if application.status != 'Shortlisted':
        return jsonify({'message': 'Only shortlisted students can have interviews scheduled'}), 400
    data = request.get_json()
    interview_date = data.get('datetime')
    feedback = data.get('feedback')
    interview_date_time=datetime.strptime(interview_date, '%Y-%m-%dT%H:%M')
    if not interview_date_time or not feedback:
        return jsonify({'message': 'Interview date and feedback are required'}), 400
    student_email = student.user.email
    company_name = company.company_name
    application.interview_date = interview_date_time
    application.status = 'Interview Scheduled'
    application.feedback = feedback if feedback else application.feedback
    db.session.commit()
    from tasks import send_interview_scheduled_mail
    send_interview_scheduled_mail.delay(student_email, company_name, interview_date)
    return jsonify({'message': 'Interview scheduled successfully!'}), 200

@app.route('/api/company/close-drive/<int:drive_id>', methods=['PUT'])
@jwt_required()
def close_drive(drive_id):
    if not get_jwt().get('role') or get_jwt().get('role').lower() != 'company':
        return jsonify({'message': 'Access denied, Company only'}), 403

    drive = PlacementDrive.query.get(drive_id)
    drive.is_active = False
    drive.status = 'Closed'
    db.session.commit()
    cache.clear() 
    return jsonify({'message': 'Drive closed'}), 200



if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        if not User.query.filter_by(username='admin').first(): #if this condition not checked the code will try to create admin multiple times
            admin = User(username='admin',email='admin@ppa.com',password_hash=generate_password_hash('admin'),role='admin')
            db.session.add(admin)
            db.session.commit()
    app.run(debug=True)