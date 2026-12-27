from database import get_connection

def login():
    print("\n" + "="*40)
    print("        LIBRARY MANAGEMENT SYSTEM")
    print("="*40)
    username = input("Username: ").strip()
    password = input("Password: ").strip()

    conn = get_connection()
    if not conn:
        return False

    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT * FROM users WHERE username = %s AND password = %s",
        (username, password)
    )
    user = cursor.fetchone()
    cursor.close()
    conn.close()

    if user:
        print(f"\nWelcome, {user['username']} ({user['role']})!")
        return True
    else:
        print("\nInvalid username or password!")
        return False