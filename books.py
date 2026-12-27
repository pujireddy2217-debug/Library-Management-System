from database import get_connection

def add_book():
    title = input("Book Title: ").strip()
    author = input("Author: ").strip()
    isbn = input("ISBN: ").strip()
    category = input("Category: ").strip()
    copies = int(input("Number of copies: ") or 1)

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO books (title, author, isbn, category, total_copies, available_copies)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (title, author, isbn, category, copies, copies))
        conn.commit()
        print("Book added successfully!")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        cursor.close()
        conn.close()

def view_all_books():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT book_id, title, author, isbn, category, total_copies, available_copies FROM books")
    rows = cursor.fetchall()
    if rows:
        print("\n--- All Books ---")
        for row in rows:
            print(f"ID: {row[0]} | {row[1]} by {row[2]} | ISBN: {row[3]} | Available: {row[6]}/{row[5]}")
    else:
        print("No books found.")
    cursor.close()
    conn.close()

def search_book():
    keyword = input("Enter title / author / ISBN to search: ").strip()
    conn = get_connection()
    cursor = conn.cursor()
    query = """
        SELECT book_id, title, author, isbn, available_copies 
        FROM books 
        WHERE title LIKE %s OR author LIKE %s OR isbn LIKE %s
    """
    cursor.execute(query, (f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"))
    rows = cursor.fetchall()
    if rows:
        print("\n--- Search Results ---")
        for row in rows:
            print(f"ID: {row[0]} | {row[1]} by {row[2]} | ISBN: {row[3]} | Available: {row[4]}")
    else:
        print("No matching books found.")
    cursor.close()
    conn.close()

def update_book():
    book_id = input("Enter Book ID to update: ")
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM books WHERE book_id = %s", (book_id,))
    if not cursor.fetchone():
        print("Book not found!")
        return

    print("Leave blank if you don't want to change a field.")
    title = input("New Title: ").strip()
    author = input("New Author: ").strip()
    category = input("New Category: ").strip()

    updates = []
    values = []
    if title:
        updates.append("title = %s")
        values.append(title)
    if author:
        updates.append("author = %s")
        values.append(author)
    if category:
        updates.append("category = %s")
        values.append(category)

    if updates:
        values.append(book_id)
        query = f"UPDATE books SET {', '.join(updates)} WHERE book_id = %s"
        cursor.execute(query, values)
        conn.commit()
        print("Book updated successfully!")
    else:
        print("Nothing to update.")
    cursor.close()
    conn.close()

def delete_book():
    book_id = input("Enter Book ID to delete: ")
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM books WHERE book_id = %s", (book_id,))
    conn.commit()
    if cursor.rowcount:
        print("Book deleted successfully!")
    else:
        print("Book not found!")
    cursor.close()
    conn.close()