from db import get_connection
from datetime import datetime


def log_action(user_id, action, ip_address, meta):
    """
    Log an action for auditing purposes.
    """
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO cs467.logs (UserID, Action, IPAddress, Meta, CreatedAt)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (user_id, action, ip_address, meta, datetime.utcnow())
        )
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Failed to log action: {e}")
