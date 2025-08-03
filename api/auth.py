import os
import jwt
from datetime import datetime, timedelta
from functools import wraps
from flask import request, jsonify
from api.services import UserService

def generate_token(user_id):
    """Generates a JWT token for a user."""
    secret_key = os.getenv('SECRET_KEY')
    if not secret_key:
        raise ValueError("SECRET_KEY environment variable is not set.")
    
    payload = {
        'user_id': user_id,
        'exp': datetime.utcnow() + timedelta(minutes=60),
        'iat': datetime.utcnow()
    }
    return jwt.encode(payload, secret_key, algorithm='HS256')

def token_required(f):
    """Decorator to protect routes that require a valid token."""
    @wraps(f)
    def decorated(*args, **kwargs):
        token_str = request.headers.get('Authorization')
        if not token_str:
            return jsonify({'message': 'Authorization token is missing!'}), 401
        
        try:
            token = token_str.split(" ")[1] # Assuming "Bearer <token>"
            secret_key = os.getenv('SECRET_KEY')
            if not secret_key:
                raise ValueError("SECRET_KEY environment variable is not set.")
            
            data = jwt.decode(token, secret_key, algorithms=['HS256'])
            current_user = UserService.get_user_by_id(data['user_id'])
            if not current_user:
                return jsonify({'message': 'User not found'}), 401
        except jwt.ExpiredSignatureError:
            return jsonify({'message': 'Token has expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'message': 'Token is invalid'}), 401
        except (IndexError, ValueError) as e:
            return jsonify({'message': 'Invalid Authorization header format'}), 401
        
        return f(current_user, *args, **kwargs)
    return decorated