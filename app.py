import re
import pandas as pd
import streamlit as st
from database import get_connection

# ---------------- PAGE CONFIGURATION ----------------
st.set_page_config(
    page_title="Student Management System",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------- STYLING ----------------
st.markdown("""
<style>
:root {
    --primary: #635bff;
    --primary-dark: #4f46e5;
    --accent: #14b8a6;
    --surface: #ffffff;
    --text: #172033;
    --muted: #697386;
}

html, body, [class*="css"] { font-family: "Segoe UI", sans-serif; }
[data-testid="stAppViewContainer"] { background: #f5f7fb; }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #171b34 0%, #272d54 100%);
}
[data-testid="stSidebar"] * { color: #f8fafc; }
[data-testid="stSidebar"] [role="radiogroup"] label {
    border-radius: 12px;
    padding: 8px 10px;
    margin: 3px 0;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover { background: rgba(255,255,255,.09); }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background: linear-gradient(135deg, #635bff, #7c72ff);
    box-shadow: 0 8px 20px rgba(99,91,255,.25);
}

.main .block-container { max-width: 1180px; padding-top: 2.2rem; padding-bottom: 3rem; }
.hero {
    border-radius: 22px;
    padding: 28px 32px;
    color: white;
    background: linear-gradient(125deg, #635bff 0%, #7c72ff 55%, #8b5cf6 100%);
    box-shadow: 0 16px 38px rgba(99,91,255,.18);
    margin-bottom: 20px;
}
.hero h1 { margin: 0; font-size: 2rem; }
.hero p { margin: 7px 0 0; opacity: .88; }

[data-testid="stMetric"] {
    background: var(--surface);
    border: 1px solid #e8eaf2;
    border-radius: 16px;
    padding: 18px;
    box-shadow: 0 8px 24px rgba(23,32,51,.055);
}
[data-testid="stMetricLabel"] { color: var(--muted); }
[data-testid="stMetricValue"] { color: var(--text); }

section[data-testid="stForm"] {
    background: white;
    border: 1px solid #e8eaf2;
    border-radius: 18px;
    padding: 24px;
    box-shadow: 0 10px 30px rgba(23,32,51,.055);
}
[data-testid="stDataFrame"] {
    border-radius: 14px;
    overflow: hidden;
    border: 1px solid #e8eaf2;
}

.stButton > button, .stDownloadButton > button {
    border-radius: 10px;
    border: 1px solid #e1e4ec;
    font-weight: 600;
}
.stButton > button[kind="primary"] {
    border: none;
    background: linear-gradient(135deg, #635bff, #7c72ff);
}

.profile-card {
    background: white;
    border: 1px solid #e8eaf2;
    border-radius: 16px;
    padding: 18px;
    margin-bottom: 12px;
    box-shadow: 0 8px 20px rgba(23,32,51,.045);
}
.profile-card h4 { margin: 0 0 8px; color: var(--text); }
.profile-card p { margin: 3px 0; color: var(--muted); }
#MainMenu, footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ---------------- DATABASE HELPERS ----------------
@st.cache_data(ttl=20)
def get_data(query, params=()):
    conn = get_connection()
    if conn is None:
        return pd.DataFrame()
    try:
        cursor = conn.cursor()
        cursor.execute(query, params)
        columns = [column[0] for column in cursor.description]
        return pd.DataFrame.from_records(cursor.fetchall(), columns=columns)
    except Exception:
        return pd.DataFrame()
    finally:
        conn.close()


def clear_and_refresh():
    st.cache_data.clear()
    st.rerun()


def is_valid_email(email):
    return not email or re.match(r"^[^\s@]+@[^\s@]+\.[^\s@]+$", email)


# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.markdown("### 🎓 Student Hub")
    st.caption("Campus administration workspace")
    st.divider()

    if "pending_nav_page" in st.session_state:
        st.session_state["nav_page"] = st.session_state.pop("pending_nav_page")

    page = st.radio(
        "Workspace",
        ["Dashboard", "Add Student", "View Students", "Search Students"],
        key="nav_page",
        label_visibility="collapsed",
    )

    st.divider()
    st.caption("Quick tips")
    st.markdown("- Search across name, email & department\n- Export filtered student lists\n- Use the detail view for each student")

# ---------------- HEADER ----------------
headings = {
    "Dashboard": ("Student overview", "A live snapshot of your campus records"),
    "Add Student": ("Add a new student", "Create a complete student profile"),
    "View Students": ("Student directory", "Browse and manage every registered student"),
    "Search Students": ("Smart student search", "Find a student instantly across the database"),
}
subtitle, caption = headings[page]
st.markdown(f'<div class="hero"><h1>{subtitle}</h1><p>{caption}</p></div>', unsafe_allow_html=True)

# ---------------- DASHBOARD ----------------
if page == "Dashboard":
    students = get_data("SELECT * FROM Students")

    total_students = len(students)
    total_departments = students["Department"].nunique() if not students.empty and "Department" in students else 0
    year_counts = students["StudyYear"].value_counts().to_dict() if not students.empty and "StudyYear" in students else {}
    top_year = max(year_counts, key=year_counts.get) if year_counts else "—"

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total students", total_students, "Live record count")
    c2.metric("Departments", total_departments, "Active programs")
    c3.metric("Largest cohort", f"Year {top_year}" if top_year != "—" else "—", "By enrollment")
    c4.metric("Records loaded", "Database" if total_students >= 0 else "Offline", "SQL Server")

    left, right = st.columns([1.6, 1], gap="large")

    with left:
        st.subheader("Department distribution")
        if not students.empty:
            dept_counts = students["Department"].fillna("Not set").value_counts()
            st.bar_chart(dept_counts)
        else:
            st.info("Department analytics will appear after students are added.")

    with right:
        st.subheader("Quick actions")
        if st.button("➕ Register a student", use_container_width=True, type="primary"):
            st.session_state["pending_nav_page"] = "Add Student"
            st.rerun()
        if st.button("🔎 Find a student", use_container_width=True):
            st.session_state["pending_nav_page"] = "Search Students"
            st.rerun()
        if st.button("Refresh dashboard", use_container_width=True):
            st.cache_data.clear()
            st.rerun()

    st.subheader("Recently registered")
    if not students.empty:
        recent = students.sort_values("StudentID", ascending=False).head(5)
        display_cols = [col for col in ["StudentID", "Name", "Email", "Department", "StudyYear"] if col in recent.columns]
        st.dataframe(recent[display_cols], use_container_width=True, hide_index=True)
    else:
        st.info("No student records available yet.")

# ---------------- ADD STUDENT ----------------
elif page == "Add Student":
    with st.form("student_form", clear_on_submit=True):
        st.subheader("Personal information")
        name = st.text_input("Full name *", placeholder="e.g. Alex Morgan")
        email = st.text_input("Email address", placeholder="alex@example.com")

        col1, col2 = st.columns(2)
        with col1:
            phone = st.text_input("Phone number", placeholder="10-digit number")
            gender = st.selectbox("Gender", ["Male", "Female", "Other"])
        with col2:
            department = st.selectbox("Department", ["ECE", "CSE", "EEE", "IT", "MECH", "CIVIL", "Other"])
            study_year = st.selectbox("Study year", [1, 2, 3, 4])

        address = st.text_area("Address", placeholder="Street, city, state")
        submitted = st.form_submit_button("Add student", use_container_width=True, type="primary")

    if submitted:
        errors = []
        if not name.strip():
            errors.append("Please enter the student's name.")
        if email.strip() and not is_valid_email(email.strip()):
            errors.append("Please enter a valid email address.")
        if phone.strip() and not phone.strip().replace(" ", "").replace("+", "").replace("-", "").isdigit():
            errors.append("Please enter a valid phone number.")

        if errors:
            for error in errors:
                st.error(error)
        else:
            conn = get_connection()
            if conn is None:
                st.error("Database connection failed. Please verify SQL Server is running.")
            else:
                try:
                    cursor = conn.cursor()
                    cursor.execute("""
                        INSERT INTO Students
                        (Name, Email, Phone, Gender, Department, StudyYear, Address)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (name.strip(), email.strip() or None, phone.strip(), gender,
                          department, study_year, address.strip()))
                    conn.commit()
                    st.success(f"{name.strip()} was registered successfully.")
                    clear_and_refresh()
                except Exception as exc:
                    conn.rollback()
                    st.error(f"Unable to add student: {exc}")
                finally:
                    conn.close()

# ---------------- VIEW STUDENTS ----------------
elif page == "View Students":
    students = get_data("SELECT * FROM Students ORDER BY StudentID DESC")

    if students.empty:
        st.info("No student records found. Add the first student to get started.")
        if st.button("Add first student", type="primary"):
            st.rerun()
    else:
        f1, f2, f3 = st.columns(3)
        departments = ["All"] + sorted(students["Department"].dropna().unique().tolist()) if "Department" in students else ["All"]
        genders = ["All"] + sorted(students["Gender"].dropna().unique().tolist()) if "Gender" in students else ["All"]

        with f1:
            department_filter = st.selectbox("Department", departments)
        with f2:
            gender_filter = st.selectbox("Gender", genders)
        with f3:
            year_filter = st.selectbox("Study year", ["All", 1, 2, 3, 4])

        filtered = students.copy()
        if department_filter != "All":
            filtered = filtered[filtered["Department"] == department_filter]
        if gender_filter != "All":
            filtered = filtered[filtered["Gender"] == gender_filter]
        if year_filter != "All":
            filtered = filtered[filtered["StudyYear"] == year_filter]

        st.caption(f"Showing {len(filtered)} of {len(students)} records")
        st.dataframe(filtered, use_container_width=True, hide_index=True, height=420)

        export_col, delete_col = st.columns([3, 1])
        with export_col:
            csv = filtered.to_csv(index=False).encode("utf-8")
            st.download_button("⬇ Download filtered CSV", csv, "students.csv", "text/csv", use_container_width=True)

        with delete_col:
            with st.popover("Remove a record"):
                student_ids = filtered["StudentID"].tolist() if not filtered.empty else []
                if student_ids:
                    selected_id = st.selectbox("Student ID", student_ids)
                    confirm = st.checkbox("I confirm deletion")
                    if st.button("Delete student", type="primary", disabled=not confirm):
                        conn = get_connection()
                        if conn:
                            try:
                                cursor = conn.cursor()
                                cursor.execute("DELETE FROM Students WHERE StudentID = ?", (selected_id,))
                                conn.commit()
                                st.success("Student deleted.")
                                clear_and_refresh()
                            except Exception as exc:
                                conn.rollback()
                                st.error(f"Delete failed: {exc}")
                            finally:
                                conn.close()
                        else:
                            st.error("Database connection failed.")

# ---------------- SEARCH STUDENTS ----------------
elif page == "Search Students":
    search = st.text_input("Search", placeholder="Type a name, email, phone or department...", key="student_search")

    if not search.strip():
        st.info("Start typing to search your student database.")
    else:
        term = f"%{search.strip()}%"
        students = get_data("""
            SELECT * FROM Students
            WHERE Name LIKE ? OR Email LIKE ? OR Phone LIKE ? OR Department LIKE ?
            ORDER BY StudentID DESC
        """, (term, term, term, term))

        if students.empty:
            st.warning("No matching students found. Try a different keyword.")
        else:
            st.success(f"Found {len(students)} matching record{'s' if len(students) != 1 else ''}")
            for _, student in students.iterrows():
                name = student.get("Name", "Unknown")
                department = student.get("Department", "—")
                year = student.get("StudyYear", "—")
                email = student.get("Email") or "No email"
                phone = student.get("Phone") or "No phone"
                st.markdown(
                    f"""<div class="profile-card">
                    <h4>🎓 {name}</h4>
                    <p><strong>Department:</strong> {department} &nbsp; • &nbsp;
                    <strong>Year:</strong> {year} &nbsp; • &nbsp;
                    <strong>ID:</strong> {student.get('StudentID', '—')}</p>
                    <p>✉️ {email} &nbsp; • &nbsp; 📞 {phone}</p>
                    </div>""",
                    unsafe_allow_html=True,
                )
