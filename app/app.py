from flask import Flask, redirect, render_template, request, session
from flask_login import LoginManager, current_user, login_user, login_required
# from flask_wtf import CSRFProtect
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


#csrf = CSRFProtect(app)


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

            # If the login is valid, we want to set the session for the user.
            # Citation 7
            session['id'] = user.id
            log_action(user.id, 'login_success', request.remote_addr, 'Logged in via app.py')

            if user.is_admin:
                return redirect('/admin')
            else:
                return redirect(f"/dashboard?id={user.id}")
        else:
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
    if request.args.get('admin') == 'true' or not current_user.is_admin:
        return "Access denied: Admins only", 403

    users = get_all_users()
    return render_template('admin.html', users=users)

# -- Logout route --
@app.route('/logout', methods=['GET'])
def logout():
    """
    Return user to main dashboard.
    """
    #Ensure user session is logged out completely to prevent attackers reusing
    #stale authentication data
    session.clear()
    return render_template('index.html')

# --- Dashboard route ---
@app.route('/dashboard', methods=['GET'])
def dashboard():
    """
    Display user accounts on the dashboard.
    """
    user_id = request.args.get('id')

    # We want to first check if the session is valid. This
    # Helps prevent attacks where the dashboard URL is modified
    # to bypass login. The attacker may just try to hit the dashboard
    # endpoint with random id values and successfully login.
    # Citation 7
    try:
        if (str(session['id']) == str(user_id)):
            user = get_accounts(user_id)

            if user:
                return render_template('dashboard.html', user=user)
            
            else:
                return render_template('index.html', error="User not found.")
 
    except KeyError:
        return render_template('index.html')

 
    return render_template('index.html', error="User does not exist.")
    

@app.route('/profile/<id>', methods=['GET'])
def profile(id):
    return render_template('profile.html', id=id)


@app.route('/updateUserProfile', methods = ['POST'])
def updateUserProfile():
    return render_template('dashboard.html')


# --- Payment route ---
@app.route('/pay', methods=['GET'])
def pay():
    user_id = request.args.get('id') or session.get('user_id')
    if not user_id:
        return redirect('/')

    user = get_accounts(user_id)
    if user:
        return render_template('pay.html', user=user)
    else:
        return redirect('/')


# --- Submit Payment route ---
SECURE_MODE = True  # Toggle between secure and insecure SQL mode


@app.route('/submit_payment', methods=['POST'])
def submit_payment():
    payee_name = request.form.get('payee_name')
    account_number = request.form.get('account_number')
    routing_number = request.form.get('routing_number')
    address = request.form.get('address')
    amount = request.form.get('amount')
    payment_date = request.form.get('payment_date') or None
    pay_from = request.form.get('pay_from')  # This should be AccountID
    memo = request.form.get('memo') or ''
    user_id = request.args.get('id') or session.get('user_id')

    if not user_id:
        return redirect('/')

    if not all([payee_name, account_number, routing_number, amount, pay_from]):
        user = get_accounts(user_id)
        return render_template('pay.html', error="Missing required fields", user=user)

    conn = None
    cur = None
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
            memo = memo.replace("'", "''")
            raw_query = f"""
                INSERT INTO transactions (
                    AccountID, Type, Amount, Description
                ) VALUES (
                    '{pay_from}', 'payment', {amount}, '{memo}'
                )
            """
            cur.execute(raw_query)

            log_action(user_id, 'payment_scheduled_insecure', request.remote_addr,
                       f'Scheduled ${amount} to {payee_name} (INSECURE)')

        conn.commit()
        log_action(
            user_id,
            'payment_success',
            request.remote_addr,
            f'Payee: {payee_name} | Account: {account_number} | Amount: {amount} | Memo: {memo}'
        )
        return redirect(f"/dashboard?id={user_id}")

    except Exception as e:
        print("Payment Error:", e)
        log_action(
            user_id,
            'payment_failed',
            request.remote_addr,
            f'Payee: {payee_name} | Amount: {amount} | Memo: {memo} | Error: {str(e)}'
        )
        user = get_accounts(user_id)
        return render_template('pay.html', error="Error processing payment. Please try again.", user=user)
    finally:
        if conn:
            cur.close()
            conn.close()

            
# --- Run the Flask app ---
if __name__ == '__main__':
    app.run(host='0.0.0.0')
