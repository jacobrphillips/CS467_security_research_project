from db import get_connection

def get_all_users():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM cs467.users;")
    results = cur.fetchall()
    cur.close()
    conn.close()
    return results

def admin_delete_user(user_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM cs467.users WHERE userid = %s", (user_id,))
    conn.commit()
    cur.close()
    conn.close()