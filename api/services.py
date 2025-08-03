from app import db
from api.models import User

class UserService:
    @staticmethod
    def get_all_users():
        return User.query.all()

    @staticmethod
    def get_user_by_id(user_id):
        return User.query.get(user_id)

    @staticmethod
    def get_user_by_email_or_username(identifier):
        return User.query.filter((User.email == identifier) | (User.username == identifier)).first()

    @staticmethod
    def search_users_by_name(name_query):
        return User.query.filter(User.username.like(f'%{name_query}%')).all()

    @staticmethod
    def create_user(data):
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')

        if not all([username, email, password]):
            return None, "Missing fields"
        if User.query.filter_by(email=email).first() or User.query.filter_by(username=username).first():
            return None, "User with this username or email already exists"

        new_user = User(username=username, email=email, password=password)
        db.session.add(new_user)
        db.session.commit()
        return new_user, None

    @staticmethod
    def update_user(user_id, data):
        user = UserService.get_user_by_id(user_id)
        if not user:
            return None, "User not found"

        if 'username' in data:
            user.username = data['username']
        if 'email' in data:
            user.email = data['email']

        db.session.commit()
        return user, None
    
    @staticmethod
    def delete_user(user_id):
        user = UserService.get_user_by_id(user_id)
        if not user:
            return False

        db.session.delete(user)
        db.session.commit()
        return True