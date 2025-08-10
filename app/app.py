from flask import Flask, redirect, render_template, request, session, abort
from flask_login import LoginManager, current_user, login_user, login_required, logout_user
from models import User
from dashboard import get_accounts
from login import get_user_by_credentials
from audit import log_action, log_system_action
from db import get_connection
from users import get_user_by_id
from admin import get_all_users
from scanner import real_time_scanner

# Citation for the following code (lines 16 to 74):
# Date: 14th July 2025
# Adapted from: Copilot Chat suggestion
# Source URL: \docs\Copilot-Chat-1.pdf
# AND
# Date: 16th July 2025
# Adapted from: Stack Overflow, flask-login question asked by Sorin Vladu
# Source URL: https://stackoverflow.com/questions/12075535/flask-login-cant-understand-how-it-works

app = Flask(__name__)

# We use a secret key to help us track sessions.
app.secret_key = 'yikcDCanXxKF7MtLqE2D09wMGamcOTdG'

# Citation for the following jinja2 extension:
# Date: 16th July 2025
# Adapted from: ChatGPT suggestion
# Source URL: \docs\ChatGPT-Chat-2.pdf
app.jinja_env.add_extension('jinja2.ext.do')

# --- Initialise LoginManager ---
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'


@login_manager.user_loader
def load_user(user_id):
    """
    Load a user by their user ID for Flask-Login.
    """
    user = get_user_by_id(user_id)
    if user:
        return User(id=user['id'], email=user['email'], is_admin=user.get('is_admin', False))
    return None


# --- Login route ---
@app.route('/', methods=['GET', 'POST'])
def login():
    """
    Handle user or admin login via email and password.
    """
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        # If the user attempted a SQL Injection attack, we log it.
        # We also run the scanner to get our alert generated.
        if ("'--" in email):
            log_system_action("SQL Injection Attack", request.remote_addr, f"Email: {email} | PW: {password}")
            alert_message = real_time_scanner()
            print(alert_message)

        user_data = get_user_by_credentials(email, password)
        if user_data:
            user = User(
                id=user_data['id'],
                email=user_data['email'],
                is_admin=user_data.get('is_admin', False)
            )

            login_user(user)
            session['user_id'] = user.id

            # If the login is valid, we want to set the session for the user.
            # Citation 7
            log_action(user.id, 'login_success', request.remote_addr, 'Logged in via app.py')

            return redirect('/admin' if user.is_admin else '/dashboard')

        log_action(None, 'login_failed', request.remote_addr, f'SQLi? Email: {email} | PW: {password}')
        return render_template('index.html', error="Invalid email or password.")

    return render_template('index.html')


# -- Insecure Admin Panel route --
# @app.route('/admin')
# def admin_panel():
#     admin = request.args.get('admin') == 'true'

#     if not admin:
#         return "Access denied: Admins only", 403
#     users = get_all_users()
#     return render_template('admin.html', users=users)

# -- Secure Admin Panel route --
@app.route('/admin')
@login_required
def admin_panel():
    if not current_user.is_admin:
        return "Access denied: Admins only", 403
    users = get_all_users()
    return render_template('admin.html', users=users)


# -- Logout route --
@app.route('/logout', methods=['GET'])
def logout():
    """
    Return user to main dashboard.
    """
    logout_user()
    session.clear()
    return redirect('/')


# --- Dashboard route ---
@app.route('/dashboard', methods=['GET'])
@login_required
def dashboard():
    """
    Display user accounts on the dashboard.
    """
    user_id = session.get('user_id') or getattr(current_user, 'id', None)
    if not user_id:
        return render_template('index.html')

    user = get_accounts(user_id)
    if user:
        return render_template('dashboard.html', user=user)
    return render_template('index.html', error="User not found.")


@app.route('/profile/<id>', methods=['GET'])
@login_required
def profile(id):
    """
    Render the profile page only for the authenticated user's own ID.
    """
    # Enforce ownership; deny by default if mismatch
    if str(current_user.id) != str(id):
        log_action(current_user.id, 'unauthorized_profile_access', request.remote_addr,
                   f'target_profile_id={id}')
        abort(403)
    return render_template('profile.html', id=id)


@app.route('/updateUserProfile', methods=['POST'])
@login_required
def updateUserProfile():
    """
    Update the authenticated user's own profile; reject attempts to target others.
    """
    client_id = request.form.get('user_id') or request.args.get('id')
    if client_id and str(client_id) != str(current_user.id):
        log_action(current_user.id, 'unauthorized_profile_update', request.remote_addr,
                   f'target_profile_id={client_id}')
        abort(403)
    return render_template('dashboard.html')


# --- Payment route ---
@app.route('/pay', methods=['GET'])
@login_required
def pay():
    user_id = session.get('user_id') or getattr(current_user, 'id', None)
    if not user_id:
        return redirect('/')

    user = get_accounts(user_id)
    if user:
        return render_template('pay.html', user=user)
    return redirect('/')


# --- Submit Payment route ---
SECURE_MODE = True  # Toggle between secure and insecure SQL mode


@app.route('/submit_payment', methods=['POST'])
@login_required
def submit_payment():
    payee_name = request.form.get('payee_name')
    account_number = request.form.get('account_number')
    routing_number = request.form.get('routing_number')
    address = request.form.get('address')
    amount = request.form.get('amount')
    payment_date = request.form.get('payment_date') or None
    pay_from = request.form.get('pay_from')  # This should be AccountID
    memo = request.form.get('memo') or ''

    # Derive user from session / current_user only
    user_id = session.get('user_id') or getattr(current_user, 'id', None)
    if not user_id:
        return redirect('/')

    if not all([payee_name, account_number, routing_number, amount, pay_from]):
        user = get_accounts(user_id)
        return render_template('pay.html', error="Missing required fields", user=user)

    conn = cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()

        if SECURE_MODE:
            cur.execute("""
                INSERT INTO transactions (
                    AccountID, Type, Amount, Description
                ) VALUES (%s, %s, %s, %s)
            """, (pay_from, 'payment', amount, memo))

            log_action(user_id, 'payment_scheduled_secure', request.remote_addr,
                       f'Scheduled ${amount} to {payee_name}')
        else:
            memo_sql = memo.replace("'", "''")
            raw_query = f"""
                INSERT INTO transactions (
                    AccountID, Type, Amount, Description
                ) VALUES ('{pay_from}', 'payment', {amount}, '{memo_sql}')
            """
            cur.execute(raw_query)
            log_action(user_id, 'payment_scheduled_insecure', request.remote_addr,
                       f'Scheduled ${amount} to {payee_name} (INSECURE)')

        conn.commit()
        log_action(
            user_id, 'payment_success', request.remote_addr,
            f'Payee: {payee_name} | Account: {account_number} | Amount: {amount} | Memo: {memo}'
        )
        return redirect("/dashboard")

    except Exception as e:
        print("Payment Error:", e)
        log_action(
            user_id, 'payment_failed', request.remote_addr,
            f'Payee: {payee_name} | Amount: {amount} | Memo: {memo} | Error: {str(e)}'
        )
        user = get_accounts(user_id)
        return render_template('pay.html', error="Error processing payment. Please try again.", user=user)
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()


# --- Run the Flask app ---
if __name__ == '__main__':
    app.run(host='0.0.0.0')
