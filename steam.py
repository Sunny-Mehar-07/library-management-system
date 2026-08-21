import streamlit as st
import json
import random
import string
from pathlib import Path
from datetime import datetime


# =========================================================
# CONFIG
# =========================================================

st.set_page_config(
    page_title="Library Management System",
    page_icon="📚",
    layout="wide"
)

DATABASE = Path("library.json")


# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown("""
<style>

.main {
    padding-top: 1rem;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 5rem;
}

/* Header */
.header {
    padding: 25px;
    border-radius: 18px;
    background: linear-gradient(135deg, #667eea, #764ba2);
    color: white;
    text-align: center;
    margin-bottom: 25px;
}

.header h1 {
    font-size: 42px;
    margin-bottom: 5px;
}

.header p {
    font-size: 17px;
    opacity: 0.9;
}


/* Cards */
.metric-card {
    padding: 20px;
    border-radius: 15px;
    background-color: #f8f9fa;
    border: 1px solid #e5e7eb;
    text-align: center;
}

.metric-card h2 {
    margin: 0;
    font-size: 30px;
}

.metric-card p {
    margin: 5px 0 0 0;
    color: #6b7280;
}


/* Footer */
.footer {
    position: fixed;
    left: 0;
    bottom: 0;
    width: 100%;
    background: #111827;
    color: #d1d5db;
    text-align: center;
    padding: 12px;
    font-size: 14px;
    z-index: 999;
}

.footer b {
    color: white;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# DATABASE
# =========================================================

def load_data():

    default_data = {
        "books": [],
        "members": []
    }

    if not DATABASE.exists():
        with open(DATABASE, "w") as f:
            json.dump(default_data, f, indent=5)

        return default_data

    try:
        with open(DATABASE, "r") as f:
            content = f.read().strip()

            if content:
                return json.loads(content)

            return default_data

    except (json.JSONDecodeError, FileNotFoundError):

        with open(DATABASE, "w") as f:
            json.dump(default_data, f, indent=5)

        return default_data


def save_data(data):

    with open(DATABASE, "w") as f:
        json.dump(data, f, indent=5, default=str)


# Load database
data = load_data()


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def gen_id(prefix="B"):

    random_id = ""

    for _ in range(5):
        random_id += random.choice(
            string.ascii_uppercase + string.digits
        )

    return prefix + "-" + random_id


def find_book(book_id):

    books = [
        b for b in data["books"]
        if b["id"] == book_id
    ]

    return books[0] if books else None


def find_member(member_id):

    members = [
        m for m in data["members"]
        if m["id"] == member_id
    ]

    return members[0] if members else None


# =========================================================
# HEADER
# =========================================================

st.markdown("""
<div class="header">

<h1>📚 Library Management System</h1>

<p>
Manage books, members, borrowing and returns easily
</p>

</div>
""", unsafe_allow_html=True)


# =========================================================
# DASHBOARD
# =========================================================

total_books = len(data["books"])
total_members = len(data["members"])

total_copies = sum(
    book["total_copies"]
    for book in data["books"]
)

available_copies = sum(
    book["available_copies"]
    for book in data["books"]
)

borrowed_copies = total_copies - available_copies


col1, col2, col3, col4 = st.columns(4)


with col1:
    st.markdown(
        f"""
        <div class="metric-card">
        <h2>📚 {total_books}</h2>
        <p>Total Books</p>
        </div>
        """,
        unsafe_allow_html=True
    )


with col2:
    st.markdown(
        f"""
        <div class="metric-card">
        <h2>👥 {total_members}</h2>
        <p>Total Members</p>
        </div>
        """,
        unsafe_allow_html=True
    )


with col3:
    st.markdown(
        f"""
        <div class="metric-card">
        <h2>📖 {available_copies}</h2>
        <p>Available Copies</p>
        </div>
        """,
        unsafe_allow_html=True
    )


with col4:
    st.markdown(
        f"""
        <div class="metric-card">
        <h2>🔄 {borrowed_copies}</h2>
        <p>Borrowed Copies</p>
        </div>
        """,
        unsafe_allow_html=True
    )


st.divider()


# =========================================================
# SIDEBAR
# =========================================================

st.sidebar.title("📚 Library Menu")

menu = st.sidebar.selectbox(
    "Choose an option",
    [
        "🏠 Dashboard",
        "➕ Add Book",
        "📚 List Books",
        "👤 Add Member",
        "👥 List Members",
        "📖 Borrow Book",
        "↩️ Return Book"
    ]
)


# =========================================================
# DASHBOARD
# =========================================================

if menu == "🏠 Dashboard":

    st.subheader("🏠 Dashboard")

    st.write(
        "Welcome to your Library Management System."
    )

    st.info(
        "Use the sidebar to add books, manage members, "
        "borrow books and process returns."
    )

    if data["books"]:

        st.subheader("📚 Recent Books")

        for book in data["books"][-5:]:

            st.write(
                f"**{book['title']}** — "
                f"{book['author']} "
                f"({book['available_copies']}/"
                f"{book['total_copies']} available)"
            )


# =========================================================
# ADD BOOK
# =========================================================

elif menu == "➕ Add Book":

    st.subheader("➕ Add New Book")

    with st.form("add_book_form"):

        title = st.text_input(
            "Book Title",
            placeholder="Enter book title"
        )

        author = st.text_input(
            "Author",
            placeholder="Enter author name"
        )

        copies = st.number_input(
            "Number of Copies",
            min_value=1,
            step=1
        )

        submitted = st.form_submit_button(
            "➕ Add Book",
            use_container_width=True
        )

    if submitted:

        if not title.strip() or not author.strip():

            st.error(
                "Please enter both book title and author."
            )

        else:

            book = {
                "id": gen_id("B"),
                "title": title.strip(),
                "author": author.strip(),
                "total_copies": copies,
                "available_copies": copies,
                "added_on": datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
            }

            data["books"].append(book)

            save_data(data)

            st.success(
                f"Book '{title}' added successfully! 🎉"
            )

            st.info(
                f"Book ID: **{book['id']}**"
            )


# =========================================================
# LIST BOOKS
# =========================================================

elif menu == "📚 List Books":

    st.subheader("📚 All Books")

    if not data["books"]:

        st.warning("Sorry, no books found!")

    else:

        for book in data["books"]:

            with st.container(border=True):

                col1, col2, col3 = st.columns(
                    [3, 3, 2]
                )

                with col1:

                    st.markdown(
                        f"### 📖 {book['title']}"
                    )

                    st.write(
                        f"**Book ID:** {book['id']}"
                    )

                with col2:

                    st.write(
                        f"**Author:** {book['author']}"
                    )

                    st.caption(
                        f"Added on: {book['added_on']}"
                    )

                with col3:

                    st.metric(
                        "Available",
                        f"{book['available_copies']}/"
                        f"{book['total_copies']}"
                    )


# =========================================================
# ADD MEMBER
# =========================================================

elif menu == "👤 Add Member":

    st.subheader("👤 Add New Member")

    with st.form("member_form"):

        name = st.text_input(
            "Member Name",
            placeholder="Enter member name"
        )

        email = st.text_input(
            "Email Address",
            placeholder="Enter email address"
        )

        submitted = st.form_submit_button(
            "👤 Add Member",
            use_container_width=True
        )

    if submitted:

        if not name.strip() or not email.strip():

            st.error(
                "Please enter name and email."
            )

        else:

            member = {
                "id": gen_id("M"),
                "name": name.strip(),
                "email": email.strip(),
                "borrowed": []
            }

            data["members"].append(member)

            save_data(data)

            st.success(
                "Member Added Successfully 😎"
            )

            st.info(
                f"Member ID: **{member['id']}**"
            )


# =========================================================
# LIST MEMBERS
# =========================================================

elif menu == "👥 List Members":

    st.subheader("👥 Library Members")

    if not data["members"]:

        st.warning(
            "There are no members in this list."
        )

    else:

        for member in data["members"]:

            with st.container(border=True):

                col1, col2, col3 = st.columns(
                    [2, 3, 2]
                )

                with col1:

                    st.markdown(
                        f"### 👤 {member['name']}"
                    )

                    st.write(
                        f"**ID:** {member['id']}"
                    )

                with col2:

                    st.write(
                        f"📧 {member['email']}"
                    )

                with col3:

                    st.metric(
                        "Borrowed",
                        len(member["borrowed"])
                    )

                if member["borrowed"]:

                    st.write("📚 Borrowed Books:")

                    for borrowed in member["borrowed"]:

                        st.write(
                            f"- {borrowed['title']} "
                            f"({borrowed['book_id']})"
                        )


# =========================================================
# BORROW BOOK
# =========================================================

elif menu == "📖 Borrow Book":

    st.subheader("📖 Borrow a Book")

    if not data["members"]:

        st.warning(
            "No members available. Add a member first."
        )

    elif not data["books"]:

        st.warning(
            "No books available. Add a book first."
        )

    else:

        member_options = {
            f"{m['name']} ({m['id']})": m["id"]
            for m in data["members"]
        }

        book_options = {
            f"{b['title']} ({b['id']})": b["id"]
            for b in data["books"]
            if b["available_copies"] > 0
        }

        if not book_options:

            st.error(
                "Sorry, no books are currently available."
            )

        else:

            selected_member = st.selectbox(
                "Select Member",
                list(member_options.keys())
            )

            selected_book = st.selectbox(
                "Select Book",
                list(book_options.keys())
            )

            if st.button(
                "📖 Borrow Book",
                use_container_width=True
            ):

                member_id = member_options[
                    selected_member
                ]

                book_id = book_options[
                    selected_book
                ]

                member = find_member(member_id)
                book = find_book(book_id)

                borrow_entry = {
                    "book_id": book["id"],
                    "title": book["title"],
                    "borrow_on": datetime.now().strftime(
                        "%Y-%m-%d %H:%M:%S"
                    )
                }

                member["borrowed"].append(
                    borrow_entry
                )

                book["available_copies"] -= 1

                save_data(data)

                st.success(
                    f"'{book['title']}' borrowed successfully! 📚"
                )


# =========================================================
# RETURN BOOK
# =========================================================

elif menu == "↩️ Return Book":

    st.subheader("↩️ Return Book")

    if not data["members"]:

        st.warning(
            "No members available."
        )

    else:

        member_options = {
            f"{m['name']} ({m['id']})": m["id"]
            for m in data["members"]
        }

        selected_member = st.selectbox(
            "Select Member",
            list(member_options.keys())
        )

        member_id = member_options[
            selected_member
        ]

        member = find_member(member_id)

        if not member["borrowed"]:

            st.info(
                "This member currently has no borrowed books."
            )

        else:

            borrowed_options = {
                f"{b['title']} ({b['book_id']})": i
                for i, b in enumerate(
                    member["borrowed"]
                )
            }

            selected_book = st.selectbox(
                "Select Book to Return",
                list(borrowed_options.keys())
            )

            if st.button(
                "↩️ Return Book",
                use_container_width=True
            ):

                index = borrowed_options[
                    selected_book
                ]

                returned_book = member[
                    "borrowed"
                ].pop(index)

                book = find_book(
                    returned_book["book_id"]
                )

                if book:

                    book["available_copies"] += 1

                save_data(data)

                st.success(
                    f"'{returned_book['title']}' "
                    "returned successfully! 🎉"
                )


# =========================================================
# FOOTER
# =========================================================

st.markdown("""
<div class="footer">
    📚 <b>Library Management System</b>
    &nbsp; | &nbsp;
    Built with Python & Streamlit
    &nbsp; | &nbsp;
    © 2026 Sunny Mehar
</div>
""", unsafe_allow_html=True)