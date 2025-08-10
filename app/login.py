from db import get_connection
from config import USE_INSECURE_QUERIES

# Citation for the following method:
# Date: 16th July 2025
# Adapted from: Copilot inline suggestion and adjusted

def get_user_by_credentials(email, password):
    conn = get_connection()
    cur = conn.cursor()

    if USE_INSECURE_QUERIES:
        # Insecure query vulnerable to SQL injection
        query = f"""
            SELECT * FROM cs467.users
            WHERE Email = '{email}' AND PasswordHash = '{password}'
        """
        cur.execute(query)
    else:
        # Safe parameterized query
        query = """
            SELECT * FROM cs467.users
            WHERE Email = %s AND PasswordHash = %s
        """
        cur.execute(query, (email, password))

    user = cur.fetchone()
    cur.close()
    conn.close()

    if user:
        return {
            'id': user[0],
            'first_name': user[1],
            'last_name': user[2],
            'email': user[3],
            'is_admin': user[7]
        }
    return None
