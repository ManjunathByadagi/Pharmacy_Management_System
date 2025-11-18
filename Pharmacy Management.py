import streamlit as st
import mysql.connector
from mysql.connector import Error
import pandas as pd
from datetime import date

st.set_page_config(page_title="Pharmacy Management", layout="wide")

# ----------------------------
# Sidebar: Database connection settings
# ----------------------------
st.sidebar.header("⚙️ Database Connection Settings")
db_host = st.sidebar.text_input("MySQL Host", value="localhost")
db_port = st.sidebar.number_input("MySQL Port", value=3306, step=1)
db_user = st.sidebar.text_input("MySQL Username", value="root")
db_pass = st.sidebar.text_input("MySQL Password", type="password")
db_name = st.sidebar.text_input("Database Name", value="Pharmacy")

if st.sidebar.button("Connect"):
    st.rerun()


# ----------------------------
# Create MySQL Connection
# ----------------------------
def create_connection():
    try:
        conn = mysql.connector.connect(
            host=db_host,
            port=int(db_port),
            user=db_user,
            password=db_pass,
            database=db_name
        )
        if conn.is_connected():
            return conn
    except Error as e:
        st.error(f"MySQL Connection Failed: {e}")
    return None


# ----------------------------
# Login Checks
# ----------------------------
def check_admin(username, password):
    return username == "Manju" and password == "Manju123"


def check_user(username, password):
    conn = create_connection()
    if not conn:
        return False
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s", (username, password))
        result = cursor.fetchone()
        return bool(result)
    except Exception as e:
        st.error(f"User check failed: {e}")
        return False
    finally:
        conn.close()


# ----------------------------
# Helper Functions
# ----------------------------
def run_fetch(query, params=None):
    conn = create_connection()
    if not conn:
        return []
    try:
        cursor = conn.cursor()
        cursor.execute(query, params or ())
        return cursor.fetchall()
    except Exception as e:
        st.error(f"Query failed: {e}")
        return []
    finally:
        conn.close()


def run_commit(query, params=None):
    conn = create_connection()
    if not conn:
        return False
    try:
        cursor = conn.cursor()
        cursor.execute(query, params or ())
        conn.commit()
        return True
    except Exception as e:
        st.error(f"Operation failed: {e}")
        return False
    finally:
        conn.close()


def show_table(query, columns):
    rows = run_fetch(query)
    if rows:
        df = pd.DataFrame(rows, columns=columns)
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No data available.")


# ----------------------------
# Management Functions
# ----------------------------
def manage_medicine(read_only=False):
    st.header("💊 Medicine Management")
    action = "View" if read_only else st.selectbox("Action", ["View", "Add", "Update", "Delete"])

    # VIEW MEDICINE WITH FUNCTIONS
    if action == "View":
        query = """
            SELECT 
                Medicine_id, Name, Brand, Category, Unit_price,
                calc_discount(Unit_price) AS Discount,
                Expiry_date, Batch_NO,
                medicine_label(Medicine_id) AS Label
            FROM Medicine
        """
        show_table(query, ["ID", "Name", "Brand", "Category", "Unit Price", "Discount", "Expiry Date", "Batch No", "Label"])

    # ADD MEDICINE USING STORED PROCEDURE
    elif action == "Add":
        mid = st.number_input("Medicine ID", min_value=1)
        name = st.text_input("Name")
        brand = st.text_input("Brand")
        category = st.text_input("Category")
        price = st.number_input("Unit Price", min_value=0.0, format="%.2f")
        expiry = st.date_input("Expiry Date")
        batch = st.text_input("Batch No")
        if st.button("Add Medicine"):
            run_commit("CALL add_medicine_safe(%s,%s,%s,%s,%s,%s,%s)",
                       (mid, name, brand, category, price, expiry, batch))
            st.success("✅ Procedure executed: Medicine added!")

    elif action == "Update":
        mid = st.number_input("Medicine ID to update", min_value=1)
        name = st.text_input("New Name")
        brand = st.text_input("New Brand")
        category = st.text_input("New Category")
        price = st.number_input("New Price", min_value=0.0, format="%.2f")
        expiry = st.date_input("New Expiry Date")
        batch = st.text_input("New Batch No")
        if st.button("Update Medicine"):
            run_commit("""UPDATE Medicine 
                          SET Name=%s, Brand=%s, Category=%s, Unit_price=%s, Expiry_date=%s, Batch_NO=%s 
                          WHERE Medicine_id=%s""", (name, brand, category, price, expiry, batch, mid))
            st.success("✅ Medicine updated!")

    else:
        mid = st.number_input("Medicine ID to delete", min_value=1)
        if st.button("Delete Medicine"):
            run_commit("DELETE FROM Medicine WHERE Medicine_id=%s", (mid,))
            st.warning("🗑️ Medicine deleted!")


