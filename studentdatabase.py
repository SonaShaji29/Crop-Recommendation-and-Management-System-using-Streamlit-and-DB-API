
import streamlit as st
import pandas as pd
import sqlite3


st.set_page_config(
    page_title="Student Performance Management",
    page_icon="🎓",
    layout="wide"
)

st.title("Student Performance Management System")



conn = sqlite3.connect("student_performnance.db")
cursor = conn.cursor()



cursor.execute("""
CREATE TABLE IF NOT EXISTS student (
    studentID INTEGER PRIMARY KEY AUTOINCREMENT,
    gender TEXT,
    age INTEGER,
    hours_studied REAL,
    attendance REAL,
    exam_score REAL
)
""")

conn.commit()



if "data_loaded" not in st.session_state:
    try:
        df = pd.read_csv("student.csv")

        for _, row in df.iterrows():
            cursor.execute("""
                INSERT INTO student
                (gender, age, hours_studied, attendance, exam_score)
                VALUES (?, ?, ?, ?, ?)
            """, (
                row["gender"],
                row["age"],
                row["hours_studied"],
                row["attendance"],
                row["exam_score"]
            ))

        conn.commit()
        st.session_state.data_loaded = True

    except FileNotFoundError:
        st.warning("CSV file not found. Please add student.csv.")

    except KeyError as e:
        st.error(f"Column not found in CSV: {e}")



st.header("Add New Student")

with st.form("add_student"):
    gender = st.selectbox("Gender", ["Male", "Female"])
    age = st.number_input("Age", min_value=1, max_value=100, value=20)
    hours = st.number_input("Hours Studied", min_value=0.0)
    attendance = st.number_input(
        "Attendance (%)", min_value=0.0, max_value=100.0
    )
    score = st.number_input(
        "Exam Score", min_value=0.0, max_value=100.0
    )

    submit = st.form_submit_button("Add Student")

    if submit:
        cursor.execute("""
            INSERT INTO student
            (gender, age, hours_studied, attendance, exam_score)
            VALUES (?, ?, ?, ?, ?)
        """, (gender, age, hours, attendance, score))

        conn.commit()
        st.success("Student added successfully!")


st.header("View Student Records")

records = pd.read_sql_query(
    "SELECT * FROM student", conn
)

st.dataframe(records, use_container_width=True)


st.header("Update Student Details")

update_id = st.number_input(
    "Enter Student ID to Update",
    min_value=1,
    step=1,
    key="update_id"
)

with st.form("update_student"):
    new_gender = st.selectbox(
        "New Gender", ["Male", "Female"]
    )
    new_age = st.number_input(
        "New Age", min_value=1, max_value=100, value=20
    )
    new_hours = st.number_input(
        "New Hours Studied", min_value=0.0
    )
    new_attendance = st.number_input(
        "New Attendance (%)", min_value=0.0, max_value=100.0
    )
    new_score = st.number_input(
        "New Exam Score", min_value=0.0, max_value=100.0
    )

    update_button = st.form_submit_button("Update Student")

    if update_button:
        cursor.execute("""
            UPDATE student
            SET gender=?, age=?, hours_studied=?,
                attendance=?, exam_score=?
            WHERE studentID=?
        """, (
            new_gender, new_age, new_hours,
            new_attendance, new_score, update_id
        ))

        conn.commit()

        if cursor.rowcount > 0:
            st.success("Student updated successfully!")
        else:
            st.error("Student ID not found.")



st.header("Delete Student")

delete_id = st.number_input(
    "Enter Student ID to Delete",
    min_value=1,
    step=1,
    key="delete_id"
)

if st.button("Delete Student"):
    cursor.execute(
        "DELETE FROM student WHERE studentID=?",
        (delete_id,)
    )

    conn.commit()

    if cursor.rowcount > 0:
        st.success("Student deleted successfully!")
    else:
        st.error("Student ID not found.")



st.header("Search Student")

search_id = st.number_input(
    "Enter Student ID to Search",
    min_value=1,
    step=1,
    key="search_id"
)

if st.button("Search Student"):
    result = pd.read_sql_query(
        "SELECT * FROM student WHERE studentID=?",
        conn,
        params=(search_id,)
    )

    if not result.empty:
        st.success("Student record found!")
        st.dataframe(result, use_container_width=True)
    else:
        st.error("Student ID not found.")



conn.close()
