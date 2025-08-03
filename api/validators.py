import re

def validate_user_data(data, is_new=True):
    """Validates user data for creation or update."""
    if not isinstance(data, dict):
        return False, "Invalid data format, expected JSON object"

    if is_new:
        if not all(k in data for k in ('username', 'email', 'password')):
            return False, "Missing required fields: username, email, and password"
        if len(data['password']) < 8:
            return False, "Password must be at least 8 characters long"
    
    if 'email' in data and not re.match(r"[^@]+@[^@]+\.[^@]+", data['email']):
        return False, "Invalid email format"
    
    return True, ""