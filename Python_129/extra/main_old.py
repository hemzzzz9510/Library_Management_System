import json
import uuid
from datetime import date

with open("books.json", "r") as books_data_file:
    books = json.load(books_data_file)

with open("users.json", "r") as users_data_file:
    users = json.load(users_data_file)

current_user = None
current_password = None

def update_books_data():
    with open("books.json", "w") as books_data_file:
        json.dump(books, books_data_file, indent=4)

def update_users_data():
    with open("users.json", "w") as users_data_file:
        json.dump(users, users_data_file, indent=4)

def search_by_name(name):
    for book in books:
        if book["bookName"].title() == name.title():
            display_book(book)
            return

    print("book with title", name, "not found\n")

def search_by_author(author):
    found = False

    for book in books:
        if book["bookAuthor"].lower() == author.lower():
            display_book(book)
            found = True

    if not(found):
        print("book with author", author, "not found\n")

def search_by_rack(rack):
    found = False

    for book in books:
        if book["rackNumber"] == rack:
            display_book(book)
            found = True

    if not(found):
        print("there are no books on rack number " + str(rack) + "\n")

def search_by_availability():
    found = False

    for book in books:
        if book["availability"]:
            display_book(book)
            found = True

    if not(found):
        print("there are no books in the library right now\n")

def display_book(book):
    # {
    #     "bookName": "The Catcher in the Rye",
    #     "bookAuthor": "J.D. Salinger",
    #     "rackNumber": 9,
    #     "availability": true,
    #     "bookCount": 2,
    #     "borrowers": []
    # }

    print("\n----- Book Data -----")
    print("book name:", book["bookName"])
    print("book author:", book["bookAuthor"])
    print("book location (Rack no.):", "not found" if book["rackNumber"] is None else str(book["rackNumber"]))
    print("availability:", "available" if book["availability"] else "unavailable")
    print("book count:", str(book["bookCount"]))
    print("---------------------\n")

def search_book():
    while True:
        choice = int(input("how would you like to seach the book?\n\t1. by name\n\t2. by author\n\t3. by rack number\n\t4. by availability\n---> "))

        if choice == 1:
            book = input("enter book name: ")
            search_by_name(book)

        elif choice == 2:
            author = input("enter author name: ")
            search_by_author(author)

        elif choice == 3:
            rack = int(input("enter rack number: "))
            search_by_rack(rack)

        elif choice == 4:
            search_by_availability()

        else:
            print("invalid choice...")
            continue

        break

def borrow_book():
    canBorrow = False
    for user in users:
        if user["userId"] == current_user:
            if user["currentlyBorrowedBook"] is None:
                canBorrow = True
                break
    
    if not(canBorrow):
        print("you can not borrow more than 1 book at a time...\n")
        return
    
    bookId = input("enter the book ID that you want to borrow: ")
    book_found = False

    for book in books:
        if book["bookId"] == bookId:
            book_found = True
            if book["availability"]:
                book["bookCount"] -= 1
                book["borrowers"].append(current_user)

                for user in users:
                    if user["userId"] == current_user:
                        user["borrowedBooks"].append(bookId)
                        user["currentlyBorrowedBook"] = bookId
                        user["lastBorrowedDate"] = date.today().strftime("%Y-%m-%d")

                if book["bookCount"] == 0:
                    book["availability"] = False
                    book["rackNumber"] = None

                update_books_data()
                update_users_data()
                return
    
    if not(book_found):
        print("book not found... try another book or check the ID...")
        return
    
    print("book is unavailable... try another...")


def handle_user():
    while(True):
        choice = int(input("what would you like to do?\n\t1. search book\n\t2. borrow book\n\t0. exit\n---> "))

        if choice == 0:
            break
        elif choice == 1:
            search_book()
        elif choice == 2:
            borrow_book()
        else:
            print("invalid choice...")

    print("logged out...\n")

while True:
    user = int(input("who are you?\n\t1. Admin\n\t2. Login\n\t3. Register\n---> "))
    if user == 1: # ADMIN USER
        admin_password = "iamadmin"

        password = input("enter admin password: ")
        if password != admin_password:
            print("incorrect password..")
            continue
        # handle_admin()
        exit(0)
    
    elif user == 2: # OLD USER
        username = input("Enter your username: ")
        user_found = False

        for user in users:
            if user["username"] == username:
                password = input("Enter your password: ")
                user_found = True

                if user["password"] == password:
                    print("welcome", user["username"] + "!")
                    current_user = user["userId"]
                    current_password = user["password"]
                    handle_user()
                    exit(0)
                
                else:
                    print("wrong password...")

        if not(user_found):
            print("user with username", username, "not found.")


    elif user == 3: # NEW USER
        username = input("Enter username: ")
        password = input("Create password: ")

        user_exists = False
        for user in users:
            if user["username"] == username:
                print("user with that username already exists... try another one...")
                user_exists = True
                break

        if user_exists:
            continue

        new_user = {
            "userId": str(uuid.uuid4()),
            "username": username,
            "password": password,
            "borrowedBooks": [],
            "currentlyBorrowedBook": None,
            "lastBorrowedDate": None
        }

        users.append(new_user)
        update_users_data()
        print("registered successfully!")

        current_user = new_user["userId"]
        current_password = new_user["password"]
        handle_user()
        exit(0)
             
    else:
        print("invalid choice...")