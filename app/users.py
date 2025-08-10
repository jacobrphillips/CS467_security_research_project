from db import get_connection

def get_user_by_id(user_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT UserID, FirstName, LastName, Email, is_admin
        FROM cs467.users
        WHERE UserID = %s
    """, (user_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    if row:
        return {
            'id': row[0],
            'first_name': row[1],
            'last_name': row[2],
            'email': row[3],
            'is_admin': row[4]
        }
    return None
