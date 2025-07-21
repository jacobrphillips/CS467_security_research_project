from flask import Flask, redirect, render_template, request, session
from flask_login import LoginManager
from flask_wtf import CSRFProtect
from models import User
from dashboard import get_accounts
from login import get_user_by_credentials
from audit import log_action
from db import get_connection


# Citation for the following code (lines 16 to 74):
# Date: 14th July 2025
# Adapted from: Copilot Chat suggestion
# Source URL: \docs\Copilot-Chat-1.pdf
# AND
# Date: 16th July 2025
# Adapted from: Stack Overflow, flask-login question asked by Sorin Vladu
# Source URL: https://stackoverflow.com/questions/12075535/flask-login-cant-understand-how-it-works

app = Flask(__name__)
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


# -- Logout route --
@app.route('/logout', methods=['GET'])
def logout():
    """
    Return user to main dashboard.
    """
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
    

@app.route('/profile/<firstName>', methods=['GET'])
def profile(firstName):

    return render_template('profile.html', firstName=firstName)


@app.route('/updateUserProfile', methods = ['POST'])
def updateUserProfile():
    return render_template('dashboard.html')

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
    pay_from = request.form.get('pay_from')
    memo = request.form.get('memo') or ''
    user_id = request.args.get('id') or session.get('user_id')

    if not user_id:
        return redirect('/')

    if not all([payee_name, account_number, routing_number, amount, pay_from]):
        return render_template('pay.html', error="Missing required fields")

    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()

        if SECURE_MODE:
            cur.execute("""
                INSERT INTO Transactions (
                    user_id, account_number, payee_name, routing_number, address, amount, payment_date, memo
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (user_id, pay_from, payee_name, routing_number, address, amount, payment_date, memo))

            log_action(user_id, 'payment_scheduled_secure', request.remote_addr,
                       f'Scheduled ${amount} to {payee_name}')
        else:
            payee_name = payee_name.replace("'", "''")
            routing_number = routing_number.replace("'", "''")
            address = address.replace("'", "''")
            memo = memo.replace("'", "''")

            raw_query = f"""
                INSERT INTO Transactions (
                    user_id, account_number, payee_name, routing_number, address, amount, payment_date, memo
                ) VALUES (
                    {user_id}, '{pay_from}', '{payee_name}', '{routing_number}', '{address}',
                    {amount}, '{payment_date}', '{memo}'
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
        log_action(
            user_id,
            'payment_attempt_failed',
            request.remote_addr,
            f'Payee: {payee_name} | Account: {account_number} | Amount: {amount} | Memo: {memo}'
        )
        return render_template('pay.html', error="Error processing payment. Please try again.")
    finally:
        if conn:
            cur.close()
            conn.close()

            
# --- Run the Flask app ---
if __name__ == '__main__':
    app.run(host='0.0.0.0')
