from flask import Flask, jsonify,request
from models import db, User
from werkzeug.security import generate_password_hash, check_password_hash
from flask_cors import CORS
from flask_jwt_extended import JWTManager,create_access_token, jwt_required, get_jwt_identity,get_jwt

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'your_jwt_secret_key' 

CORS(app) #for frontend and backend communications else routes wont work as expected..not saving data in db without this

db.init_app(app)

jwt = JWTManager(app)

@app.route('/api/register', methods=['POST'])
def register():
    data=request.get_json()

    if User.query.filter_by(username=data['username']).first():
        return jsonify({'message': 'Username already exists'}), 400
    
    user = User(
        username=data['username'],
        email=data['email'],
        password=generate_password_hash(data['password']),
        role='student'
    )
    db.session.add(user)
    db.session.commit()

    return jsonify({'message': 'User registered successfully'}), 201

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    user = User.query.filter_by(username=data['username']).first()

    if user and check_password_hash(user.password, data['password']):
        access_token = create_access_token(identity=str(user.id))#converting to str for latest version
        return jsonify({'message': 'Login successful', 'data': {'username':user.username,'email':user.email,'role':user.role,'access_token':access_token}}), 200
        
    return jsonify({'message': 'Invalid username or password'}), 401

@app.route('/api/admin/login', methods=['POST'])
def admin_login():
    data = request.get_json()
    user = User.query.filter_by(username=data['username']).first()

    if user and check_password_hash(user.password, data['password']) and user.role == 'admin':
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
    content={
        'Username': 'AdminData',
        'api':'SecretAdminCall'
    }
    return jsonify(content)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        if not User.query.filter_by(username='admin').first(): #if this condition not checked the code will try to create admin multiple times
            admin = User(username='admin',email='admin@ppa.com',password=generate_password_hash('admin'),role='admin')
            db.session.add(admin)
            db.session.commit()
    app.run(debug=True)