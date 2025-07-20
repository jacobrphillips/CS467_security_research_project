from flask import Flask, redirect, render_template, request
from flask_login import LoginManager
from models import User
from dashboard import get_accounts
from login import get_user_by_credentials
from audit import log_action

# Citation for the following code (lines 16 to 74):
# Date: 14th July 2025
# Adapted from: Copilot Chat suggestion
# Source URL: \docs\Copilot-Chat-1.pdf
# AND
# Date: 16th July 2025
# Adapted from: Stack Overflow, flask-login question asked by Sorin Vladu
# Source URL: https://stackoverflow.com/questions/12075535/flask-login-cant-understand-how-it-works

app = Flask(__name__)

# Citation for the following jinja2 extension:
# Date: 16th July 2025
# Adapted from: ChatGPT suggestion
# Source URL: \docs\ChatGPT-Chat-2.pdf
app.jinja_env.add_extension('jinja2.ext.do')

# --- Initialise LoginManager ---
login_manager = LoginManager()
login_manager.init_app(app)


@login_manager.user_loader
def load_user(user_id):
    """
    Load a user by their user ID for Flask-Login.
    """
    user = get_accounts(user_id)
    if user:
        return User(id=user['id'], email=user['email'])
    return None


# --- Login route ---
@app.route('/', methods=['GET', 'POST'])
def login():
    """
    Handle user login via email and password.
    """
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        user = get_user_by_credentials(email, password)
        if user:
            log_action(user['id'], 'login_success', request.remote_addr, 'Logged in via app.py')
            return redirect(f"/dashboard?id={user['id']}")
        else:
            log_action(None, 'login_failed', request.remote_addr, f'SQLi? Email: {email} | '
                                                                  f'PW: {password}')
            return render_template('index.html', error="Invalid email or password.")

    return render_template('index.html')


# --- Dashboard route ---
@app.route('/dashboard', methods=['GET'])
def dashboard():
    """
    Display user accounts on the dashboard.
    """
    user_id = request.args.get('id')
    if not user_id:
        return render_template('index.html', error="User does not exist.")

    user = get_accounts(user_id)
    if user:
        return render_template('dashboard.html', user=user)
    else:
        return render_template('index.html', error="User not found.")


# --- Run the Flask app ---
if __name__ == '__main__':
    app.run(host='0.0.0.0')
