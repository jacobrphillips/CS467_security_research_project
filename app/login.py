from db import get_connection

# Citation for the following method:
# Date: 16th July 2025
# Adapted from: Copilot inline suggestion and adjusted

def get_user_by_credentials(email, password):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT UserID, Email, PasswordHash
            FROM cs467.users WHERE Email = %s AND PasswordHash = %s
        """, (email, password))
        row = cur.fetchone()
        cur.close()
        conn.close()
        if row:
            return {
                'id': row[0],
                'email': row[1],
                'password': row[2]
            }
        return None
    except Exception as e:
        print(f"Error fetching user: {e}")
        return None