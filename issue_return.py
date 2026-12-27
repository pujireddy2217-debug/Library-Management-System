from database import get_connection
from datetime import datetime, timedelta

FINE_PER_DAY = 5.0   # ₹5 per day overdue

def issue_book():
    book_id = input("Enter Book ID: ")
    student_id = input("Enter Student ID: ")

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    # Check book availability
    cursor.execute("SELECT available_copies FROM books WHERE book_id = %s", (book_id,))
    book = cursor.fetchone()
    if not book or book['available_copies'] <= 0:
        print("Book not available!")
        return

    # Check student exists
    cursor.execute("SELECT * FROM students WHERE student_id = %s", (student_id,))
    if not cursor.fetchone():
        print("Student not found!")
        return

    issue_date = datetime.now().date()
    due_date = issue_date + timedelta(days=14)   # 14 days loan period

    cursor.execute("""
        INSERT INTO issues (book_id, student_id, issue_date, due_date, status)
        VALUES (%s, %s, %s, %s, 'Issued')
    """, (book_id, student_id, issue_date, due_date))

    cursor.execute(
        "UPDATE books SET available_copies = available_copies - 1 WHERE book_id = %s",
        (book_id,)
    )
    conn.commit()
    print(f"Book issued successfully! Due date: {due_date}")
    cursor.close()
    conn.close()

def return_book():
    issue_id = input("Enter Issue ID: ")

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT i.*, b.title 
        FROM issues i 
        JOIN books b ON i.book_id = b.book_id 
        WHERE i.issue_id = %s AND i.status = 'Issued'
    """, (issue_id,))
    record = cursor.fetchone()

    if not record:
        print("Invalid Issue ID or already returned!")
        return

    return_date = datetime.now().date()
    due_date = record['due_date']
    fine = 0.0

    if return_date > due_date:
        days_overdue = (return_date - due_date).days
        fine = days_overdue * FINE_PER_DAY
        print(f"Book is overdue by {days_overdue} days. Fine: ₹{fine}")

    cursor.execute("""
        UPDATE issues 
        SET return_date = %s, fine = %s, status = 'Returned'
        WHERE issue_id = %s
    """, (return_date, fine, issue_id))

    cursor.execute(
        "UPDATE books SET available_copies = available_copies + 1 WHERE book_id = %s",
        (record['book_id'],)
    )
    conn.commit()
    print(f"Book '{record['title']}' returned successfully! Fine: ₹{fine}")
    cursor.close()
    conn.close()

def view_issued_books():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT i.issue_id, b.title, s.name, i.issue_date, i.due_date, i.status, i.fine
        FROM issues i
        JOIN books b ON i.book_id = b.book_id
        JOIN students s ON i.student_id = s.student_id
        ORDER BY i.issue_id DESC
    """)
    rows = cursor.fetchall()
    if rows:
        print("\n--- Issued Books ---")
        for row in rows:
            print(f"IssueID: {row[0]} | Book: {row[1]} | Student: {row[2]} | Issued: {row[3]} | Due: {row[4]} | Status: {row[5]} | Fine: ₹{row[6]}")
    else:
        print("No records found.")
    cursor.close()
    conn.close()