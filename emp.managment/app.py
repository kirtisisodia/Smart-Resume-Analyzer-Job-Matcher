import streamlit as st
import pandas as pd
from datetime import datetime
from database import AttendanceDB
from PIL import Image
import os

# Page configuration
st.set_page_config(
    page_title="Attendance Management System",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize database
@st.cache_resource
def init_db():
    return AttendanceDB()

db = init_db()

# Initialize session state
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'student_id' not in st.session_state:
    st.session_state.student_id = None
if 'student_name' not in st.session_state:
    st.session_state.student_name = None

# Load image
def load_image():
    image_path = r"C:\Users\Krishna Rajput\Pictures\Desktop\emp.managment\WhatsApp Image 2025-11-09 at 15.43.45_cc4d5158.jpg"
    if os.path.exists(image_path):
        return Image.open(image_path)
    return None

# Sidebar navigation
st.sidebar.title("📚 Attendance Management System")
st.sidebar.markdown("---")

# Display image in sidebar if available
image = load_image()
if image:
    st.sidebar.image(image, use_container_width=True)
    st.sidebar.markdown("---")

# Main navigation
if st.session_state.logged_in:
    page = st.sidebar.selectbox(
        "Navigation",
        ["Mark Attendance", "View My Attendance", "Logout"]
    )
    
    if page == "Logout":
        st.session_state.logged_in = False
        st.session_state.student_id = None
        st.session_state.student_name = None
        st.rerun()
else:
    page = st.sidebar.selectbox(
        "Navigation",
        ["Student Registration", "Student Login"]
    )

# Student Registration Page
if page == "Student Registration" and not st.session_state.logged_in:
    st.title("👤 Student Registration")
    st.markdown("---")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("Register New Student")
        student_id = st.text_input("Student ID", placeholder="Enter your student ID")
        name = st.text_input("Full Name", placeholder="Enter your full name")
        password = st.text_input("Password", type="password", placeholder="Create a password")
        confirm_password = st.text_input("Confirm Password", type="password", placeholder="Confirm your password")
        
        if st.button("Register", type="primary", use_container_width=True):
            if not student_id or not name or not password:
                st.error("Please fill in all fields!")
            elif password != confirm_password:
                st.error("Passwords do not match!")
            elif len(password) < 4:
                st.error("Password must be at least 4 characters long!")
            else:
                if db.register_student(student_id, name, password):
                    st.success(f"✅ Registration successful! Welcome {name}. Please login to continue.")
                    st.info("You can now go to the Login page to access your account.")
                else:
                    st.error("❌ Student ID already exists! Please use a different ID or login instead.")
    
    with col2:
        st.subheader("📋 Registration Instructions")
        st.info("""
        **Please provide the following information:**
        
        1. **Student ID**: A unique identifier for your student account
        2. **Full Name**: Your complete name
        3. **Password**: Create a secure password (minimum 4 characters)
        
        **Note**: Make sure to remember your Student ID and Password for login.
        """)
        
        st.markdown("---")
        st.subheader("🔐 Already Registered?")
        st.info("If you already have an account, please navigate to the **Student Login** page from the sidebar.")

# Student Login Page
elif page == "Student Login" and not st.session_state.logged_in:
    st.title("🔐 Student Login")
    st.markdown("---")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("Login to Your Account")
        login_student_id = st.text_input("Student ID", placeholder="Enter your student ID", key="login_id")
        login_password = st.text_input("Password", type="password", placeholder="Enter your password", key="login_pass")
        
        if st.button("Login", type="primary", use_container_width=True):
            if not login_student_id or not login_password:
                st.error("Please enter both Student ID and Password!")
            else:
                if db.verify_login(login_student_id, login_password):
                    st.session_state.logged_in = True
                    st.session_state.student_id = login_student_id
                    st.session_state.student_name = db.get_student_name(login_student_id)
                    st.success(f"✅ Welcome back, {st.session_state.student_name}!")
                    st.rerun()
                else:
                    st.error("❌ Invalid Student ID or Password! Please try again.")
    
    with col2:
        st.subheader("📝 Login Instructions")
        st.info("""
        **To login, please provide:**
        
        1. **Student ID**: Your registered student ID
        2. **Password**: Your account password
        
        **Forgot your credentials?** Contact the administrator for assistance.
        """)
        
        st.markdown("---")
        st.subheader("🆕 New Student?")
        st.info("If you don't have an account yet, please navigate to the **Student Registration** page from the sidebar.")

# Mark Attendance Page
elif page == "Mark Attendance" and st.session_state.logged_in:
    st.title("✅ Mark Attendance")
    st.markdown("---")
    
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        st.subheader(f"Welcome, {st.session_state.student_name}!")
        st.info(f"Student ID: **{st.session_state.student_id}**")
    
    with col2:
        current_date = datetime.now().strftime("%Y-%m-%d")
        st.metric("Today's Date", current_date)
    
    with col3:
        current_time = datetime.now().strftime("%H:%M:%S")
        st.metric("Current Time", current_time)
    
    st.markdown("---")
    
    # Check if already marked attendance today
    attendance_records = db.get_attendance(st.session_state.student_id)
    today = datetime.now().date()
    already_marked = False
    today_status = None
    
    for record in attendance_records:
        if record[0] == today:
            already_marked = True
            today_status = record[1]
            break
    
    if already_marked:
        st.success(f"✅ Attendance already marked for today: **{today_status}**")
        st.info(f"Marked on: {record[2]}")
    else:
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.subheader("Mark Your Attendance")
            status = st.radio(
                "Select Status",
                ["Present", "Absent", "Late"],
                horizontal=True
            )
            
            if st.button("Mark Attendance", type="primary", use_container_width=True):
                if db.mark_attendance(st.session_state.student_id, status):
                    st.success(f"✅ Attendance marked successfully as **{status}**!")
                    st.rerun()
                else:
                    st.error("❌ Failed to mark attendance. Please try again.")

# View My Attendance Page
elif page == "View My Attendance" and st.session_state.logged_in:
    st.title("📊 My Attendance Records")
    st.markdown("---")
    
    col1, col2 = st.columns([2, 1])
    with col1:
        st.subheader(f"Attendance History for {st.session_state.student_name}")
    with col2:
        st.info(f"Student ID: **{st.session_state.student_id}**")
    
    st.markdown("---")
    
    # Get attendance records
    attendance_records = db.get_attendance(st.session_state.student_id)
    
    if attendance_records:
        # Create DataFrame
        df = pd.DataFrame(attendance_records, columns=["Date", "Status", "Timestamp"])
        df['Date'] = pd.to_datetime(df['Date']).dt.date
        df = df.sort_values('Date', ascending=False)
        
        # Display statistics
        col1, col2, col3, col4 = st.columns(4)
        total_days = len(df)
        present_days = len(df[df['Status'] == 'Present'])
        absent_days = len(df[df['Status'] == 'Absent'])
        late_days = len(df[df['Status'] == 'Late'])
        
        with col1:
            st.metric("Total Days", total_days)
        with col2:
            st.metric("Present", present_days, delta=f"{present_days/total_days*100:.1f}%")
        with col3:
            st.metric("Absent", absent_days)
        with col4:
            st.metric("Late", late_days)
        
        st.markdown("---")
        
        # Display attendance table
        st.subheader("📋 Detailed Attendance Records")
        st.dataframe(df, use_container_width=True, hide_index=True)
        
        # Download button
        csv = df.to_csv(index=False)
        st.download_button(
            label="📥 Download Attendance Report",
            data=csv,
            file_name=f"attendance_{st.session_state.student_id}.csv",
            mime="text/csv"
        )
    else:
        st.warning("No attendance records found. Please mark your attendance first.")

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: gray;'>
        <p>Attendance Management System © 2025</p>
    </div>
    """,
    unsafe_allow_html=True
)


