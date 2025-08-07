from flask_login import UserMixin

# Date: 16th July 2025
# Adapted from: Stack Overflow, flask-login question asked by Sorin Vladu
# Source URL: https://stackoverflow.com/questions/12075535/flask-login-cant-understand-how-it-works

class User(UserMixin):
    """
    User class for Flask-Login integration.
    """
    def __init__(self, id, email, is_admin=False):
        self.id = id
        self.email = email
        self.is_admin = is_admin

    def get_id(self):
        return str(self.id)
