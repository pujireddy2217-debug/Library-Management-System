from flask import Flask, request, redirect, url_for, render_template_string, flash
from database import get_connection

app = Flask(__name__)
app.secret_key = "library_secret_key"

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Library Management System</title>
    <style>
        body {
            font-family: Arial;
            background: #eef2f7;
            padding: 30px;
            text-align: center;
        }
        .container {
            background: white;
            max-width: 750px;
            margin: auto;
            padding: 25px;
            border-radius: 12px;
        }
        input {
            width: 90%;
            padding: 12px;
            margin: 8px;
        }
        button, .btn {
            background: #2457a7;
            color: white;
            padding: 12px 20px;
            border: none;
            text-decoration: none;
            margin: 5px;
            cursor: pointer;
            display: inline-block;
        }
        table {
            width: 100%;
            border-collapse: collapse;
        }
        td, th {
            padding: 10px;
            border: 1px solid #ddd;
        }
        th { background: #2457a7; color: white; }
        .message { color: green; }
    </style>
</head>
<body>
<div class="container">
    <h1>Library Management System</h1>

    {% with messages = get_flashed_messages() %}
      {% for message in messages %}
        <p class="message">{{ message }}</p>
      {% endfor %}
    {% endwith %}

    {% if page == 'home' %}
        <h2>Library Dashboard</h2>
        <a class="btn" href="/books/add">Add Book</a>
        <a class="btn" href="/books">View All Books</a>
        <a class="btn" href="/books/search">Search Book</a>

    {% elif page == 'add' %}
        <h2>Add New Book</h2>
        <form method="POST">
            <input name="title" placeholder="Book Title" required>
            <input name="author" placeholder="Author Name" required>
            <input name="isbn" placeholder="ISBN">
            <input name="category" placeholder="Category">
            <input name="copies" type="number" min="1"
                   value="1" required>
            <button type="submit">Save Book</button>
        </form>
        <a class="btn" href="/">Back to Dashboard</a>

    {% elif page == 'books' %}
        <h2>All Books</h2>
        <table>
            <tr>
                <th>ID</th>
                <th>Title</th>
                <th>Author</th>
                <th>ISBN</th>
                <th>Category</th>
                <th>Total</th>
                <th>Available</th>
            </tr>
            {% for book in books %}
            <tr>
                {% for value in book %}
                <td>{{ value }}</td>
                {% endfor %}
            </tr>
            {% else %}
            <tr><td colspan="7">No books found.</td></tr>
            {% endfor %}
        </table>
        <a class="btn" href="/">Back to Dashboard</a>

    {% elif page == 'search' %}
        <h2>Search Books</h2>
        <form method="POST">
            <input name="keyword" placeholder="Title, Author or ISBN" required>
            <button type="submit">Search</button>
        </form>
        {% if books is not none %}
            {% for book in books %}
                <p>{{ book[0] }} | {{ book[1] }} |
                   {{ book[2] }} | ISBN: {{ book[3] }}</p>
            {% else %}
                <p>No matching books found.</p>
            {% endfor %}
        {% endif %}
        <a class="btn" href="/">Back to Dashboard</a>
    {% endif %}
</div>
</body>
</html>
"""


@app.route("/")
def home():
    return render_template_string(HTML, page="home")


@app.route("/books/add", methods=["GET", "POST"])
def add_book():
    if request.method == "POST":
        title = request.form["title"].strip()
        author = request.form["author"].strip()
        isbn = request.form["isbn"].strip() or None
        category = request.form["category"].strip()
        copies = int(request.form["copies"])

        conn = get_connection()
        if not conn:
            flash("Could not connect to MySQL.")
            return redirect(url_for("add_book"))

        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO books
                (title, author, isbn, category,
                 total_copies, available_copies)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (title, author, isbn, category, copies, copies))

            conn.commit()
            flash("Book added successfully!")
        except Exception as e:
            conn.rollback()
            flash("Error saving book: " + str(e))
        finally:
            cursor.close()
            conn.close()

        return redirect(url_for("view_books"))

    return render_template_string(HTML, page="add")


@app.route("/books")
def view_books():
    conn = get_connection()
    if not conn:
        flash("Could not connect to MySQL.")
        return redirect("/")

    cursor = conn.cursor()
    try:
        cursor.execute("""
            SELECT book_id, title, author, isbn, category,
                   total_copies, available_copies
            FROM books
        """)
        books = cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

    return render_template_string(
        HTML, page="books", books=books
    )


@app.route("/books/search", methods=["GET", "POST"])
def search_book():
    books = None

    if request.method == "POST":
        keyword = request.form["keyword"].strip()

        conn = get_connection()
        if not conn:
            flash("Could not connect to MySQL.")
            return redirect("/")

        cursor = conn.cursor()
        try:
            cursor.execute("""
                SELECT book_id, title, author, isbn, available_copies
                FROM books
                WHERE title LIKE %s
                   OR author LIKE %s
                   OR isbn LIKE %s
            """, (
                f"%{keyword}%",
                f"%{keyword}%",
                f"%{keyword}%"
            ))
            books = cursor.fetchall()
        finally:
            cursor.close()
            conn.close()

    return render_template_string(
        HTML, page="search", books=books
    )


if __name__ == "__main__":
    app.run(debug=True)