def manage_company(read_only=False):
    st.header("🏢 Company Management")
    action = "View" if read_only else st.selectbox("Action", ["View", "Add", "Update", "Delete"])
    if action == "View":
        show_table("SELECT * FROM Company", ["Supplier_id", "Name", "Medicine_id"])
    elif action == "Add":
        sid = st.number_input("Supplier ID", min_value=1)
        name = st.text_input("Company Name")
        mid = st.number_input("Medicine ID", min_value=1)
        if st.button("Add Company"):
            run_commit("INSERT INTO Company VALUES (%s,%s,%s)", (sid, name, mid))
            st.success("✅ Company added!")
    elif action == "Update":
        sid = st.number_input("Supplier ID to update", min_value=1)
        name = st.text_input("New Company Name")
        mid = st.number_input("New Medicine ID", min_value=1)
        if st.button("Update Company"):
            run_commit("UPDATE Company SET Name=%s, Medicine_id=%s WHERE Supplier_id=%s", (name, mid, sid))
            st.success("✅ Company updated!")
    else:
        sid = st.number_input("Supplier ID to delete", min_value=1)
        if st.button("Delete Company"):
            run_commit("DELETE FROM Company WHERE Supplier_id=%s", (sid,))
            st.warning("🗑️ Company deleted!")


def manage_customer(read_only=False):
    st.header("👥 Customer Management")
    action = "View" if read_only else st.selectbox("Action", ["View", "Add", "Update", "Delete"])
    if action == "View":
        show_table("SELECT * FROM Customer", ["Customer_id", "Name", "Email", "Medicine_id"])
    elif action == "Add":
        cid = st.number_input("Customer ID", min_value=1)
        name = st.text_input("Name")
        email = st.text_input("Email")
        mid = st.number_input("Medicine ID", min_value=1)
        if st.button("Add Customer"):
            run_commit("INSERT INTO Customer VALUES (%s,%s,%s,%s)", (cid, name, email, mid))
            st.success("✅ Customer added!")
    elif action == "Update":
        cid = st.number_input("Customer ID to update", min_value=1)
        name = st.text_input("New Name")
        email = st.text_input("New Email")
        mid = st.number_input("New Medicine ID", min_value=1)
        if st.button("Update Customer"):
            run_commit("UPDATE Customer SET Name=%s, Email=%s, Medicine_id=%s WHERE Customer_id=%s", (name, email, mid, cid))
            st.success("✅ Customer updated!")
    else:
        cid = st.number_input("Customer ID to delete", min_value=1)
        if st.button("Delete Customer"):
            run_commit("DELETE FROM Customer WHERE Customer_id=%s", (cid,))
            st.warning("🗑️ Customer deleted!")


