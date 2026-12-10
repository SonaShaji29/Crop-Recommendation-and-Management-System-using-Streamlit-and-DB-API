
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# 1. Page configuration
st.set_page_config(page_title="Student Dashboard", layout="wide")

st.title("Student Performance Dashboard")

# 2. Load cleaned dataset
df = pd.read_csv("cleaned_student_data.csv")

# 3. Interactive filters
st.sidebar.header("Student Filters")

gender = st.sidebar.multiselect(
    "Select Gender",
    df["Gender"].unique(),
    default=df["Gender"].unique()
)

parent = st.sidebar.multiselect(
    "Parental Involvement",
    df["Parental_Involvement"].unique(),
    default=df["Parental_Involvement"].unique()
)

resources = st.sidebar.multiselect(
    "Access to Resources",
    df["Access_to_Resources"].unique(),
    default=df["Access_to_Resources"].unique()
)

motivation = st.sidebar.multiselect(
    "Motivation Level",
    df["Motivation_Level"].unique(),
    default=df["Motivation_Level"].unique()
)

# 4. Apply filters
filtered = df[
    (df["Gender"].isin(gender)) &
    (df["Parental_Involvement"].isin(parent)) &
    (df["Access_to_Resources"].isin(resources)) &
    (df["Motivation_Level"].isin(motivation))
]

# 5. Overall student statistics
st.header("Overall Student Statistics")

if filtered.empty:
    st.warning("No records found for the selected filters.")
else:
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Average Exam Score",
        round(filtered["Exam_Score"].mean(), 2)
    )

    col2.metric(
        "Average Attendance",
        round(filtered["Attendance"].mean(), 2)
    )

    col3.metric(
        "Average Study Hours",
        round(filtered["Hours_Studied"].mean(), 2)
    )

    # 6. Bar Chart
    st.subheader("Average Exam Score Based on Gender")

    gender_avg = filtered.groupby("Gender")["Exam_Score"].mean()

    fig1, ax1 = plt.subplots()
    gender_avg.plot(kind="bar", ax=ax1)

    ax1.set_xlabel("Gender")
    ax1.set_ylabel("Average Exam Score")
    ax1.set_title("Exam Score by Gender")

    st.pyplot(fig1)
    plt.close(fig1)

    # 7. Pie Chart
    st.subheader("Performance Category Distribution")

    category = filtered["Performance_Category"].value_counts()

    fig2, ax2 = plt.subplots()

    ax2.pie(
        category,
        labels=category.index,
        autopct="%1.1f%%"
    )

    ax2.set_title("Student Performance Distribution")

    st.pyplot(fig2)
    plt.close(fig2)

    # 8. Histogram
    st.subheader("Exam Scores Based on Parental Involvement")

    fig3, ax3 = plt.subplots()

    for level, group in filtered.groupby("Parental_Involvement"):
        ax3.hist(
            group["Exam_Score"],
            bins=15,
            alpha=0.5,
            label=level
        )

    ax3.set_xlabel("Exam Score")
    ax3.set_ylabel("Number of Students")
    ax3.legend(title="Parental Involvement")

    st.pyplot(fig3)
    plt.close(fig3)

    # 9. Display filtered records
    st.subheader("Filtered Student Records")
    st.dataframe(filtered)

    # 10. Download CSV
    csv = filtered.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Filtered Data",
        csv,
        "filtered_students.csv",
        "text/csv"
    )
