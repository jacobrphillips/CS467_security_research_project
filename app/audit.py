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
            (user_id, action, ip_address, meta)
        )
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Failed to log action: {e}")

def log_system_action(action, ip_address, meta):
    """
    Logs an action at the system level for events
    where a specific user may not be responsible.
    """

    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO cs467.system_logs (Action, IPAddress, Meta)
            VALUES (%s, %s, %s)
            """,
            (action, ip_address, meta)

            )
        
        conn.commit()
        cur.close()
        conn.close()

        
    except Exception as e:
        print(f"Failed to log system event: {e}")
