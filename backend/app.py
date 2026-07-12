from flask import Flask, jsonify,request
from models import db, User,CompanyProfile,StudentProfile,PlacementDrive
from werkzeug.security import generate_password_hash, check_password_hash
from flask_cors import CORS
from flask_jwt_extended import JWTManager,create_access_token, jwt_required, get_jwt_identity,get_jwt
from datetime import datetime

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'your_jwt_secret_key' 

CORS(app) #for frontend and backend communications else routes wont work as expected..not saving data in db without this

db.init_app(app)

jwt = JWTManager(app)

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
        company_website=data.get('companyWebsite', '')
    )
    db.session.add(user)
    db.session.add(company_profile)
    db.session.commit()

    return jsonify({'message': 'Company registered successfully'}), 201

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

@app.route('/api/get-data', methods=['GET'])
@jwt_required()
def get_data():
    content={
        'Username': 'demoUser',
        'api':'firstCall'
    }
    return jsonify(content)


@app.route('/api/get-admin-data', methods=['GET'])
@jwt_required()
def get_admin_data():
    if get_jwt().get('role')!='admin':
        return jsonify({'message': 'Access denied,Admin only'}), 403
    users=User.query.all()
    students=StudentProfile.query.all()
    companies=CompanyProfile.query.all()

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

    return jsonify({
        'users': users_list, 
        'students': students_list, 
        'companies': companies_list
    }), 200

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

    return jsonify({'message': 'Company approval revoked successfully'}), 200

@app.route('/api/student/dashboard', methods=['GET'])
@jwt_required()
def get_student_profile():
    if not get_jwt().get('role') or get_jwt().get('role').lower() != 'student':
        return jsonify({'message': 'Access denied, Student only'}), 403
    user_id = get_jwt_identity()
    user = User.query.filter_by(id=user_id).first()
    student = StudentProfile.query.filter_by(user_id=user.id).first()
    companies = CompanyProfile.query.filter_by(is_approved=True).all()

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

    return jsonify({
        'student': student_data,
        'companies': companies_data,
        'user': user_data
    }), 200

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

    return jsonify({'message': 'Profile updated successfully'}), 200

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

    return jsonify({'message': 'Student blacklisted successfully'}), 200

@app.route('/api/blacklist-company/<int:company_id>', methods=['PUT'])
@jwt_required()
def blacklist_company(company_id):
    if not get_jwt().get('role') or get_jwt().get('role').lower() != 'admin':
        return jsonify({'message': 'Access denied, Admin only'}), 403

    company = CompanyProfile.query.get(company_id)
    if not company:
        return jsonify({'message': 'Company not found'}), 404
    user = User.query.filter_by(id=company.user_id).first()
    user.is_active = not user.is_active  # Toggle the is_active status
    db.session.commit()

    return jsonify({'message': 'Company blacklisted successfully'}), 200


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        if not User.query.filter_by(username='admin').first(): #if this condition not checked the code will try to create admin multiple times
            admin = User(username='admin',email='admin@ppa.com',password_hash=generate_password_hash('admin'),role='admin')
            db.session.add(admin)
            db.session.commit()
    app.run(debug=True)