# Scans the app database logs continuously for various types of threats.
# This section aims to address vulnerability A09.
# Citations 8, 9, 10

import os, db, time
from audit import log_system_action

# Database URL to connect to
DATABASE_URL = os.environ.get('DATABASE_URL')


def alert(alert_type, attack_information, remediation_steps):
    """
    Sends an alert to the application about the specified attack,
    including remediation steps.
    """
    alert_message = f"ALERT: {alert_type}. ATTACK INFORMATION: {attack_information}. REMEDIATION STEPS: {remediation_steps}"
    return alert_message

def real_time_scanner():
    """
    Performs real-time scanning on the application for threats
    like SQL injection. This scan is performed continuously for the time
    provided in seconds.
    """

    conn = db.get_connection()
    cur = conn.cursor()

    numberOfSQLInjectionAttacks = 0

    # We want to check the database system logs for specific attack events.
    # These indicate to our application that a user or outside system is attempting to
    # attack it. We have a sleeper function to spread out the time between scans.

    
    # Check for SQL Injection attacks.
    cur.execute(
    """
    SELECT COUNT(*)
    FROM cs467.system_logs
    WHERE Action = 'SQL Injection Attack'
    """
    )

    row = cur.fetchall()
    numberOfSQLInjectionAttacks = int(row[0][0])
    if numberOfSQLInjectionAttacks > 0:
        alert_message = alert("Real-time threat scanner", "SQL Injection attempted on login screen", "Verify SECURE_MODE is set to 'TRUE' in app.py\n Manually check logs for more recent attack attempts.")
        with open('.\app\alerts.txt', 'w+') as file_object:
            file_object.write(alert_message + '\n' + str(row) + '\n')
            
        return alert_message

    




        

