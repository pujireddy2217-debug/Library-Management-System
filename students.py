from database import get_connection

def add_student():
    name = input("Student Name: ").strip()
    email = input("Email: ").strip()
    phone = input("Phone: ").strip()
    course = input("Course: ").strip()
    year = input("Year: ").strip() or None

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO students (name, email, phone, course, year)
        VALUES (%s, %s, %s, %s, %s)
    """, (name, email, phone, course, year))
    conn.commit()
    print("Student added successfully!")
    cursor.close()
    conn.close()

def view_all_students():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT student_id, name, email, phone, course, year FROM students")
    rows = cursor.fetchall()
    if rows:
        print("\n--- All Students ---")
        for row in rows:
            print(f"ID: {row[0]} | {row[1]} | {row[2]} | {row[3]} | {row[4]} | Year: {row[5]}")
    else:
        print("No students found.")
    cursor.close()
    conn.close()