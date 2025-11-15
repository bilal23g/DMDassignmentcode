import sqlite3
from faker import Faker
import random
from datetime import datetime, timedelta

fake = Faker()

conn = sqlite3.connect("library.db")
cursor = conn.cursor()
# i am using faker for putting random data and also i am using random values from arrays for random data
# code for creating table LibraryMembers
cursor.execute(
    """
CREATE TABLE IF NOT EXISTS LibraryMembers (
    member_id INTEGER PRIMARY KEY,
    member_name TEXT NOT NULL,
    sex TEXT CHECK(sex IN ('Male', 'Female', 'Other')),
    membership_level TEXT CHECK(membership_level IN ('Standard', 'Silver', 'Gold', 'Platinum')),
    DOB INTEGER CHECK(DOB BETWEEN 1990 AND 2015)
);
"""
)
# code for creating table Books
cursor.execute(
    """
CREATE TABLE IF NOT EXISTS Books (
    book_id INTEGER PRIMARY KEY,
    book_name TEXT NOT NULL,
    book_category TEXT CHECK(book_category IN ("Adventure", "Romance", "Comics", "Education", "Health", "Poetry"
)),
    author TEXT NOT NULL,
    published_year INTEGER CHECK(published_year BETWEEN 1900 AND 2024),
    daily_fine REAL CHECK(daily_fine >= 0)
);
"""
)
# code for creating table Borrowing
cursor.execute(
    """
CREATE TABLE IF NOT EXISTS Borrowing (
    issue_id INTEGER,
    member_id INTEGER,
    book_id INTEGER,
    borrow_date TEXT,
    return_date TEXT,
    rating INTEGER CHECK(rating BETWEEN 1 AND 5),
    fine_amount REAL,
    PRIMARY KEY (issue_id, book_id),
    FOREIGN KEY (member_id) REFERENCES LibraryMembers(member_id),
    FOREIGN KEY (book_id) REFERENCES Books(book_id)
);
"""
)

conn.commit()

gen = ["Male", "Female", "Other"]
membership_type = ["Standard", "Silver", "Gold", "Platinum"]
# code for creating 200 rows in table LibraryMembers
for _ in range(200):
    name = fake.name()
    sex = random.choice(gen)
    level = random.choice(membership_type)
    DOB = random.randint(1990, 2012)
    cursor.execute(
        """
        INSERT INTO LibraryMembers (member_name, sex, membership_level, DOB)
        VALUES (?, ?, ?, ?)
    """,
        (name, sex, level, DOB),
    )

conn.commit()
# code for creating 120 rows in table Books
book_cat = ["Adventure", "Romance", "Comics", "Education", "Health", "Poetry"]

book_list = []
for _ in range(120):
    book_name = fake.catch_phrase()
    book_category = random.choice(book_cat)
    #puting 10  peercent null values
    if random.random() < 0.10:
        book_category = None
    author = fake.name()
    published_year = random.randint(1950, 2024)
    #puting 14  peercent null values in published_year
    if random.random() < 0.14:
        published_year = None

    daily_fine = round(random.uniform(0.10, 1.50), 2)
    book_list.append((book_name, book_category, author, published_year, daily_fine))

cursor.executemany(
    """
    INSERT INTO Books (book_name, book_category, author, published_year, daily_fine)
    VALUES (?, ?, ?, ?, ?)
""",
    book_list,
)

conn.commit()
# code for creating  1999 rows in table Borrowing
member_ids = [
    m[0] for m in cursor.execute("SELECT member_id FROM LibraryMembers").fetchall()
]
books = cursor.execute("SELECT book_id, daily_fine FROM Books").fetchall()
fine_map = {bid: fine for bid, fine in books}

issue_id = 1

for _ in range(1999):
    member = random.choice(member_ids)
    selected_books = random.sample(list(fine_map.keys()), random.randint(1, 3))
    borrow_date = fake.date_between(start_date="-2y", end_date="today")
#Calculating date when the book was returned by adding the borrowed days to the borrow date

    for book in selected_books:
        days_borrowed = random.randint(1, 60)
        return_date = borrow_date + timedelta(days=days_borrowed)
        late_days = max(0, days_borrowed - 14)
        fine_amount = round(late_days * fine_map[book], 2)
        rating = random.choice([None, random.randint(1, 5), random.randint(1, 5)])
        cursor.execute(
            """
            INSERT INTO Borrowing (issue_id, member_id, book_id, borrow_date, return_date, rating, fine_amount)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
            (issue_id, member, book, borrow_date, return_date, rating, fine_amount),
        )

    issue_id += 1

conn.commit()
conn.close()
