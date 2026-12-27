import mysql.connector
from mysql.connector import Error
from config import DB_CONFIG

def get_connection():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None

def create_database_and_tables():
    # First connect without database to create it
    temp_config = DB_CONFIG.copy()
    db_name = temp_config.pop("database")

    try:
        conn = mysql.connector.connect(**temp_config)
        cursor = conn.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_name}")
        print(f"Database '{db_name}' ready.")
        cursor.close()
        conn.close()
    except Error as e:
        print(f"Error creating database: {e}")
        return

    # Now connect to the database and create tables
    conn = get_connection()
    if not conn:
        return

    cursor = conn.cursor()

    # Users table (for authentication)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(50) UNIQUE NOT NULL,
            password VARCHAR(100) NOT NULL,
            role VARCHAR(20) DEFAULT 'admin'
        )
    """)

    # Books table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS books (
            book_id INT AUTO_INCREMENT PRIMARY KEY,
            title VARCHAR(200) NOT NULL,
            author VARCHAR(100) NOT NULL,
            isbn VARCHAR(20) UNIQUE,
            category VARCHAR(50),
            total_copies INT DEFAULT 1,
            available_copies INT DEFAULT 1
        )
    """)

    # Students table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            student_id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(100),
            phone VARCHAR(15),
            course VARCHAR(50),
            year INT
        )
    """)

    # Issue / Return table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS issues (
            issue_id INT AUTO_INCREMENT PRIMARY KEY,
            book_id INT,
            student_id INT,
            issue_date DATE,
            due_date DATE,
            return_date DATE NULL,
            fine DECIMAL(10,2) DEFAULT 0.00,
            status VARCHAR(20) DEFAULT 'Issued',
            FOREIGN KEY (book_id) REFERENCES books(book_id),
            FOREIGN KEY (student_id) REFERENCES students(student_id)
        )
    """)

    # Insert default admin if not exists
    cursor.execute("SELECT * FROM users WHERE username = 'admin'")
    if not cursor.fetchone():
        cursor.execute(
            "INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
            ("admin", "admin123", "admin")
        )
        print("Default admin created → username: admin | password: admin123")

    conn.commit()
    cursor.close()
    conn.close()
    print("All tables created successfully!")