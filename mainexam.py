
import os
import sqlite3
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Student Performance Dashboard",
    page_icon="🎓",
    layout="wide"
)

DB_FILE = "student_performance.db"
DATA_FILE = "StudentPerformanceFactors.xlsx"


# --------------------------------------------------
# 2. DATABASE CONNECTION
# --------------------------------------------------

def get_conn():
    return sqlite3.connect(DB_FILE, check_same_thread=False)


# --------------------------------------------------
# 3. CALCULATE STUDY EFFICIENCY AND CATEGORY
# --------------------------------------------------

def metrics(hours, score):

    efficiency = round(score / hours, 2) if hours > 0 else 0.0

    if score >= 80:
        category = "Excellent"
    elif score >= 60:
        category = "Good"
    else:
        category = "Needs Improvement"

    return efficiency, category


# --------------------------------------------------
# 4. INITIALIZE DATABASE AND LOAD EXCEL DATA
# --------------------------------------------------

def init_db():

    with get_conn() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS students (
                student_id INTEGER PRIMARY KEY AUTOINCREMENT,
                Gender TEXT,
                Age INTEGER,
                Hours_Studied INTEGER,
                Attendance INTEGER,
                Parental_Involvement TEXT,
                Access_to_Resources TEXT,
                Motivation_Level TEXT,
                Exam_Score INTEGER,
                study_efficiency REAL,
                performance_category TEXT
            )
        """)

        count = conn.execute(
            "SELECT COUNT(*) FROM students"
        ).fetchone()[0]

        if count == 0:

            if not os.path.exists(DATA_FILE):
                st.error(
                    f"Dataset not found: {DATA_FILE}. "
                    "Place the Excel file in the project folder."
                )
                return

            # Load Excel dataset
            df = pd.read_excel(DATA_FILE)

            st.success("Excel dataset loaded successfully!")

            # Handle missing values
            for col in df.columns:

                if df[col].isnull().any():

                    if pd.api.types.is_numeric_dtype(df[col]):

                        df[col] = df[col].fillna(
                            df[col].median()
                        )

                    else:

                        mode_value = df[col].mode()

                        if not mode_value.empty:
                            df[col] = df[col].fillna(
                                mode_value[0]
                            )
                        else:
                            df[col] = df[col].fillna("Unknown")

            # Ensure required columns exist
            required_columns = [
                "Gender",
                "Hours_Studied",
                "Attendance",
                "Parental_Involvement",
                "Access_to_Resources",
                "Motivation_Level",
                "Exam_Score"
            ]

            missing_columns = [
                col for col in required_columns
                if col not in df.columns
            ]

            if missing_columns:
                st.error(
                    f"Missing required dataset columns: {missing_columns}"
                )
                return

            # Add Age if unavailable
            if "Age" not in df.columns:
                df["Age"] = 16

            # Convert numerical columns
            numeric_columns = [
                "Age",
                "Hours_Studied",
                "Attendance",
                "Exam_Score"
            ]

            for col in numeric_columns:
                df[col] = pd.to_numeric(
                    df[col], errors="coerce"
                )

                if df[col].isnull().any():
                    median_value = df[col].median()
                    df[col] = df[col].fillna(
                        median_value if pd.notna(median_value) else 0
                    )

            # Calculate study efficiency using NumPy
            df["study_efficiency"] = np.where(
                df["Hours_Studied"] > 0,
                np.round(
                    df["Exam_Score"] / df["Hours_Studied"], 2
                ),
                0.0
            )

            # Create performance categories using NumPy
            df["performance_category"] = np.select(
                [
                    df["Exam_Score"] >= 80,
                    (df["Exam_Score"] >= 60) &
                    (df["Exam_Score"] < 80)
                ],
                [
                    "Excellent",
                    "Good"
                ],
                default="Needs Improvement"
            )

            # Insert data into SQLite
            columns = [
                "Gender",
                "Age",
                "Hours_Studied",
                "Attendance",
                "Parental_Involvement",
                "Access_to_Resources",
                "Motivation_Level",
                "Exam_Score",
                "study_efficiency",
                "performance_category"
            ]

            df[columns].to_sql(
                "students",
                conn,
                if_exists="append",
                index=False
            )

            st.success(
                f"{len(df)} student records inserted into database!"
            )


# --------------------------------------------------
# 5. LOAD STUDENT RECORDS
# --------------------------------------------------

def load_students():

    with get_conn() as conn:

        return pd.read_sql_query(
            "SELECT * FROM students",
            conn
        )


# --------------------------------------------------
# 6. INITIALIZE APPLICATION
# --------------------------------------------------

init_db()

st.title("🎓 Student Performance Dashboard & SQLite Manager")

df = load_students()

if df.empty:

    st.warning(
        "No student records available. "
        "Check your Excel dataset."
    )
    st.stop()


# --------------------------------------------------
# 7. CREATE TABS
# --------------------------------------------------

tab1, tab2 = st.tabs([
    "📊 Dashboard",
    "🗄️ CRUD & Search"
])


# ==================================================
# TAB 1: DASHBOARD
# ==================================================

with tab1:

    st.header("Student Performance Analysis")

    # Sidebar filters
    st.sidebar.header("Filter Students")

    g = st.sidebar.multiselect(
        "Gender",
        sorted(df["Gender"].dropna().unique()),
        default=list(df["Gender"].dropna().unique())
    )

    p = st.sidebar.multiselect(
        "Parental Involvement",
        sorted(df["Parental_Involvement"].dropna().unique()),
        default=list(
            df["Parental_Involvement"].dropna().unique()
        )
    )

    r = st.sidebar.multiselect(
        "Access to Resources",
        sorted(df["Access_to_Resources"].dropna().unique()),
        default=list(
            df["Access_to_Resources"].dropna().unique()
        )
    )

    m = st.sidebar.multiselect(
        "Motivation Level",
        sorted(df["Motivation_Level"].dropna().unique()),
        default=list(
            df["Motivation_Level"].dropna().unique()
        )
    )

    # Apply filters
    fdf = df[
        df["Gender"].isin(g) &
        df["Parental_Involvement"].isin(p) &
        df["Access_to_Resources"].isin(r) &
        df["Motivation_Level"].isin(m)
    ]

    # Overall student statistics
    st.subheader("Overall Student Statistics")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Average Exam Score",
        f"{fdf['Exam_Score'].mean():.2f}"
        if not fdf.empty else "0"
    )

    c2.metric(
        "Average Attendance",
        f"{fdf['Attendance'].mean():.2f}"
        if not fdf.empty else "0"
    )

    c3.metric(
        "Average Study Hours",
        f"{fdf['Hours_Studied'].mean():.2f}"
        if not fdf.empty else "0"
    )

    st.write("Number of Students:", len(fdf))

    # Visualizations
    if not fdf.empty:

        st.subheader("Student Performance Visualizations")

        p1, p2, p3 = st.columns(3)

        # BAR CHART
        with p1:

            fig, ax = plt.subplots(figsize=(5, 4))

            gender_scores = (
                fdf.groupby("Gender")["Exam_Score"].mean()
            )

            gender_scores.plot(
                kind="bar",
                ax=ax,
                title="Average Exam Score by Gender"
            )

            ax.set_xlabel("Gender")
            ax.set_ylabel("Average Exam Score")
            ax.tick_params(axis="x", rotation=0)

            st.pyplot(fig)
            plt.close(fig)

        # PIE CHART
        with p2:

            fig, ax = plt.subplots(figsize=(5, 4))

            fdf["performance_category"].value_counts().plot(
                kind="pie",
                autopct="%1.1f%%",
                ax=ax,
                title="Performance Categories"
            )

            ax.set_ylabel("")

            st.pyplot(fig)
            plt.close(fig)

        # HISTOGRAM
        with p3:

            fig, ax = plt.subplots(figsize=(5, 4))

            for level, group in fdf.groupby(
                "Parental_Involvement"
            ):

                ax.hist(
                    group["Exam_Score"],
                    bins=12,
                    alpha=0.5,
                    label=level
                )

            ax.set_title(
                "Exam Score by Parental Involvement"
            )

            ax.set_xlabel("Exam Score")
            ax.set_ylabel("Number of Students")
            ax.legend()

            st.pyplot(fig)
            plt.close(fig)

        # DOWNLOAD FILTERED DATA
        st.subheader("Download Student Data")

        st.download_button(
            label="📥 Download Filtered CSV",
            data=fdf.to_csv(index=False).encode("utf-8"),
            file_name="filtered_students.csv",
            mime="text/csv"
        )

        # DISPLAY FILTERED RECORDS
        st.subheader("Filtered Student Records")

        st.dataframe(
            fdf,
            use_container_width=True
        )

    else:

        st.warning(
            "No students match the selected filters."
        )


# ==================================================
# TAB 2: CRUD AND SEARCH
# ==================================================

with tab2:

    st.header("Student Database Management")

    # SEARCH STUDENT
    st.subheader("🔍 Search Student")

    sid_search = st.number_input(
        "Enter Student ID",
        min_value=1,
        step=1
    )

    if st.button("Search Student"):

        with get_conn() as conn:

            res = pd.read_sql_query(
                "SELECT * FROM students WHERE student_id = ?",
                conn,
                params=(sid_search,)
            )

        if not res.empty:

            st.success("Student found!")

            st.dataframe(
                res,
                use_container_width=True
            )

        else:

            st.warning("Student ID not found.")

    # CREATE, UPDATE, DELETE
    c_add, c_upd, c_del = st.columns(3)

    # ------------------------------------------------
    # CREATE
    # ------------------------------------------------

    with c_add:

        st.subheader("➕ Create Student")

        with st.form("add"):

            g_in = st.selectbox(
                "Gender",
                ["Male", "Female"]
            )

            a_in = st.number_input(
                "Age", 10, 30, 16
            )

            h_in = st.number_input(
                "Hours Studied", 0, 100, 20
            )

            at_in = st.number_input(
                "Attendance", 0, 100, 85
            )

            p_in = st.selectbox(
                "Parental Involvement",
                ["Low", "Medium", "High"]
            )

            r_in = st.selectbox(
                "Access to Resources",
                ["Low", "Medium", "High"]
            )

            m_in = st.selectbox(
                "Motivation Level",
                ["Low", "Medium", "High"]
            )

            sc_in = st.number_input(
                "Exam Score", 0, 100, 70
            )

            if st.form_submit_button("Add Student"):

                eff, cat = metrics(h_in, sc_in)

                with get_conn() as conn:

                    conn.execute(
                        """
                        INSERT INTO students (
                            Gender, Age, Hours_Studied,
                            Attendance, Parental_Involvement,
                            Access_to_Resources, Motivation_Level,
                            Exam_Score, study_efficiency,
                            performance_category
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            g_in, a_in, h_in, at_in,
                            p_in, r_in, m_in,
                            sc_in, eff, cat
                        )
                    )

                st.success("Student added successfully!")

                st.rerun()

    # ------------------------------------------------
    # UPDATE
    # ------------------------------------------------

    with c_upd:

        st.subheader("✏️ Update Student")

        with st.form("upd"):

            u_id = st.number_input(
                "Student ID to Update",
                min_value=1,
                step=1
            )

            u_g = st.selectbox(
                "Gender",
                ["Male", "Female"]
            )

            u_a = st.number_input(
                "Age", 10, 30, 17
            )

            u_h = st.number_input(
                "Hours Studied", 0, 100, 24
            )

            u_at = st.number_input(
                "Attendance", 0, 100, 90
            )

            u_p = st.selectbox(
                "Parental Involvement",
                ["Low", "Medium", "High"]
            )

            u_r = st.selectbox(
                "Access to Resources",
                ["Low", "Medium", "High"]
            )

            u_m = st.selectbox(
                "Motivation Level",
                ["Low", "Medium", "High"]
            )

            u_sc = st.number_input(
                "Exam Score", 0, 100, 78
            )

            if st.form_submit_button("Update Student"):

                eff, cat = metrics(u_h, u_sc)

                with get_conn() as conn:

                    cur = conn.execute(
                        """
                        UPDATE students
                        SET Gender=?, Age=?, Hours_Studied=?,
                            Attendance=?, Parental_Involvement=?,
                            Access_to_Resources=?, Motivation_Level=?,
                            Exam_Score=?, study_efficiency=?,
                            performance_category=?
                        WHERE student_id=?
                        """,
                        (
                            u_g, u_a, u_h, u_at,
                            u_p, u_r, u_m,
                            u_sc, eff, cat, u_id
                        )
                    )

                    updated = cur.rowcount

                if updated:

                    st.success("Student updated successfully!")

                else:

                    st.warning("Student ID not found.")

                st.rerun()

    # ------------------------------------------------
    # DELETE
    # ------------------------------------------------

    with c_del:

        st.subheader("🗑️ Delete Student")

        with st.form("del"):

            d_id = st.number_input(
                "Student ID to Delete",
                min_value=1,
                step=1
            )

            if st.form_submit_button("Delete Student"):

                with get_conn() as conn:

                    cur = conn.execute(
                        "DELETE FROM students WHERE student_id = ?",
                        (d_id,)
                    )

                    deleted = cur.rowcount

                if deleted:

                    st.success("Student deleted successfully!")

                else:

                    st.warning("Student ID not found.")

                st.rerun()

    # DISPLAY ALL RECORDS
    st.subheader("📋 All Student Records")

    all_students = load_students()

    st.dataframe(
        all_students,
        use_container_width=True
    )

    st.write(
        "Total Student Records:",
        len(all_students)
    )