def manage_customer_phone():
    st.header("📞 Customer Phone Management")
    action = st.selectbox("Action", ["View", "Add", "Delete"])
    if action == "View":
        show_table("SELECT * FROM Customer_phone", ["Customer_id", "Phone_no"])
    elif action == "Add":
        cid = st.number_input("Customer ID", min_value=1)
        phone = st.text_input("Phone Number")
        if st.button("Add Phone"):
            run_commit("INSERT INTO Customer_phone VALUES (%s,%s)", (cid, phone))
            st.success("✅ Phone added!")
    else:
        cid = st.number_input("Customer ID", min_value=1)
        phone = st.text_input("Phone Number to delete")
        if st.button("Delete Phone"):
            run_commit("DELETE FROM Customer_phone WHERE Customer_id=%s AND Phone_no=%s", (cid, phone))
            st.warning("🗑️ Phone deleted!")


def manage_review():
    st.header("⭐ Review Management")
    show_table("SELECT * FROM Review", ["Review_id", "Rating", "Comment", "Customer_id", "Medicine_id"])


def manage_booking():
    st.header("📦 Booking Management")
    show_table("SELECT * FROM Booking", ["Booking_id", "Price", "Booking_date", "Customer_id", "Medicine_id"])

    st.subheader("🔍 View Booking History for a Customer (Stored Procedure)")
    cid = st.number_input("Customer ID", min_value=1)
    if st.button("Fetch Bookings"):
        rows = run_fetch("CALL get_customer_bookings(%s)", (cid,))
        if rows:
            df = pd.DataFrame(rows, columns=["Booking ID", "Price", "Date", "Medicine ID"])
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No bookings found.")


def manage_payment():
    st.header("💳 Payment Management")
    show_table("SELECT * FROM Payment", ["Payment_id", "Mode", "Status", "Booking_id"])


def manage_supplied_by():
    st.header("🔗 Supplied By Management")
    show_table("SELECT * FROM Supplied_by", ["Supplier_id", "Medicine_id", "Company_name"])


def manage_books():
    st.header("📚 Books Management")
    show_table("SELECT * FROM Books", ["Booking_id", "Customer_id", "Medicine_id"])


# ----------------------------
# Main App
# ----------------------------
def main():
    st.title("🏥 Pharmacy Management System")

    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False
        st.session_state["role"] = None

    if not st.session_state["logged_in"]:
        st.subheader("🔐 Login")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        role = st.radio("Login as:", ["Admin", "User"])
        if st.button("Login"):
            if role == "Admin" and check_admin(username, password):
                st.session_state["logged_in"] = True
                st.session_state["role"] = "Admin"
                st.rerun()
            elif role == "User" and check_user(username, password):
                st.session_state["logged_in"] = True
                st.session_state["role"] = "User"
                st.rerun()
            else:
                st.error("Invalid credentials!")
        return

    conn = create_connection()
    if conn:
        st.success(f"✅ Connected to {db_name}")
        conn.close()
    else:
        st.error("❌ Connection failed. Check DB credentials in sidebar.")
        return

    role = st.session_state["role"]
    read_only = (role == "User")

    if role == "Admin":
        st.sidebar.markdown("### 🧑‍💼 Admin Panel")
        menu = st.sidebar.radio("📋 Manage Table:", [
            "Medicine", "Company", "Customer", "Customer_phone",
            "Review", "Booking", "Payment", "Supplied_by", "Books", "Logout"
        ])
    else:
        st.sidebar.markdown("### 👤 User Panel")
        menu = st.sidebar.radio("📋 View Data:", [
            "Medicine", "Review", "Booking", "Logout"
        ])

    if menu == "Medicine":
        manage_medicine(read_only)
    elif menu == "Company":
        manage_company(read_only)
    elif menu == "Customer":
        manage_customer(read_only)
    elif menu == "Customer_phone":
        manage_customer_phone()
    elif menu == "Review":
        manage_review()
    elif menu == "Booking":
        manage_booking()
    elif menu == "Payment":
        manage_payment()
    elif menu == "Supplied_by":
        manage_supplied_by()
    elif menu == "Books":
        manage_books()
    elif menu == "Logout":
        st.session_state["logged_in"] = False
        st.session_state["role"] = None
        st.rerun()


if __name__ == "__main__":
    main()
