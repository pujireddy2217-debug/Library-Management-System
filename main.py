from database import create_database_and_tables
from auth import login
from books import add_book, view_all_books, search_book, update_book, delete_book
from students import add_student, view_all_students
from issue_return import issue_book, return_book, view_issued_books

def main_menu():
    while True:
        print("\n" + "="*50)
        print("          LIBRARY MANAGEMENT SYSTEM")
        print("="*50)
        print("1.  Add Book")
        print("2.  View All Books")
        print("3.  Search Book")
        print("4.  Update Book")
        print("5.  Delete Book")
        print("6.  Add Student")
        print("7.  View All Students")
        print("8.  Issue Book")
        print("9.  Return Book")
        print("10. View Issued Books / Fines")
        print("11. Exit")
        print("="*50)

        choice = input("Enter your choice (1-11): ").strip()

        if choice == "1":
            add_book()
        elif choice == "2":
            view_all_books()
        elif choice == "3":
            search_book()
        elif choice == "4":
            update_book()
        elif choice == "5":
            delete_book()
        elif choice == "6":
            add_student()
        elif choice == "7":
            view_all_students()
        elif choice == "8":
            issue_book()
        elif choice == "9":
            return_book()
        elif choice == "10":
            view_issued_books()
        elif choice == "11":
            print("Thank you for using Library Management System!")
            break
        else:
            print("Invalid choice! Please try again.")

if __name__ == "__main__":
    print("Setting up database...")
    create_database_and_tables()

    # Login loop
    while True:
        if login():
            main_menu()
            break
        else:
            retry = input("Try again? (y/n): ").lower()
            if retry != 'y':
                print("Exiting...")
                break