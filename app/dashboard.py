from db import get_connection
from audit import log_action
import os

# Citation for the following method:
# Date: 16th July 2025
# Adapted from: ChatGPT suggestion
# Source URL: \docs\ChatGPT-Chat-1.pdf

def get_accounts(user_id):
    try:
        encryption_key = os.environ.get('DB_ENCRYPTION_KEY')
        conn = get_connection()
        cur = conn.cursor()

        # -- INSECURE QUERY
        # cur.execute("""
        #     SELECT 
        #         users.UserID, users.FirstName, users.LastName, users.Email, users.CreatedAt, users.UpdatedAt,
        #         accounts.AccountID, accounts.AccountNumber, accounts.AccountType, accounts.Balance, accounts.CreatedAt,
        #         transactions.TransactionID, transactions.Type, transactions.Amount, transactions.Description, transactions.CreatedAt
        #     FROM cs467.users
        #     JOIN cs467.accounts ON users.UserID = accounts.UserID
        #     LEFT JOIN cs467.transactions ON accounts.AccountID = transactions.AccountID
        #     WHERE users.UserID = %s
        #     ORDER BY accounts.AccountID, transactions.CreatedAt DESC;
        # """, (user_id,))

        # -- DECRYPT QUERY --
        cur.execute("""
            SELECT 
                users.UserID, users.FirstName, users.LastName, users.Email, users.CreatedAt, users.UpdatedAt,
                accounts.AccountID, 
                pgp_sym_decrypt(accounts.AccountNumber, %s) AS AccountNumber,
                accounts.AccountType, accounts.Balance, accounts.CreatedAt,
                transactions.TransactionID, transactions.Type, transactions.Amount, transactions.Description, transactions.CreatedAt
            FROM cs467.users
            JOIN cs467.accounts ON users.UserID = accounts.UserID
            LEFT JOIN cs467.transactions ON accounts.AccountID = transactions.AccountID
            WHERE users.UserID = %s
            ORDER BY accounts.AccountID, transactions.CreatedAt DESC;
        """, (encryption_key, user_id))

        rows = cur.fetchall()
        cur.close()
        conn.close()

        if not rows:
            return None

        user_info = {
            'id': rows[0][0],
            'first_name': rows[0][1],
            'last_name': rows[0][2],
            'email': rows[0][3],
            'created_at': rows[0][4],
            'updated_at': rows[0][5],
            'accounts': []
        }

        accounts_map = {}  # To track accounts already added

        for row in rows:
            account_id = row[6]

            if account_id not in accounts_map:
                accounts_map[account_id] = {
                    'account_id': account_id,
                    'account_number': row[7],
                    'account_type': row[8],
                    'balance': float(row[9]),
                    'account_created_at': row[10],
                    'transactions': []
                }
                user_info['accounts'].append(accounts_map[account_id])

            # Transaction info might be None if no transactions exist
            transaction_id = row[11]
            if transaction_id is not None:
                transaction = {
                    'transaction_id': transaction_id,
                    'type': row[12],
                    'amount': float(row[13]),
                    'description': row[14],
                    'created_at': row[15]
                }
                accounts_map[account_id]['transactions'].append(transaction)

        return user_info

    except Exception as e:
        log_action(user_id, 'error_dashboard_fetch', 'server', f'DB error: {str(e)}')
        return None
