from flask import Blueprint, request, jsonify
from api.services import UserService
from api.auth import token_required, generate_token
from api.validators import validate_user_data

api_bp = Blueprint('api', __name__)

@api_bp.route('/', methods=['GET'])
def health_check():
    """Health check endpoint to ensure the API is running."""
    return jsonify({"status": "API is running"}), 200

@api_bp.route('/users', methods=['GET'])
def get_all_users():
    users = UserService.get_all_users()
    return jsonify([user.to_dict() for user in users])

@api_bp.route('/user/<int:user_id>', methods=['GET'])
def get_user_by_id(user_id):
    user = UserService.get_user_by_id(user_id)
    if user:
        return jsonify(user.to_dict())
    return jsonify({"message": "User not found"}), 404

@api_bp.route('/users', methods=['POST'])
def create_user():
    data = request.get_json()
    is_valid, message = validate_user_data(data)
    if not is_valid:
        return jsonify({"message": message}), 400

    new_user, error = UserService.create_user(data)
    if error:
        return jsonify({"message": error}), 409
    
    return jsonify({"message": "User created successfully", "id": new_user.id}), 201

@api_bp.route('/user/<int:user_id>', methods=['PUT'])
@token_required
def update_user(user_id, current_user):
    if user_id != current_user.id:
        return jsonify({"message": "You can only update your own user data"}), 403

    data = request.get_json()
    if not data:
        return jsonify({"message": "No data provided"}), 400

    is_valid, message = validate_user_data(data, is_new=False)
    if not is_valid:
        return jsonify({"message": message}), 400

    updated_user, error = UserService.update_user(user_id, data)
    if not updated_user:
        return jsonify({"message": error}), 404
        
    return jsonify({"message": "User updated successfully"}), 200

@api_bp.route('/user/<int:user_id>', methods=['DELETE'])
@token_required
def delete_user(user_id, current_user):
    if user_id != current_user.id:
        return jsonify({"message": "You can only delete your own user data"}), 403
        
    if UserService.delete_user(user_id):
        return jsonify({"message": "User deleted successfully"}), 200
    
    return jsonify({"message": "User not found"}), 404

@api_bp.route('/search', methods=['GET'])
def search_users():
    name = request.args.get('name')
    if not name:
        return jsonify({"message": "Missing 'name' query parameter"}), 400
    
    users = UserService.search_users_by_name(name)
    return jsonify([user.to_dict() for user in users])

@api_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    user = UserService.get_user_by_email_or_username(username)
    if user and user.check_password(password):
        token = generate_token(user.id)
        return jsonify({"message": "Login successful", "token": token}), 200
    
    return jsonify({"message": "Invalid username or password"}), 401