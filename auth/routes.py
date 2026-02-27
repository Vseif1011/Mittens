from flask import Blueprint, request
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import (
    create_access_token,
    jwt_required,
    get_jwt_identity
)
from models import db, User

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


# -------- REGISTER --------
@auth_bp.route('/register', methods=['POST'])
def register():
    try:
        data = request.get_json()

        if not data:
            return {"message": "No input data provided"}, 400

        # Validate required fields
        if not data.get('name') or not data.get('email') or not data.get('password'):
            return {"message": "Name, email, and password are required"}, 400

        if User.query.filter_by(email=data.get('email')).first():
            return {"message": "Email already exists"}, 409

        user = User(
            name=data.get('name'),
            email=data.get('email'),
            password=generate_password_hash(data.get('password')),
            phone_number=data.get('phone_number'),
            address=data.get('address')
        )

        db.session.add(user)
        db.session.commit()

        access_token = create_access_token(identity=str(user.id))

        return {
            "message": "User registered successfully",
            "access_token": access_token,
            "user_id": user.id
        }, 201

    except Exception as e:
        db.session.rollback()
        return {"message": f"Internal server error: {str(e)}"}, 500

# -------- LOGIN --------
@auth_bp.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()

        if not data:
            return {"message": "No input data provided"}, 400

        if not data.get('email') or not data.get('password'):
            return {"message": "Email and password are required"}, 400

        user = User.query.filter_by(email=data.get('email')).first()

        if not user or not check_password_hash(user.password, data.get('password')):
            return {"message": "Invalid email or password"}, 401

        access_token = create_access_token(identity=str(user.id))

        return {
            "access_token": access_token,
            "user_id": user.id
        }, 200
    except Exception as e:
        return {"message": f"Internal server error: {str(e)}"}, 500


# -------- PROTECTED ROUTE --------
@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def me():
    user_id = get_jwt_identity()
    user = User.query.get_or_404(user_id)

    return {
        "id": user.id,
        "name": user.name,
        "email": user.email
    }
